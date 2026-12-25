<div align="center">

[English] | [简体中文](README_zh.md)

<img width="860" src="assets/readme/header.jpg" alt="BrowSync, your browsers, better together">

**BrowSync** is a cross-browser routing and sync hub for macOS. It opens links in the right browser and keeps bookmarks, logins and tabs in sync between Safari, Chromium-based browsers and Firefox.

<a href="https://apps.apple.com/cn/app/id6784604835?mt=12"><img src="BrowSync/Resources/Marketing/download-on-app-store-en.svg" height="40" alt="Download on the App Store"></a> <a href="https://chrome.google.com/webstore/detail/nahmlhblgjnkkcmaiicngaepeepofpkh"><img src="BrowSync/Resources/Marketing/chrome-web-store-badge.png" height="40" alt="Available in the Chrome Web Store"></a> <a href="https://addons.mozilla.org/en-US/firefox/addon/brow-sync/"><img src="https://img.shields.io/badge/Firefox_Add--on-FF7139?style=for-the-badge&logo=firefox&logoColor=white" height="40" alt="Get the Firefox Add-on"></a>

[![Release](https://img.shields.io/github/v/release/chentao1006/BrowSync?style=flat&color=2f7df6&labelColor=17335f)](https://github.com/chentao1006/BrowSync/releases)
[![macOS 14+](https://img.shields.io/badge/macOS-14+-2f7df6?style=flat&labelColor=17335f&logo=apple&logoColor=white)](#installation)
[![Swift](https://img.shields.io/badge/Swift-5.10-2f7df6?style=flat&labelColor=17335f&logo=swift&logoColor=white)](#build-from-source)
[![MIT](https://img.shields.io/github/license/chentao1006/BrowSync?style=flat&color=2f7df6&labelColor=17335f)](LICENSE)

[Features](#features) | [Browsers](#supported-browsers) | [Installation](#installation) | [Privacy](#privacy) | [Architecture](#architecture)

</div>

## Features

| Link router | Bookmark sync |
|:---:|:---:|
| <img src="screenshots/en/000001.jpg" alt="Link Router with rules per app and domain"> | <img src="screenshots/en/000002.jpg" alt="Bookmark Sync with a two-way merge and a trash bin"> |
| Opens a link in the browser you chose, by domain, URL pattern, query string, source app or time of day | Real-time, with its own sync folder per browser, so your other bookmark folders stay untouched |
| **State sync** | **Tab sharing** |
| <img src="screenshots/en/000003.jpg" alt="State Sync with a strategy per website"> | <img src="screenshots/en/000004.jpg" alt="Tab Sharing with the participating browsers"> |
| Cookies, localStorage and sessionStorage, to stay logged in across browsers | See the open tabs of your other browsers, without incognito tabs, local pages and duplicates |

You decide which sites are synced with allow and block lists, and how conflicts are solved:

| Strategy | What it does |
|---|---|
| Primary wins | One browser is the source, the others follow |
| Latest activity wins | The browser you used last decides |
| Two-way merge | Changes from all browsers are combined |

The app itself is native SwiftUI with light and dark themes, a menu bar icon and launch at login. It is available in English, Chinese, German, Spanish, French, Italian, Japanese and Korean. Rules, settings and site preferences can be synced between your Macs through iCloud.

<details>
<summary>More screenshots</summary>

| Installed browsers | Browser extension |
|:---:|:---:|
| <img src="screenshots/en/000007.jpg" alt="Installed browsers with their connection status"> | <img src="screenshots/en/000008.jpg" alt="Extension popup with shared tabs"> |
| **General settings** | **About** |
| <img src="screenshots/en/000005.jpg" alt="General settings"> | <img src="screenshots/en/000006.jpg" alt="About tab with updates and diagnostics"> |

</details>

## Supported browsers

| Engine | Browsers |
|---|---|
| WebKit | Safari, Orion |
| Chromium | Chrome, Arc, Edge, Brave, Vivaldi, Opera, Yandex Browser, Helium, BrowserOS |
| Gecko | Firefox, LibreWolf |

Any other Chromium-based browser can be added in the **Browsers** tab with **Add Custom Browser...**. Select its `.app` file from the Applications folder.

## Installation

1. Get the app from the [App Store](https://apps.apple.com/cn/app/id6784604835?mt=12), or with Homebrew:

   ```bash
   brew install --cask chentao1006/tap/browsync
   ```

2. Install the extension in each browser:

   | Browser | Extension |
   |---|---|
   | Chrome, Edge, Arc and other Chromium browsers | [Chrome Web Store](https://chrome.google.com/webstore/detail/nahmlhblgjnkkcmaiicngaepeepofpkh) |
   | Firefox | [Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/brow-sync/) |
   | Safari | Included in the app, turn it on in Safari under Settings, Extensions |

3. Chrome and Firefox browsers ask for approval in the app the first time they connect.

> [!IMPORTANT]
> Link routing only works when BrowSync is your default browser in the macOS settings.

## Privacy

Syncing and routing happen on your Mac. The extensions talk to the app through a local WebSocket at `127.0.0.1:62333` and `[::1]:62333`, which does not listen on your network. Bookmarks, cookies, local storage and tabs stay on your machine, no external server is involved.

On the first start the app asks whether it may send anonymous usage statistics. You can change that later in the **About** tab.

<details>
<summary>How browsers are approved</summary>

The Safari extension ships with the app and connects automatically. Chrome and Firefox browsers need your approval on their first connection. It is saved per browser on this Mac, so restarts and reconnects do not ask again. Approving Chrome does not approve Edge or another Chromium browser, and no sync messages are accepted before approval. While it is pending the extension is turned away, it reconnects by itself once you approve it.

If you chose **Don't Allow** by accident, the browser list shows **Connection Denied** and a **Reauthorize** button. **General Settings, Extension Access** lists denied browsers too and offers **Reset Extension Access**, which revokes all Chrome and Firefox approvals and disconnects all extensions. Safari reconnects automatically.

Missing, null, duplicate, website and malformed Origins are rejected before registration or data access. The server accepts the published BrowSync Chromium extension Origin, Firefox extension Origins require confirmation.

A browser-managed Origin helps reject a different browser extension, but local native programs can forge an Origin, and the browser ID in registration is self-reported. Strong client identity requires a credential verified by the app, which the current extension protocol does not provide.

</details>

## Architecture

```mermaid
flowchart LR
    S[Safari extension] <--> D
    C[Chromium extension] <--> D
    F[Firefox extension] <--> D
    D{{BrowSync daemon<br>ws://127.0.0.1:62333}} <--> A[BrowSync app<br>SwiftUI]
    A <--> I[(iCloud<br>rules and settings)]
    L[Clicked link] --> A
    A -- routing rules --> B[Chosen browser]
```

| Folder | Content |
|---|---|
| `BrowSync/` | macOS app: views, daemon, browser scanner, rules engine and sync service |
| `SafariExtension/` | Safari Web Extension |
| `ChromiumExtension/` | Shared MV3 extension for Chromium browsers |
| `FirefoxExtension/` | MV3 extension with Firefox-specific settings |
| `BrowSync.xcodeproj` | Xcode project |
| `BrowSync.entitlements` | App entitlements |

<details>
<summary>Folders in detail</summary>

```text
BrowSync/                   # macOS app (Swift, SwiftUI)
├── App/                    # Entry point, AppState
├── Views/                  # Tabs for browsers, rules and sync
├── Core/                   # DaemonServer, BrowserScanner
├── Models/                 # Browser, RouterModels, SyncModels, WSMessage
├── Services/               # SyncService, SettingsService and others
└── Resources/              # Info.plist, app icon, marketing images

ChromiumExtension/          # FirefoxExtension/ has the same structure
├── manifest.json
├── background/
│   └── service-worker.js   # WebSocket client, bookmarks, cookies and tabs
├── content/
│   └── content-script.js   # localStorage and sessionStorage
├── popup/
└── _locales/
```

Your data is stored here:

```text
~/Library/Application Support/BrowSync/
├── sites/                  # Sync state per site
├── bookmarks/              # Snapshots of synced bookmarks
├── logs/                   # sync-YYYY-MM-DD.log
└── settings.json           # All app settings
```

</details>

<details>
<summary>WebSocket protocol and bundle IDs</summary>

Registration:

```json
{ "type": "register", "browser": "chrome", "instanceId": "chrome-main" }
```

Heartbeat, every 30 seconds:

```json
{ "type": "heartbeat" }
```

Sync:

```json
{
  "type": "sync",
  "browser": "safari",
  "site": "chatgpt.com",
  "category": "bookmarks",
  "payload": { "kind": "bookmarks", "bookmarks": [] },
  "messageId": "uuid",
  "timestamp": 1234567890
}
```

| Part | ID |
|---|---|
| App | `com.ct106.browsync` |
| Safari extension | `com.ct106.browsync.extension` |
| App Group | `group.com.ct106.browsync` |

</details>

## Build from source

You need macOS 14 or later, Xcode 15 or later and Swift 5.10 or later.

```bash
git clone https://github.com/chentao1006/browsync.git
cd browsync
open BrowSync.xcodeproj
```

In Xcode, select the **BrowSync** target, set your **Development Team** under **Signing & Capabilities** and press <kbd>⌘</kbd> <kbd>R</kbd>. The tests run with `./test.sh`.

<div align="center"><sub>

[Releases](https://github.com/chentao1006/BrowSync/releases) | [MIT License](LICENSE)

</sub></div>
