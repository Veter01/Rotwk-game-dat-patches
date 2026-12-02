# ROTWK Ennorath menu modifications

These guides cover the Help tab with a Discord button, the Interface color picker, and GIF/MP4 backdrops for the main menu and startup title. They target a specific Ennorath PE32 build of Rise of the Witch-king 2.01.2614.37001.

| Guide | What it covers |
| --- | --- |
| [Help tab](options-help.md) | Build the Options page and link button, arrange the tabs, and translate Help. |
| [Interface colors](interface-colors.md) | Build the theme picker, tint menu artwork, preserve text colors, and translate the palette. |
| [Animated backdrops](animated-backdrops.md) | Connect the main menu and startup title to GIF/MP4 playback and configure media files. |

To reproduce the output checksums below, use the `source/` directory from the companion files archive and supply your own matching baseline game and APT resources. The companion archive also provides the ready-to-install output, sample media, and English and Russian language files. The [earlier interface and backdrop build guide](https://github.com/Veter01/Rotwk-game-dat-patches/blob/4049981e1803cf8867a7ae16e9d8bdee76f4e504/interface/interface-colors-and-animation.md) documents the source version under `interface/patches/`.

## Build tools

Use Linux or WSL with Git, Python 3.12 or later, GCC with `-m32` support, and GNU binutils for i386. The reference executable was built with GCC 14.2.0 and GNU binutils 2.44. The standalone Help icon build also uses the Inkscape CLI and Pillow 13.0.0.

Extract the companion files archive and run these setup commands from the directory that contains `source/`.

```sh
python3 -m venv .venv
. .venv/bin/activate
git clone https://github.com/ClementJ18/pySAGE.git .deps/pySAGE
git -C .deps/pySAGE checkout --detach 10e069500929452ad96c3896bc04eb71e025dfb8
python -m pip install -e './.deps/pySAGE[patch]' 'Pillow==13.0.0'
```

## Reproduce the reference build

The combined baseline already contains the Help page and Discord button, with Other above Help. If your starting point predates Help, see the [standalone Help build](options-help.md#build-help-on-the-earlier-reference-inputs) and the [porting notes](#port-to-another-build).

Prepare two ZIPs with the members in the table. Use absolute ZIP paths in these commands.

```sh
cd source
python -m patches.interface.build /path/to/baseline.zip /path/to/apt-assets.zip build/themed.zip
python -m patches.animation.build build/themed.zip build/animated.zip
```

The optional media flags and sample paths are in the [backdrops guide](animated-backdrops.md#build-and-install). The themed and animated outputs both contain the APT files. Extract `build/animated.zip` into a test installation.

### Reference inputs

| ZIP | Member | SHA-256 |
| --- | --- | --- |
| Baseline | `game.dat` | `9562f81e6e71de72cb78e01501aba1dcf4d58db9bf2e33091e320dae624433e9` |
| Baseline | `apt/options.big` | `1cc858807146deb77ab0097846719c81fd8f34d656d7559c19687685352d8265` |
| Baseline | `apt/mpgamesetup.big` | `e36116574a69cdd73738370d5b01ef55693b212772bee4af0377e4966b8886e4` |
| Baseline | `apt/playertribute.big` | `4742efd86c622028b0a600bb8cc5650cd1b6be0634a9875b7991a1e1076b3148` |
| APT assets | `apt/lanopenplay.big` | `627c5169b7bb3f34455ece5f2ed44f36644693ccdb799af4b189f19c558ed5ea` |
| APT assets | `apt/onlineopenplay.big` | `ca9684de016f1788e74bff5a2af026397e8f076a2522ab45dc9803ccdb0bbd4f` |
| APT assets | `apt/menuexport.big` | `ed2fc9ea8847e3d92189ae62b15fc6761ac032504ce3d52066d72d332c35751f` |
| APT assets | `apt/saveload.big` | `8c04708ca24f4c11c9cca660fcf244bd1bfb721fefd505a88bb0b6346f6e5bc5` |
| APT assets | `apt/menuframeandbg.big` | `159bab69676a3d02532e2a87322959eba3790ee23c05b93211cd81aa54b8109e` |
| APT assets | `apt/quitmenu.big` | `d3c788569c43d43878077ae91f6b5872c4b814292e6f904b5ea307b9d04f6f17` |
| APT assets | `apt/timeline.big` | `b335ee998ca68ed8ca31e45b25952f1046946dd8d87edcd07c39d9dfe214c3eb` |

### Match the companion executable

The companion executable includes the previously shipped Skirmish Tactics patch. To reproduce that engine exactly, run this extra build from `source/`, then use its `game.dat` with the APT and media from `build/animated.zip`.

```sh
python -m patches.tactics.build build/animated.zip build/full-engine.zip
unzip -p build/full-engine.zip game.dat > build/game.dat
cp build/game.dat build/game.exe
cmp build/game.dat build/game.exe
```

| Archive | SHA-256 of `game.dat` |
| --- | --- |
| `build/themed.zip` | `7b191abd60b835092519127856af58533bda8eb503c00da6d1111e0cfdf48d6d` |
| `build/animated.zip` | `94b3886c5addc868472360b13b3e478858d1469110f16c197b0bfdb4277effc2` |
| `build/full-engine.zip` and the companion files archive | `c258b5731e56f20c24893238c5bf8d2bcdbf1d196123bea93c473888de8891b0` |

This build's `game.dat` already contains a Windows PE32 executable. `game.exe` is a byte-for-byte copy for launchers that use that filename. If your installation uses both names, install both copies from the same build.

## Install the language files

Merge the records for your language into the existing `lotr.str`. Use the examples linked below or the matching `lotr.str.fragment.txt` from the companion archive. Keep the existing file encoding and one record per key. Set `APT:ETHelpURL` to your own destination. The optional `InterfaceColors.big` goes beside the executable and supplies palette labels and the Help title as a fallback. Install one such BIG at a time. See the [Help records](options-help.md#translate-help-and-set-the-link) and [palette records](interface-colors.md#translate-the-interface-and-palette).

## Port to another build

Compare the input hashes before applying the reference builders. On a different Ennorath build, map the native functions, command table, vtables and APT character placements again. Check calling conventions, overwritten bytes and stack cleanup before linking a patch into the PE. Reference addresses use image base `0x400000`. The builders use pySAGE's `file_offset` to translate virtual addresses to file positions. [pySAGE source](https://github.com/ClementJ18/pySAGE/tree/10e069500929452ad96c3896bc04eb71e025dfb8)

The build checks and x86 emulation cover the native hooks and packaged assets. Each guide lists the checks to run in the game on Windows.
