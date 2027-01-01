# OBS Image Reaction Plugin
An OBS image source that reacts to sound: it shows one image while you are silent and another while you are speaking. This fork adds optional movement effects and blinking.

| Silent | Speaking |
| :---: | :---: |
| <img src="docs/silent.webp" width="360" alt="Avatar with mouth closed"> | <img src="docs/speaking.webp" width="360" alt="Avatar with mouth open"> |

## Quick Start (macOS)
With [OBS Studio](https://obsproject.com) installed in `/Applications`, run:
```shell
curl -fsSL https://raw.githubusercontent.com/realworldbuilder/obs-image-reaction/main/install.sh | bash
```
This downloads the build that matches your OBS version and installs it for the current user. Ready-made builds cover OBS 32 and 33 on Apple Silicon and Intel. For other versions the plugin is built on your Mac, which needs the Xcode Command Line Tools (`xcode-select --install`).

Then [add it in OBS](#add-it-in-obs).

## Quick Start (Windows)
With [OBS Studio](https://obsproject.com) 32 or 33 installed, close OBS, open **PowerShell** from the Start menu and run:
```powershell
irm https://raw.githubusercontent.com/realworldbuilder/obs-image-reaction/main/install.ps1 | iex
```
This downloads the build that matches your OBS version. It does not need administrator rights. OBS for ARM PCs is not supported.

To install by hand instead, download the Windows zip for your OBS version from the [releases page](https://github.com/realworldbuilder/obs-image-reaction/releases/latest) and extract it into `C:\ProgramData\obs-studio\plugins`. To uninstall, delete the `obs-image-reaction-ashmanix` folder there.

## Add It in OBS
1. Start OBS, or restart it if it was open.
2. In **Sources**, click **+** and add **Image Reaction**.
3. Set **Image when silence** and **Image when sound**.
4. Pick your microphone under **Audio source**.
5. Adjust **Reaction threshold** until the image only changes when you talk. **Smoothness** reduces flicker.

Run the install command again after updating to a new major version of OBS.

**Making your own character?** The [character guide](docs/character-guide.md) covers how to make matching silent, speaking and blinking images and how to set them up.

## State Effects
Each state (silence / sound) can have an optional movement effect, similar to the state effects in veadotube:
- **Vibe** - rhythmic bob with a slight sway
- **Drift** - slow wandering
- **Shake** - fast random jitter

Each effect has an intensity (in pixels) and a speed. When an effect is enabled the source is padded by the largest intensity so that the image is not clipped while it moves.

## Blinking
Each state can also have an optional blink image (**Blink image when silence** / **Blink image when sound**). The blink image is shown for a short time at random intervals; the interval range and the blink duration are adjustable. A state without a blink image does not blink.

Blink images should be the same size as the normal images.

## Build Locally (macOS)
```shell
git clone https://github.com/realworldbuilder/obs-image-reaction.git
cd obs-image-reaction
./build-macos-local.sh --install
```
Only the libobs and SIMDe headers are downloaded; OBS itself is not built.

## Build Locally (Windows)
With Git and Visual Studio 2022 (or its Build Tools) with the C++ workload:
```powershell
git clone https://github.com/realworldbuilder/obs-image-reaction.git
cd obs-image-reaction
powershell -ExecutionPolicy Bypass -File build-windows-local.ps1
```

## Linux
There is no Linux build of this fork. The build scripts in `.github/scripts` from the OBS plugin template are still in the repo, but they have not been updated or tested here. The original plugin (without effects or blinking) has installers on the [upstream releases page](https://github.com/ashmanix/obs-image-reaction/releases).

## Credits
Forked from [ashmanix/obs-image-reaction](https://github.com/ashmanix/obs-image-reaction), which is based on [scaledteam/obs-image-reaction](https://github.com/scaledteam/obs-image-reaction). Licensed under GPL-2.0.
