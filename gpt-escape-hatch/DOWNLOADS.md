# GPT Escape Hatch downloads

The current setup update is **desktop 1.0.10, Chrome 0.3.8 and AI workflow plugins 0.1.8 (beta)**. Use the [customer download and setup guide](https://gptescapehatch.sheknowsseo.chatgpt.site/#download).

| Your computer or route | Download |
| --- | --- |
| Apple Silicon Mac (M1 or newer, arm64), macOS 14.4+ | [Apple Silicon 1.0.10 DMG](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-1.0.10-macOS-Apple-Silicon.dmg) |
| Intel Mac (x64), macOS 14.4+ | [Intel 1.0.10 DMG](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-1.0.10-macOS-Intel.dmg) |
| Windows 10 version 1809+ or Windows 11, x64 | [Windows 1.0.10 installer](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-1.0.10-Windows-x64-Setup.exe) |
| Google Chrome | [Chrome extension 0.3.8 ZIP](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-Chrome-0.3.8.zip) |
| ChatGPT / Codex AI workflow | [AI plugin 0.1.8](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-AI-0.1.8-ChatGPT.zip) |
| Claude AI workflow | [AI plugin 0.1.8](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/GPT-Escape-Hatch-AI-0.1.8-Claude.zip) |

[Release notes and all assets](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/tag/gpt-escape-hatch-v1.0.10) · [Current instructions](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/START-HERE.md) · [Checksums](https://github.com/SheKnowsSEO/she-knows-seo-downloads/releases/download/gpt-escape-hatch-v1.0.10/SHA256SUMS.txt).

## Requirements and setup

On a Mac, check **Apple menu → About This Mac** for chip/processor and macOS version. An M1 iMac on macOS 12.7.2 is below the minimum for both desktop downloads. These builds do not add older-macOS support. The Mac apps are not Apple-notarised and the Windows installer is unsigned. Follow your computer’s security policy; stop on a malware/damaged-file warning rather than disabling protections.

The separate AI plugins can be used without the desktop app. Your AI account must support plugin uploads, file execution for conversion, browser/desktop tools for capture and your authorised Airtable connection for saving. Availability varies by account; a plugin does not grant those tools or account permissions.

Back up your existing local library before updating. On Mac, drag the app from the DMG into Applications. On Windows, close the app and run the per-user Setup.exe.

For Chrome, extract the extension into a permanent folder. In chrome://extensions use **Load unpacked** and select the folder containing manifest.json. To update, replace the files in the same loaded folder and click **Reload**. Reconnect the desktop app if the extension ID changes.

In the desktop app choose **Connect accounts → ChatGPT → Not working? → Set up the Chrome extension → Connect extension**, enter the extension ID and select Chrome’s Downloads folder. Verify the startup test. Use only your own editable GPTs; complete sign-in and verification yourself. Keep the review window and authorised ChatGPT tab open.

Airtable connection checks verify access and structure; actual uploaded records and file bytes are checked separately. **Copy Airtable diagnostics** provides redacted troubleshooting information. Never send passwords or API keys in support messages.

## Knowledge files and testing

**Automatic knowledge-file recovery has not passed the Threads GPT live test.** Some editors expose filenames without a working original-download control. Supply your actual originals as a labelled fallback and keep missing files unresolved. A filename or recreated text is not an original backup.

Desktop 1.0.10 includes the setup, Configure/new-tab, Windows companion, handoff export, receipt and archive repairs described in the release notes. The newer local duplicate-matching source patch is not included in these binaries. Seven converted Claude behaviour cases and final uploaded-host acceptance remain open. Review the original content, conversion plan, file permissions and actual destination behaviour before relying on a result.
