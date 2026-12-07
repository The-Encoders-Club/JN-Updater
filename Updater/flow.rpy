# JN-Updater: hooks into Just Natsuki and the steps of an update.

# set when the game is left to install an update, to delete the apk on the next start
default persistent._jn_updater_just_updated = False

init 999 python in jn_updater:
    import store

    # the check of Just Natsuki against the releases of GitHub
    _original_check = None

    def checkHook(notify_if_current=False):
        """
        Runs in place of the check of Just Natsuki, which already runs on a thread
        at the start and every hour.
        """
        try:
            state = check()

        except Exception as exception:
            log("the scan failed: {0}".format(repr(exception)))
            state = None

        if state != STATE_BEHIND:
            _original_check(notify_if_current)
            return

        # "Check version" must not say that the game is up to date
        _original_check(False)

        # a patch of the same version is not a release of GitHub, but the menu
        # must show "Update now!" for it too
        store.jn_data_migrations.current_version_latest = False
        renpy.restart_interaction()

        if notify_if_current:
            renpy.notify(store.__("There is an update for Just Natsuki! You can install it from Extras."))

    def shouldShowNotice():
        # only while Natsuki is idle, when the data of the game is loaded. The
        # idle loop of the game spends its time waiting in ch30_wait
        return notice_pending and store.jn_globals.current_label in ("ch30_loop", "ch30_wait")

    def showNotice():
        global notice_pending

        notice_pending = False
        renpy.show_screen("jn_updater_notice")

    def openUpdater():
        """
        Opens the updater over whatever is on screen, starting with the scan.
        """
        label = store.jn_globals.current_label
        renpy.call_in_new_context("jn_updater_update_now")

        # the game goes on where it was, the labels of the updater are not part of it
        store.jn_globals.current_label = label
        # returns nothing, a value would end the interaction under the updater

    # the OpenURL of Ren'Py
    _OpenURL = store.OpenURL

    class OpenURLOrUpdater(_OpenURL):
        """
        Takes the place of OpenURL, so the "Update now!" button of Just Natsuki
        opens the updater without changing the game. Other links open as usual.
        """
        def __call__(self):
            if self.url == store.jn_globals.LINK_JN_LATEST:
                return openUpdater()

            return super(OpenURLOrUpdater, self).__call__()

    def openBrowser(url):
        renpy.run(_OpenURL(url))

    def saveBeforeLeaving():
        """
        The system closes the app to install, so everything is saved first.
        """
        store.persistent._jn_updater_just_updated = True
        store.jn_utils.saveGame()
        renpy.save_persistent()

    def forgetLeaving():
        """
        The app was not left to update after all.
        """
        store.persistent._jn_updater_just_updated = False
        renpy.save_persistent()

    def setup():
        global _original_check

        if store.persistent._jn_updater_just_updated:
            # the apk that was downloaded to update
            removeDownload()
            store.persistent._jn_updater_just_updated = False

        migrations = store.jn_data_migrations
        _original_check = migrations.checkCurrentVersionIsLatest
        migrations.checkCurrentVersionIsLatest = checkHook
        store.OpenURL = OpenURLOrUpdater

        store.jn_plugins.registerExtrasOption(
            option_name="Update Just Natsuki",
            visible_if="True",
            jump_label="jn_updater_extras"
        )
        store.config.overlay_screens.append("jn_updater_overlay")

        # scan right away, the result is usually there before Natsuki is
        readInstalledVersionCode()
        startCheck()

# after everything of Just Natsuki is defined and before the game starts
init 999 python:
    if renpy.android:
        jn_updater.setup()


label jn_updater_extras:
    call jn_updater_update_now
    jump ch30_loop

label jn_updater_update_now:
    python:
        # going back in the middle of an update must not start a farewell
        jn_updater_force_quit_was_enabled = jn_globals.force_quit_enabled
        jn_globals.force_quit_enabled = False

    call jn_updater_check_panel

    if _return == "update":
        call jn_updater_install

    $ jn_globals.force_quit_enabled = jn_updater_force_quit_was_enabled
    return

# the "checking for updates" panel. Returns "update" or "close"
label jn_updater_check_panel:
    python:
        jn_updater_scan = jn_updater.startCheck()
        jn_updater_choice = None

    while jn_updater_choice is None:
        call screen jn_updater_check_screen(jn_updater.checkState(jn_updater_scan))

        if _return == "retry":
            $ jn_updater_scan = jn_updater.startCheck()

        elif _return in ("update", "close"):
            $ jn_updater_choice = _return

    return jn_updater_choice

# The apk downloads and the system installer opens. Without the permission to
# install apps, or if something fails, the apk opens in the browser instead
label jn_updater_install:
    python:
        jn_updater_info = jn_updater.update_info
        jn_updater_ui = None
        jn_updater_done = jn_updater_info is None
        jn_updater_waiting = False

        if jn_updater_info is not None:
            jn_updater_ui = jn_updater.InstallState(jn_updater_info["version"])
            renpy.show_screen("jn_updater_background")

    while not jn_updater_done:
        $ jn_updater_ui.can_install = jn_updater.canInstall()

        if jn_updater_ui.step in ("downloading", "installing"):
            python:
                jn_updater_download = jn_updater.download
                jn_updater_ui.progress = min(1.0, float(jn_updater_download["done"]) / max(jn_updater_download["total"], 1))
                jn_updater_download_state = jn_updater_download["state"]

            if jn_updater_download_state == "running":
                call screen jn_updater_install_screen(jn_updater_ui)

                if _return == "cancel":
                    $ jn_updater.cancelDownload()
                    $ jn_updater_done = True

            elif jn_updater_download_state == "done":
                if not jn_updater_waiting:
                    # the installer closes the app when it installs
                    $ jn_updater.saveBeforeLeaving()

                    if jn_updater.install(jn_updater_download["path"]):
                        $ jn_updater_waiting = True
                        $ jn_updater_ui.step = "installing"

                    else:
                        $ jn_updater.forgetLeaving()
                        $ jn_updater_ui.step = "error"
                        $ jn_updater_ui.message = _("The update could not be downloaded. The apk will open in your browser.")

                else:
                    # the player got out of the installer and is still here, the update did not happen
                    call screen jn_updater_install_screen(jn_updater_ui)

                    if _return == "quit":
                        $ jn_updater.forgetLeaving()
                        jump quit

            elif jn_updater_download_state == "cancelled":
                $ jn_updater_done = True

            elif jn_updater_download_state == "space":
                $ jn_updater_ui.step = "error"
                $ jn_updater_ui.message = _("There is not enough free space to download the update.")

            else:
                $ jn_updater_ui.step = "error"
                $ jn_updater_ui.message = _("The update could not be downloaded. The apk will open in your browser.")

        else:
            call screen jn_updater_install_screen(jn_updater_ui)
            $ jn_updater_answer = _return

            if jn_updater_answer == "cancel":
                if jn_updater_ui.step == "browser":
                    $ jn_updater.forgetLeaving()

                $ jn_updater_done = True

            elif jn_updater_answer == "quit":
                $ jn_updater.forgetLeaving()
                jump quit

            elif jn_updater_answer == "permission":
                $ jn_updater.openInstallSettings()

            elif jn_updater_answer == "proceed":
                if jn_updater_ui.step == "error" or not jn_updater_ui.can_install:
                    # the system may close the app while the browser downloads, so save first
                    $ jn_updater.saveBeforeLeaving()

                    $ jn_updater.openBrowser(jn_updater.apkUrl(jn_updater_info))

                    # stay here, the player decides when to leave
                    $ jn_updater_ui.step = "browser"

                else:
                    $ jn_updater.startDownload(jn_updater_info)
                    $ jn_updater_ui.step = "downloading"

    $ renpy.hide_screen("jn_updater_background")
    return
