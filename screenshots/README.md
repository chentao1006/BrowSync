# Website screenshot assets

The eight homepage images for each of en, zh, de, es, fr, it, ja, and ko were captured from the actual native SwiftUI BrowSync 1.3.9 (93) interface on 2026-12-31. A screenshot-only local build used the identical view source and each native localization catalog, with temporary demonstration routing rules, domains, browser connection state, and tabs. Browser history, accounts, and private bookmarks were not read. Live sync, analytics, iCloud, Safari access, and StoreKit calls were disabled for the screenshot harness.

* 000001 Link Router; 000002 Bookmark Sync; 000003 rule editor; 000004 State Sync; 000005 Tab Sharing; 000006 Browsers; 000007 General; 000008 About.
* Native 1500×1304 Retina captures are composited at their original resolution on a soft opaque background. The browser-list and link-router laptop artwork also preserves the actual UI at its original scale and uses an illustrated device shell. The homepage device slide is composed at the same aspect ratio as the other carousel images to keep the height stable.
* Public image paths use a versioned query in generated HTML; full-resolution window close-ups open when the carousel is selected. Official App Store promotional artwork with as* filenames remains separate.
* scripts/website-copy/compose-screenshot.swift reproduces the two website image treatments from a native PNG (window, laptop, or laptop-home style). Add new native captures at the appropriate resolution, update the version in site-screenshots.py, and rebuild with scripts/build-website-locales.py.
