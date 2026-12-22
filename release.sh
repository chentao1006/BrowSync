#!/bin/bash

# Configuration
# Ensure we use the newer git from Homebrew if available, as older git versions (like 2.33)
# do not support gpg.format = ssh and will fail to parse ~/.gitconfig.
export PATH="/opt/homebrew/bin:$PATH"
PLIST_PATH="BrowSync/Resources/Info.plist"
VERSIONED_PLISTS=(
    "BrowSync/Resources/Info.plist"
    "SafariExtension/Info.plist"
    "BrowSync/Resources/InfoAppStore.plist"
    "SafariExtension/InfoAppStore.plist"
    "SafariExtension/InfoLegacy.plist"
    "SafariExtension/InfoLegacyAppStore.plist"
)
RESULT_DIR="./dist"

# Helper function to get current version
get_current_version() {
    grep -A 1 "CFBundleShortVersionString" "$PLIST_PATH" | grep "<string>" | sed -E 's/.*<string>(.*)<\/string>.*/\1/'
}

# Helper function to get current build
get_current_build() {
    grep -A 1 "CFBundleVersion" "$PLIST_PATH" | grep "<string>" | sed -E 's/.*<string>(.*)<\/string>.*/\1/'
}

update_plist_version() {
    local plist_path="$1"
    sed -i '' -E "/<key>CFBundleShortVersionString<\/key>/{n;s/<string>.*<\/string>/<string>$NEW_VERSION<\/string>/;}" "$plist_path"
    sed -i '' -E "/<key>CFBundleVersion<\/key>/{n;s/<string>.*<\/string>/<string>$NEW_BUILD<\/string>/;}" "$plist_path"
}

cleanup_old_extension_packages() {
    local current_chromium="${RESULT_DIR}/ChromiumExtension-v${NEW_VERSION}.zip"
    local current_firefox="${RESULT_DIR}/FirefoxExtension-v${NEW_VERSION}.zip"

    for package in "${RESULT_DIR}"/ChromiumExtension-v*.zip "${RESULT_DIR}"/FirefoxExtension-v*.zip; do
        [ -e "$package" ] || continue
        if [ "$package" != "$current_chromium" ] && [ "$package" != "$current_firefox" ]; then
            rm -f "$package"
            echo "🧹 Removed old extension package: $package"
        fi
    done
}

# Store archives live in Xcode's standard archive directory, not dist (Sparkle).
archive_app_store() {
    local archive_date archive_time archive_dir archive_path app_plist
    archive_date=$(date +%F)
    archive_time=$(date +%H.%M.%S)
    archive_dir="$HOME/Library/Developer/Xcode/Archives/$archive_date"
    archive_path="$archive_dir/BrowSync App Store $NEW_VERSION ($NEW_BUILD) $archive_time-$$.xcarchive"

    echo "📦 Archiving BrowSync for the Mac App Store..."
    mkdir -p "$archive_dir" || return 1
    if ! xcodebuild archive \
        -project BrowSync.xcodeproj \
        -scheme BrowSyncAppStore \
        -configuration Release \
        -destination 'generic/platform=macOS' \
        -archivePath "$archive_path" \
        -allowProvisioningUpdates; then
        echo "❌ App Store archive failed. The community release was already published." >&2
        return 1
    fi

    app_plist="$archive_path/Products/Applications/BrowSync.app/Contents/Info.plist"
    if [ ! -f "$archive_path/Info.plist" ] || [ ! -f "$app_plist" ] ||
        [ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$app_plist")" != "$NEW_VERSION" ] ||
        [ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$app_plist")" != "$NEW_BUILD" ]; then
        echo "❌ App Store archive is missing or has the wrong version/build: $archive_path" >&2
        return 1
    fi

    echo "✅ App Store archive ready: $archive_path"
    if ! open -a Xcode "$archive_path"; then
        echo "❌ Could not open Organizer. Open the archive manually: $archive_path" >&2
        return 1
    fi
    echo "✅ Opened the App Store archive in Xcode Organizer."
}

CURRENT_VERSION=$(get_current_version)
CURRENT_BUILD=$(get_current_build)

echo "----------------------------------------"
echo "Current Version: $CURRENT_VERSION"
echo "Current Build  : $CURRENT_BUILD"
echo "----------------------------------------"

SKIP_BUILD=false
NEW_VERSION_ARG=""

# Parse arguments
while [[ "$#" -gt 0 ]]; do
    case $1 in
        -s|--skip-build) SKIP_BUILD=true ;;
        *) NEW_VERSION_ARG="$1" ;;
    esac
    shift
done

if [ "$SKIP_BUILD" = "true" ]; then
    # When skipping build, default to current version/build if not specified
    if [ -z "$NEW_VERSION_ARG" ]; then
        NEW_VERSION="$CURRENT_VERSION"
    else
        NEW_VERSION="$NEW_VERSION_ARG"
    fi
    NEW_BUILD="$CURRENT_BUILD"
    echo "⏩ Skipping build step. Using current version $NEW_VERSION (Build $NEW_BUILD)."
else
    # When building, we need a new version (prompt if not provided)
    if [ -z "$NEW_VERSION_ARG" ]; then
        read -p "Enter NEW Version (Current: $CURRENT_VERSION, press Enter to keep current): " NEW_VERSION
    else
        NEW_VERSION="$NEW_VERSION_ARG"
    fi

    if [ -z "$NEW_VERSION" ]; then
        NEW_VERSION="$CURRENT_VERSION"
        echo "Using current version: $NEW_VERSION"
    fi

    # Determine NEW_BUILD (Always increment for new builds)
    NEW_BUILD=$((CURRENT_BUILD + 1))
    
    echo "🚀 Preparing local release $NEW_VERSION (Build $NEW_BUILD)..."

    # 1. Update Version Files
    for plist_path in "${VERSIONED_PLISTS[@]}"; do
        update_plist_version "$plist_path"
    done
    
    # Update Extension manifests
    sed -i '' -E "s/\"version\": \".*\"/\"version\": \"$NEW_VERSION\"/" "ChromiumExtension/manifest.json"
    sed -i '' -E "s/\"version\": \".*\"/\"version\": \"$NEW_VERSION\"/" "FirefoxExtension/manifest.json"
    sed -i '' -E "s/\"version\": \".*\"/\"version\": \"$NEW_VERSION\"/" "SafariExtension/Resources/manifest.json"
    sed -i '' -E "s/\"version\": \".*\"/\"version\": \"$NEW_VERSION\"/" "SafariExtension/LegacyResources/manifest.json"

    echo "✅ Local configuration updated."
    # xcodegen > /dev/null (Removed: to allow manual Xcode settings to be preserved)

    # 2. Package Extensions
    echo "📦 Packaging Chromium Extension..."
    mkdir -p "${RESULT_DIR}"
    cd ChromiumExtension
    zip -r "../${RESULT_DIR}/ChromiumExtension-v${NEW_VERSION}.zip" * -x "*.DS_Store" -x "*.git*" > /dev/null
    cd ..

    echo "📦 Packaging Firefox Extension..."
    cd FirefoxExtension
    zip -r "../${RESULT_DIR}/FirefoxExtension-v${NEW_VERSION}.zip" * -x "*.DS_Store" -x "*.git*" > /dev/null
    cd ..

    downloads_dir="${HOME}/Downloads"
    cp -f "${RESULT_DIR}/ChromiumExtension-v${NEW_VERSION}.zip" "$downloads_dir/"
    cp -f "${RESULT_DIR}/FirefoxExtension-v${NEW_VERSION}.zip" "$downloads_dir/"
    echo "✅ Extension packages copied to $downloads_dir"

    # 3. Run Local Build
    chmod +x package.sh
    if ! ./package.sh "$NEW_VERSION"; then
        echo "❌ Local build failed." >&2
        exit 1
    fi

    if [ ! -f "${RESULT_DIR}/BrowSync.dmg" ]; then
        echo "❌ Local Build Failed: BrowSync.dmg not found in ${RESULT_DIR}"
        exit 1
    fi
fi

# 3. Git Operations
git add .
# Check if there are changes to commit
if git diff-index --quiet HEAD --; then
    echo "ℹ️ No changes to commit."
else
    git commit -m "chore: release version $NEW_VERSION build $NEW_BUILD"
fi

# Check if tag already exists and handle accordingly (gh release delete handles it later, but git tag might fail)
if git rev-parse "v$NEW_VERSION" >/dev/null 2>&1; then
    echo "ℹ️ Tag v$NEW_VERSION already exists locally, will overwrite if needed during release."
    git tag -d "v$NEW_VERSION" >/dev/null 2>&1
fi
git tag -m "Release v$NEW_VERSION" "v$NEW_VERSION"



echo "📦 Code committed and tagged locally."

# 4. Push and Upload to GitHub
BRANCH=$(git symbolic-ref --short HEAD)
git push origin "$BRANCH"
git push origin "v$NEW_VERSION"

# Use GitHub CLI to create release and upload assets
if command -v gh >/dev/null 2>&1; then
    echo "📡 Creating GitHub Release and uploading assets..."
    
    # DMG is the primary asset
    ASSETS=("${RESULT_DIR}/BrowSync.dmg")
    
    # If re-releasing the same version, we need to delete the old one first
    echo "🧹 Removing existing release and tag if they exist..."
    gh release delete "v$NEW_VERSION" --yes 2>/dev/null || true
    git push origin --delete "v$NEW_VERSION" 2>/dev/null || true
    git tag -d "v$NEW_VERSION" 2>/dev/null || true

    gh release create "v$NEW_VERSION" \
        "${ASSETS[@]}" \
        --title "Release v$NEW_VERSION" \
        --notes "Automatic local release of version $NEW_VERSION (Build $NEW_BUILD)"
    
    if [ $? -eq 0 ]; then
        echo "🎉 Release completed successfully!"
        cleanup_old_extension_packages
        if [ "${SKIP_HOMEBREW_RELEASE:-0}" = "1" ]; then
            echo "⏭️  Skipping Homebrew release because SKIP_HOMEBREW_RELEASE=1."
        else
            echo "🍺 Updating Homebrew tap..."
            chmod +x release-to-brew.sh
            if ./release-to-brew.sh "${RESULT_DIR}/BrowSync.dmg" "$NEW_VERSION"; then
                echo "🍺 Homebrew tap updated successfully!"
            else
                echo "❌ Error: Homebrew tap update failed. GitHub Release was created, but the cask may need to be updated manually."
                exit 1
            fi
        fi

        # 5. Build the Mac App Store version after the community release.
        if [ "$SKIP_BUILD" = "true" ]; then
            echo "⏩ Skipping App Store archive (--skip-build)."
        elif ! archive_app_store; then
            exit 1
        fi
    else
        echo "❌ Error: GitHub Release failed to create. Please check the error above."
        exit 1
    fi
else
    echo "⚠️  Note: GitHub CLI (gh) not found or not authenticated. Please upload ${RESULT_DIR}/BrowSync.dmg and appcast.xml manually to the GitHub release page."
fi
