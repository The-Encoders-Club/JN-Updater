<div align="center">

# 🐱 JN-Updater

**Update Just Natsuki on your phone from inside the game.**

A message appears when there is a new version or patch. Tap it and update in two ways: open the apk in your browser, or let the game download and install it for you.

🔔 Update message · 🖥️ Fullscreen updater · 🔒 Verified download · 🌎 Spanish translation

</div>

> [!NOTE]
> JN-Updater works on Android only for now. The permission to install apps is optional: you can update without it.

> [!CAUTION]
> This is an unofficial submod made by The Encoders Club. It is not part of Just Natsuki and it does not change any file of the game: everything it needs is inside the `Updater` folder, and deleting that folder removes it completely.

## 📖 About

Just Natsuki on Android has no way to update itself. You have to find the new apk, download it and install it by hand.

JN-Updater adds the update to the game. When there is a new version or patch, a small message appears in the corner of the screen. Tap it to open the updater, which can take you to the apk or, if you allow it, install the update without leaving the game.

<div align="center">

<img src="docs/update-message.jpg" alt="The update message in the corner of the game" width="700">

</div>

## 🔄 Two ways to update

1. 🌐 **By default:** **Proceed** opens the apk in your browser. You download it there and install it by hand. No permission is needed.
2. 📲 **With the permission to install apps:** **Proceed** downloads the apk and opens the system installer. You only follow the installer. The permission is allowed once, from the updater.

## ✨ Features

* 🔔 **Update message:** checks for a new version when the game starts and shows a small message in the corner when there is one. It appears once for each published version or patch, while Natsuki is idle.
* 🔘 **Update now! button:** the button of the game opens the updater instead of the browser, starting at "Checking for updates...".
* 🌐 **Open the apk in your browser:** the default. **Proceed** opens the apk so you can download it and install it by hand, with no permission needed.
* 📲 **Install from the game:** if you allow the permission to install apps, **Proceed** downloads the apk and opens the system installer for you.
* 🔒 **Verified download:** when the game downloads the apk, it is verified before the installer opens, so a broken or incomplete file is never installed.
* 🖥️ **Updater page:** a fullscreen page in the style of the game, with a progress bar and animated cats.
* 🧭 **Extras menu:** also available from **Extras > Update Just Natsuki**, in case you want to check on your own.
* 🧹 **Clean up:** an apk downloaded by the game is deleted the next time the game starts.
* 🌎 **Spanish translation** included.

> [!TIP]
> The submod has no images of its own. The cats, the buttons and the message are drawn with assets of the game and code.

## 📥 Install

1. 📦 Download the zip from the [releases](../../releases).
2. 📂 Unzip it and copy the `Updater` folder into `game/submods/` of Just Natsuki. On Android that is `Just Natsuki/game/submods/`.
3. ▶️ Open the game. The submod starts on its own, there is nothing to set up.

To remove it, delete the `Updater` folder.

## 🚀 How to update

1. 👆 Tap the message that appears in the corner, or the **Update now!** button of the game, or go to **Extras > Update Just Natsuki**.
2. 🔎 Wait for "Checking for updates...". If there is a new version, choose **Update**.
3. ✅ On the updater page, choose **Proceed**. By default the apk opens in your browser: download it and install it by hand.
4. 📲 To install from the game instead, choose **Permissions** first, allow installing apps for Just Natsuki and come back. Now **Proceed** downloads the update and opens the system installer. Follow it and open Just Natsuki again.

> [!TIP]
> You can allow the permission once and it stays that way, so the next updates install from the game.

## 🖼️ Screenshots

<div align="center">

**The question that opens when you tap the message**

<img src="docs/update-question.jpg" alt="New update available, with Update and Cancel" width="700">

**The updater page, without the permission to install apps**

<img src="docs/updater-default.jpg" alt="The updater page with Proceed, Permissions and Cancel" width="700">

**The updater page, with the permission allowed**

<img src="docs/updater-with-permission.jpg" alt="The updater page with Proceed and Cancel" width="700">

**Downloading the update**

<img src="docs/updater-downloading.jpg" alt="The updater page with a progress bar" width="700">

**The apk opened in your browser**

<img src="docs/updater-browser.jpg" alt="The updater page after the apk was opened in the browser" width="700">

</div>

## 🙏 Credits

* The Just Natsuki team, for the game.
* The Encoders Club, for making and hosting this submod.

## 📜 License

JN-Updater is free software, released under the GNU General Public License v3.0. You can use it, study it, change it and share it under the terms of that license. The full text is in the [LICENSE](LICENSE) file.

<div align="center">

<img src="https://img.shields.io/badge/Platform-Android-3DDC84?style=flat-square&logo=android&logoColor=white" alt="Platform: Android">
<img src="https://img.shields.io/badge/Engine-Ren'Py_6.99-ff6699?style=flat-square" alt="Engine: Ren'Py 6.99">
<img src="https://img.shields.io/badge/Type-Submod-bb5599?style=flat-square" alt="Type: Submod">
<img src="https://img.shields.io/badge/License-GPL--3.0-blue?style=flat-square&logo=github" alt="License: GPL-3.0">

</div>
