# JN-Updater: the notice, the check panel and the download screen.

# the notice slides down, stays a while and goes back up
transform jn_updater_slide:
    ypos -40
    linear 1.0 ypos 0
    time 11.0
    linear 1.0 ypos -40

# waits for the scan, then shows the notice once
screen jn_updater_overlay():
    if jn_updater.shouldShowNotice():
        timer 0.1 action Function(jn_updater.showNotice)

# drawn by code, so the submod needs no images and the text can be translated
screen jn_updater_notice():
    zorder 150

    button at jn_updater_slide:
        xalign 1.0
        xsize 640
        ysize 40
        background Solid("#ffe6f4")
        hover_background Solid("#ffffff")
        action [Hide("jn_updater_notice"), Function(jn_updater.openFromNotice)]

        text _("Update available! Tap here to update"):
            xalign 0.5
            yalign 0.5
            size 22
            color "#000000"
            outlines []

    timer 12.0 action Hide("jn_updater_notice")

screen jn_updater_check_screen(state):
    modal True
    zorder 200

    style_prefix "confirm"

    add "gui/overlay/confirm.png"

    frame:
        xsize 800

        vbox:
            xalign 0.5
            yalign 0.5
            spacing 30

            if state == jn_updater.STATE_CHECKING:
                text _("Checking for updates...") style "jn_updater_text"

            elif state == jn_updater.STATE_BEHIND:
                text _("New update available!") style "jn_updater_text"

            elif state == jn_updater.STATE_UPDATED:
                text _("No update found.") style "jn_updater_text"

            elif state == jn_updater.STATE_TIMEOUT:
                text _("Connection timed out.") style "jn_updater_text"

            elif state == jn_updater.STATE_NO_OK:
                text _("Server returned bad response.") style "jn_updater_text"

            else:
                text _("Server returned bad JSON.") style "jn_updater_text"

            hbox:
                xalign 0.5
                spacing 100

                if state == jn_updater.STATE_UPDATED:
                    textbutton _("Ok{#jn_updater}") action Return("close")

                else:
                    if state == jn_updater.STATE_BEHIND:
                        textbutton _("Update{#jn_updater}") action Return("update")

                    elif state != jn_updater.STATE_CHECKING:
                        textbutton _("Retry{#jn_updater}") action Return("retry")

                    textbutton _("Cancel{#jn_updater}") action Return("close")

    # comes back every so often to read the state of the scan
    timer 0.5 action Return("tick")

screen jn_updater_install_screen(u):
    modal True
    zorder 200

    style_prefix "confirm"

    add "gui/overlay/confirm.png"

    frame:
        xsize 900

        vbox:
            xalign 0.5
            yalign 0.5
            spacing 30

            if u.step == "error":
                text _("An error has occured:") style "jn_updater_text"
                text "[u.message!t]" style "jn_updater_text"

            elif u.step == "installing":
                text _("Follow the installer to finish the update, then open Just Natsuki again.") style "jn_updater_text"

            elif u.step == "downloading":
                text _("Downloading the update...") style "jn_updater_text"

                bar:
                    value u.progress
                    range 1.0
                    xalign 0.5
                    xsize 600
                    ysize 24
                    left_bar Solid("#cc6699")
                    right_bar Solid("#ffffff")
                    thumb None

            else:
                text _("Version [u.version] is available. Do you want to install it?") style "jn_updater_text"

                if not u.can_install:
                    text _("Allow installing apps in Permissions so the update installs by itself. If you prefer not to, you can install the update manually by clicking the Proceed button.") style "jn_updater_text"

            hbox:
                xalign 0.5
                spacing 60

                if u.step == "installing":
                    textbutton _("Quit{#jn_updater}") action Return("quit")

                elif u.step == "downloading":
                    textbutton _("Cancel{#jn_updater}") action Return("cancel")

                else:
                    textbutton _("Proceed{#jn_updater}") action Return("proceed")

                    if u.step == "ask" and not u.can_install:
                        textbutton _("Permissions{#jn_updater}") action Return("permission")

                    textbutton _("Cancel{#jn_updater}") action Return("cancel")

    # comes back every so often so the progress and the permission are read again
    timer 0.5 action Return("tick")

style jn_updater_text is confirm_prompt_text:
    size 26
    xalign 0.5
