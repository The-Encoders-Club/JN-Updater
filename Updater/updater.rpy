# JN-Updater: scan, download and install of Just Natsuki updates on Android.
# Based on the Android updater of Monika After Story (updater.rpy).

init -990 python:
    if hasattr(store, "jn_submod_utils"):
        store.jn_submod_utils.Submod(
            author="The Encoders Club",
            name="JN Updater",
            description=_("Check for and install Just Natsuki updates on Android."),
            version="1.0.0"
        )

init -989 python:
    if hasattr(store, "sup_utils"):
        store.sup_utils.SubmodUpdater(
            submod="JN Updater",
            user_name="The-Encoders-Club",
            repository_name="JN-Updater"
        )

init python in jn_updater:
    import hashlib
    import httplib
    import json
    import os
    import shutil
    import socket
    import threading
    import time
    import urllib
    import urllib2

    import store

    # updates-android.json is written by the SDK next to the apk, both are uploaded to the same place
    UPDATE_URL = "https://jn-updates.encodersclubservicies.dpdns.org/updates-android.json"

    USER_AGENT = "JN-Updater"
    CHECK_TIMEOUT = 10
    DOWNLOAD_TIMEOUT = 30
    BLOCK_SIZE = 256 * 1024
    FREE_SPACE_MARGIN = 1.1
    FOLDER_NAME = "apk_update"
    SHA256_LENGTH = 64

    STATE_CHECKING = "checking"
    STATE_BEHIND = "behind"
    STATE_UPDATED = "updated"
    STATE_TIMEOUT = "timeout"
    STATE_NO_OK = "no_ok"
    STATE_BAD_JSON = "bad_json"

    # info of the published apk when it is newer than the installed one
    update_info = None

    # version code of the installed apk, read once on the main thread
    installed_code = None

    # the notice on screen is shown once per published version code
    notice_pending = False
    announced_code = None

    # state of the running download, see startDownload
    download = None


    def log(message):
        store.jn_utils.log("JN-Updater: {0}".format(message))


    # JAVA ====================================================================
    # these methods live in PythonSDLActivity, in the SDK that builds the apk

    def _activity():
        from jnius import autoclass
        return autoclass("org.renpy.android.PythonSDLActivity").mActivity

    def readInstalledVersionCode():
        """
        Needs java, so call it from the main thread.
        """
        global installed_code

        try:
            installed_code = int(_activity().getInstalledVersionCode())

        except Exception as exception:
            log("could not read the installed version code: {0}".format(repr(exception)))

    def canInstall():
        """
        True if the app may ask the system to install an apk.
        """
        try:
            return bool(_activity().canInstallApks())

        except Exception as exception:
            log("could not read the install permission: {0}".format(repr(exception)))
            return False

    def install(path):
        """
        Opens the system installer. Returns True if it could be opened.
        """
        try:
            _activity().installApk(path)
            return True

        except Exception as exception:
            log("could not open the installer: {0}".format(repr(exception)))
            return False

    def openInstallSettings():
        """
        Opens the settings page where the player allows this app to install apps.
        """
        try:
            _activity().openInstallSettings()

        except Exception as exception:
            log("could not open the install settings: {0}".format(repr(exception)))


    # SCAN ====================================================================

    def parseVersion(version):
        """
        "1.3.5" -> (1, 3, 5). None if it is not a dotted number.
        """
        try:
            return tuple(int(part) for part in str(version).strip().split("."))

        except ValueError:
            return None

    def parseInfo(data):
        """
        Validates the content of updates-android.json. It comes from a server, so
        nothing of it is trusted. Raises ValueError if something is wrong.
        """
        try:
            info = {
                "version": str(data["version"]),
                "version_code": int(data["version_code"]),
                "file": str(data["file"]),
                "size": int(data["size"]),
                "sha256": str(data["sha256"]).lower(),
            }

        except (KeyError, TypeError) as exception:
            raise ValueError("incomplete update info: {0}".format(repr(exception)))

        name = info["file"]

        # the name ends up in a path of the storage, it must be a plain apk name
        if not name.endswith(".apk") or "/" in name or "\\" in name:
            raise ValueError("invalid file name")

        if info["size"] <= 0 or len(info["sha256"]) != SHA256_LENGTH:
            raise ValueError("invalid size or sha256")

        if parseVersion(info["version"]) is None:
            raise ValueError("invalid version")

        return info

    def isNewer(info, current_version, current_code):
        """
        The version of the game goes first, only the same version compares the
        version code, so a patch of the same version is still newer.
        """
        latest = parseVersion(info["version"])
        current = parseVersion(current_version)

        if current is None:
            raise ValueError("invalid installed version")

        if latest != current:
            return latest > current

        return current_code is not None and info["version_code"] > current_code

    def _open(url, timeout):
        request = urllib2.Request(url, headers={"User-Agent": USER_AGENT})
        return urllib2.urlopen(request, timeout=timeout)

    def fetch():
        """
        Reads updates-android.json and compares it with the installed apk.
        Returns a tuple (state, info), info is only set when behind.
        """
        try:
            response = _open(UPDATE_URL, CHECK_TIMEOUT)

            try:
                body = response.read()

            finally:
                response.close()

        except urllib2.HTTPError as exception:
            if exception.code == 404:
                # no apk update has been published, there is nothing to update to
                return (STATE_UPDATED, None)

            log("the server answered {0}".format(exception.code))
            return (STATE_NO_OK, None)

        except (urllib2.URLError, socket.error, httplib.HTTPException) as exception:
            log("could not connect: {0}".format(repr(exception)))
            return (STATE_TIMEOUT, None)

        try:
            info = parseInfo(json.loads(body))
            behind = isNewer(info, renpy.config.version, installed_code)

        except ValueError as exception:
            log("bad update info: {0}".format(repr(exception)))
            return (STATE_BAD_JSON, None)

        if behind:
            return (STATE_BEHIND, info)

        return (STATE_UPDATED, None)

    def check():
        """
        Scans and remembers the result. Blocks, so run it on a thread.
        Returns the state.
        """
        global update_info, notice_pending, announced_code

        state, info = fetch()

        if state == STATE_BEHIND:
            update_info = info

            if announced_code != info["version_code"]:
                announced_code = info["version_code"]
                notice_pending = True
                _refreshScreen()

        elif state == STATE_UPDATED:
            update_info = None
            notice_pending = False

        return state

    def _refreshScreen():
        try:
            renpy.restart_interaction()

        except Exception:
            # the interface is not up yet, the notice shows on the first interaction
            pass

    def startCheck():
        """
        Scans on a thread. Returns a dict whose "state" changes when it is done.
        """
        result = {"state": STATE_CHECKING, "started": time.time()}

        def run():
            try:
                result["state"] = check()

            except Exception as exception:
                log("the scan failed: {0}".format(repr(exception)))
                result["state"] = STATE_NO_OK

        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()

        return result

    def checkState(result):
        """
        The state of a scan started with startCheck, giving up after a while.
        """
        waited = time.time() - result["started"]

        if result["state"] == STATE_CHECKING and waited > CHECK_TIMEOUT:
            return STATE_TIMEOUT

        return result["state"]


    # DOWNLOAD ================================================================
    # The apk goes to a folder of the public storage, it is checked against the
    # sha256 of updates-android.json and handed to the system installer.

    def apkUrl(info):
        """
        The apk is next to updates-android.json
        """
        return UPDATE_URL.rpartition("/")[0] + "/" + urllib.quote(info["file"])

    def downloadFolder():
        return os.path.join(renpy.config.basedir, FOLDER_NAME)

    def removeDownload():
        shutil.rmtree(downloadFolder(), True)

    def _hasSpace(folder, size):
        if not hasattr(os, "statvfs"):
            return True

        stat = os.statvfs(folder)
        return stat.f_bavail * stat.f_frsize >= size * FREE_SPACE_MARGIN

    def cancelDownload():
        if download is not None and download["state"] == "running":
            download["state"] = "cancelled"

    def startDownload(info):
        """
        Starts the download on a thread. download holds its state:
            state - running, done, cancelled, space, bad or error
            done, total - bytes
            path - the apk, when done
        """
        global download

        download = {
            "state": "running",
            "done": 0,
            "total": info["size"],
            "path": None,
        }

        thread = threading.Thread(target=runDownload, args=(download, info))
        thread.daemon = True
        thread.start()

    def runDownload(current, info):
        """
        Blocks until the download ends, startDownload runs it on a thread.
        """
        try:
            folder = downloadFolder()

            # leftovers of an earlier download
            removeDownload()
            os.makedirs(folder)

            if not _hasSpace(folder, current["total"]):
                current["state"] = "space"
                return

            path = os.path.join(folder, info["file"])
            digest = hashlib.sha256()
            response = _open(apkUrl(info), DOWNLOAD_TIMEOUT)

            try:
                with open(path, "wb") as apk:
                    while current["state"] == "running":
                        block = response.read(BLOCK_SIZE)

                        if not block:
                            break

                        apk.write(block)
                        digest.update(block)
                        current["done"] += len(block)

            finally:
                response.close()

            if current["state"] != "running":
                # cancelled
                removeDownload()
                return

            if current["done"] != current["total"] or digest.hexdigest() != info["sha256"]:
                log("the download does not match its size or sha256")
                current["state"] = "bad"
                removeDownload()
                return

            current["path"] = path
            current["state"] = "done"

        except Exception as exception:
            log("the download failed: {0}".format(repr(exception)))
            current["state"] = "error"
            removeDownload()


    class InstallState(object):
        """
        What the download screen shows.
            step - ask, downloading, installing or error
            version - of the update
            can_install - the app is allowed to install apps
            progress - of the download, from 0 to 1
            message - of the error
        """
        def __init__(self, version):
            self.step = "ask"
            self.version = version
            self.can_install = False
            self.progress = 0.0
            self.message = None
