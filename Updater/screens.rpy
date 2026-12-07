# JN-Updater: the notice, the check panel and the updater page.

init python in jn_updater:
    import store

    def catImage(red, green, blue):
        """
        One cat of the dialogue box of Just Natsuki, in the color given. The red of
        a pixel tells the cat from the background of the box, so the submod needs
        no images of its own.
        """
        return store.im.MatrixColor(
            store.im.Crop("mod_assets/panels/textbox.png", (50, 6, 53, 51)),
            store.im.matrix([
                0, 0, 0, 0, red,
                0, 0, 0, 0, green,
                0, 0, 0, 0, blue,
                6.9, 0, 0, 0, -0.1,
                0, 0, 0, 0, 1,
            ]))

    def boxImage(red=0.73, green=0.42, blue=0.66):
        """
        The box of the buttons of Just Natsuki, with its frame tinted, pink if no
        color is given.
        """
        return store.Frame(
            store.im.MatrixColor(
                "mod_assets/panels/frame.png",
                store.im.matrix.tint(red, green, blue) * store.im.matrix.opacity(2.0)),
            4, 4)

    def noticeHoverImage():
        """
        The card of the notice while it is touched: a brighter frame over plum.
        """
        return store.LiveComposite(
            (300, 80),
            (0, 0), boxImage(1.0, 0.67, 0.80),
            (4, 4), store.Solid("#4a1f3c", xysize=(292, 72)))

# the cats of the page and the one of the notice
image jn_updater_cat = jn_updater.catImage(0.200, 0.173, 0.184)
image jn_updater_cat_light = jn_updater.catImage(1.0, 1.0, 1.0)

# the notice comes in from the right, stays a while and goes back out
transform jn_updater_slide:
    xoffset 316
    ease 0.6 xoffset -16
    time 11.4
    ease 0.6 xoffset 316

# waits for the scan, then shows the notice once
screen jn_updater_overlay():
    if jn_updater.shouldShowNotice():
        timer 0.1 action Function(jn_updater.showNotice)

# a small card in the corner, drawn by code so the text can be translated
screen jn_updater_notice():
    zorder 150

    button at jn_updater_slide:
        style "jn_updater_notice_card"
        xalign 1.0
        ypos 16
        action [Hide("jn_updater_notice"), Function(jn_updater.openUpdater)]

        fixed:
            add Solid("#bb5599", xysize=(72, 72))
            add "jn_updater_cat_light" xpos 9 ypos 11

            text _("New update!"):
                style "jn_updater_notice_title"
                xpos 84
                ypos 7

            text _("Tap here to update"):
                style "jn_updater_notice_body"
                xpos 84
                ypos 47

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

# the cats drift up and to the left. They move exactly one step of their pattern,
# 101 to the side and two rows up, so the loop has no jump
transform jn_updater_drift:
    subpixel True
    xoffset 0 yoffset 0
    linear 6.0 xoffset -101 yoffset -100
    repeat

# the page behind the updater, a screen of its own so the cats do not start over
# each time the updater page is called again
screen jn_updater_background():
    zorder 199

    add Solid("#19171a")

    # more cats than fit on the page, so there are always some coming in
    fixed:
        at jn_updater_drift

        for row in range(-1, 17):
            for column in range(-1, 15):
                add "jn_updater_cat" xpos (33 + column * 101 + (row % 2) * 50) ypos (34 + row * 50)

    # the frame around the page and the line under the title
    for line in ((0, 0, 1280, 3), (0, 717, 1280, 3), (0, 0, 3, 720), (1277, 0, 3, 720), (60, 122, 1160, 2)):
        frame:
            style "jn_updater_line"
            xpos line[0]
            ypos line[1]
            xsize line[2]
            ysize line[3]

# a whole page: title on top, buttons at the bottom
screen jn_updater_install_screen(u):
    modal True
    zorder 200

    text _("Updater{#jn_updater}"):
        style "jn_updater_title"
        xpos 60
        ypos 48

    vbox:
        xpos 60
        ypos 165
        xsize 1160
        spacing 28

        if u.step == "error":
            text _("An error has occured:") style "jn_updater_heading"
            text "[u.message!t]" style "jn_updater_body"

        elif u.step == "installing":
            text _("Follow the installer to finish the update, then open Just Natsuki again.") style "jn_updater_body"

        elif u.step == "browser":
            text _("The apk was opened in your browser. Install it from there, then open Just Natsuki again.") style "jn_updater_body"

        elif u.step == "downloading":
            text _("Downloading the update...") style "jn_updater_heading"

            bar:
                value u.progress
                range 1.0
                xsize 1160
                ysize 30
                left_bar Solid("#bb5599")
                right_bar Solid("#ffc6e8")
                thumb None

            text "{0}%".format(int(u.progress * 100)):
                style "jn_updater_body"
                xalign 0.5

        else:
            text _("Version [u.version] is available. Do you want to install it?") style "jn_updater_heading"

            if not u.can_install:
                text _("Allow installing apps in Permissions so the update installs by itself. If you prefer not to, you can install the update manually by clicking the Proceed button.") style "jn_updater_body"

    hbox:
        xpos 60
        ypos 610
        spacing 24

        if u.step == "installing":
            textbutton _("Quit{#jn_updater}") style "jn_updater_button" action Return("quit")

        elif u.step == "browser":
            textbutton _("Quit{#jn_updater}") style "jn_updater_button" action Return("quit")
            textbutton _("Cancel{#jn_updater}") style "jn_updater_button" action Return("cancel")

        elif u.step == "downloading":
            textbutton _("Cancel{#jn_updater}") style "jn_updater_button" action Return("cancel")

        else:
            textbutton _("Proceed{#jn_updater}") style "jn_updater_button" action Return("proceed")

            if u.step == "ask" and not u.can_install:
                textbutton _("Permissions{#jn_updater}") style "jn_updater_button" action Return("permission")

            textbutton _("Cancel{#jn_updater}") style "jn_updater_button" action Return("cancel")

    # comes back every so often so the progress and the permission are read again
    timer 0.5 action Return("tick")

style jn_updater_text is confirm_prompt_text:
    size 26
    xalign 0.5

style jn_updater_title is gui_text:
    font "gui/font/RifficFree-Bold.ttf"
    size 46
    color "#fff"
    outlines [(6, "#b59", 0, 0), (3, "#b59", 2, 2)]

style jn_updater_heading is gui_text:
    font "gui/font/RifficFree-Bold.ttf"
    size 30
    color "#fff"
    outlines [(4, "#b59", 0, 0), (2, "#b59", 2, 2)]

style jn_updater_body is gui_text:
    size 30
    color "#f4e6ec"
    outlines []

style jn_updater_line is default:
    background Solid("#bb5599")

style jn_updater_button is default:
    xsize 240
    ysize 60
    background jn_updater.boxImage()
    hover_background Solid("#bb5599")
    hover_sound gui.hover_sound
    activate_sound gui.activate_sound

style jn_updater_notice_card is default:
    xsize 300
    ysize 80
    padding (4, 4)
    background jn_updater.boxImage()
    hover_background jn_updater.noticeHoverImage()
    hover_sound gui.hover_sound
    activate_sound gui.activate_sound

style jn_updater_notice_title is default:
    font "gui/font/RifficFree-Bold.ttf"
    size 22
    color "#fff"
    outlines [(3, "#b59", 0, 0), (1, "#b59", 2, 2)]

style jn_updater_notice_body is default:
    size 18
    color "#f4e6ec"
    hover_color "#fff"
    outlines []

style jn_updater_button_text is default:
    font "gui/font/RifficFree-Bold.ttf"
    size 26
    color "#fff"
    outlines [(4, "#b59", 0, 0), (2, "#b59", 2, 2)]
    hover_outlines [(4, "#fac", 0, 0), (2, "#fac", 2, 2)]
    xalign 0.5
    yalign 0.5
