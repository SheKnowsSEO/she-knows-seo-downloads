# GPT Escape Hatch downloads

Choose one desktop installer. If you use Chrome for backups, also download the extension. These are the public customer builds checked on 28 November 2026. The [customer installation guide](https://gptescapehatch.sheknowsseo.chatgpt.site/#download) includes illustrated steps.

| Your computer or browser | Download | Installation |
| --- | --- | --- |
| Mac with an Apple chip (M1 or newer, arm64), macOS 14.4 or later | [Apple Silicon 1.0.4 DMG](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.4/GPT-Escape-Hatch-1.0.4-macOS-Apple-Silicon.dmg) | Open the DMG and drag the app to Applications. |
| Mac with an Intel processor (x64), macOS 14.4 or later | [Intel 1.0.4 DMG](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.4/GPT-Escape-Hatch-1.0.4-macOS-Intel.dmg) | Open the DMG and drag the app to Applications. |
| Windows 10 version 1809 or later, or Windows 11, x64 | [Windows 1.0.2 installer](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.2/GPT-Escape-Hatch-1.0.2-Windows-x64-Setup.exe) | Run the per-user Setup.exe. |
| Google Chrome on a supported computer | [Chrome extension 0.3.4 ZIP](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.2/GPT-Escape-Hatch-Chrome-Extension-0.3.4.zip) | Extract to a permanent folder. In chrome://extensions, enable Developer mode, select **Load unpacked** and choose the folder containing manifest.json. |

On a Mac, open **Apple menu → About This Mac** to check the chip or processor and macOS version. An M1 iMac running macOS 12.7.2 is below the minimum for both Mac downloads. The Mac apps are locally signed and lack Apple notarisation. The Windows installer is unsigned. Follow your organisation’s installation policy.

## Release notes and setup

- **Mac 1.0.4** retains the Airtable connection diagnostics introduced in 1.0.3 and corrects bundled-component compatibility. In this release, install the standalone Chrome 0.3.4 ZIP linked above for the updated My GPTs scanner. Keep a backup of your desktop library before updating.
- **Windows 1.0.2** repairs the Chrome desktop connection. In **Connect accounts → ChatGPT → Not working? → Set up the Chrome extension → Connect extension**, enter the ID shown in chrome://extensions and select Chrome’s downloads folder.
- **Chrome 0.3.4** recognises newer editable GPT rows. When updating an unpacked copy, replace its files in the same folder and click **Reload**. Reconnect in the desktop app if the extension ID changes.
- Open **My GPTs** in the Chrome profile and workspace where you own the GPT or have edit access. Complete any sign-in or verification in that tab yourself. If an editor times out, open its **Configure** view manually, confirm that its fields are editable and retry the failed item. Review missing files before relying on a backup.
