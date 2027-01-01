#!/bin/bash
# Quick start installer for macOS: installs the plugin for the current user.
#
#   curl -fsSL https://raw.githubusercontent.com/realworldbuilder/obs-image-reaction/main/install.sh | bash
#
# Downloads the ready-made build for your OBS version and Mac. If there is none,
# builds the plugin from source, which needs the Xcode Command Line Tools.
set -euo pipefail

PLUGIN="obs-image-reaction-ashmanix.plugin"
REPO="https://github.com/realworldbuilder/obs-image-reaction"
OBS_APP="${OBS_APP:-/Applications/OBS.app}"
PLUGINS_DIR="${HOME}/Library/Application Support/obs-studio/plugins"

if [[ "$(uname)" != "Darwin" ]]; then
  echo "This installer is for macOS only. See the README for other platforms." >&2
  exit 1
fi

if [[ ! -d "${OBS_APP}" ]]; then
  echo "OBS Studio was not found at ${OBS_APP}. Install it from https://obsproject.com first." >&2
  exit 1
fi

OBS_VERSION="$(defaults read "${OBS_APP}/Contents/Info.plist" CFBundleShortVersionString)"
# The plugin has to match the architecture of OBS, which can be the Intel
# version on an Apple Silicon Mac.
# Uses file, because lipo is only a stub without the Command Line Tools.
ARCH="$(uname -m)"
OBS_BINARY="$(file -b "${OBS_APP}/Contents/MacOS/OBS")"
if [[ "${OBS_BINARY}" != *"${ARCH}"* ]]; then
  case "${OBS_BINARY}" in
    *x86_64*) ARCH="x86_64" ;;
    *arm64*) ARCH="arm64" ;;
  esac
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "${WORK_DIR}"' EXIT

ZIP="obs-image-reaction-macos-obs${OBS_VERSION%%.*}-${ARCH}.zip"
echo "Found OBS ${OBS_VERSION} (${ARCH}). Downloading the plugin..."
if curl -fsSL -o "${WORK_DIR}/${ZIP}" "${REPO}/releases/latest/download/${ZIP}" 2>/dev/null; then
  ditto -x -k "${WORK_DIR}/${ZIP}" "${WORK_DIR}/plugin"
  codesign --verify "${WORK_DIR}/plugin/${PLUGIN}"
  mkdir -p "${PLUGINS_DIR}"
  rm -rf "${PLUGINS_DIR:?}/${PLUGIN}"
  cp -R "${WORK_DIR}/plugin/${PLUGIN}" "${PLUGINS_DIR}/"
  echo "Installed. Restart OBS, then add an Image Reaction source."
  exit 0
fi

echo "There is no ready-made build for OBS ${OBS_VERSION}, so it will be built on this Mac."
if ! xcode-select -p >/dev/null 2>&1; then
  echo "That needs the Xcode Command Line Tools. Install them with the command below, then run this again:" >&2
  echo "  xcode-select --install" >&2
  exit 1
fi

git clone --quiet --depth 1 "${REPO}.git" "${WORK_DIR}/obs-image-reaction"
OBS_APP="${OBS_APP}" ARCH="${ARCH}" "${WORK_DIR}/obs-image-reaction/build-macos-local.sh" --install
