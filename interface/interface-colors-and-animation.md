# ROTWK interface colors and animated backdrops

These guides document a modded 32-bit Rise of the Witch-king 2.01.2614.37001 build. They cover the in-game color dropdown, the animated main-menu background, and the animated startup title screen.

| Guide | What it covers |
| --- | --- |
| [Interface colors](interface-colors.md) | Add the Interface page, populate and save the native dropdown, and tint selected controls. |
| [Animated backdrops](animated-backdrops.md) | Play GIFs and MP4s on the native main-menu and startup backdrop layers. |

The `patches/` directory contains the Python build scripts and the C and x86 assembly they compile. Supply the executable and APT archives from your own mod build.

## Reproduce the reference build

Use Linux or WSL with Git, Python 3.12 or later, GCC with 32-bit code generation, and GNU binutils. The reference build used Python 3.12.14, GCC 14.2.0, and GNU binutils 2.44. The compiler version can affect the executable fingerprint.

Work from the `interface/` directory. Install the pinned pySAGE dependency and then run the builders.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
git clone https://github.com/ClementJ18/pySAGE.git .deps/pySAGE
git -C .deps/pySAGE checkout --detach 10e069500929452ad96c3896bc04eb71e025dfb8
python -m pip install -e './.deps/pySAGE[patch]'

python -m patches.interface.build /path/to/baseline.zip /path/to/apt-assets.zip build/themed.zip
python -m patches.animation.build build/themed.zip build/animated.zip
```

The animation command can also take two optional arguments. Each accepts a GIF or an MP4. Supplying them adds the files to the output archive under the correct names.

```sh
python -m patches.animation.build build/themed.zip build/animated.zip \
    --main-menu /path/to/menu.gif --loading-screen /path/to/startup.mp4
```

### Input archives

Keep filenames inside each ZIP exactly as shown. The baseline already has the modded display and Options hooks that the color patch extends. The game version is shared by other builds, so compare the SHA-256 of each extracted member before using these scripts. The APT character IDs and PE hook addresses below apply to these inputs.

| ZIP | Member | Reference SHA-256 |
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

### Output

| Archive | Reference `game.dat` SHA-256 |
| --- | --- |
| `themed.zip` | `ed060fbfb89a22eb9ccf9eb28069c94e1cbf144677b4f5d19d68c46c1e751ad2` |
| `animated.zip` | `ba2eecd6c294dfa66fa72554e9b3ee3ad1291d914fe59ed8f37431b68dfdeed1` |

Extract the result into a test installation. If your shortcut directly starts a separate `game.exe` made from `game.dat`, update that copy as well. If you did not package media, copy your own files into `media/` using the names in the animation guide.

## Port to another build

The builders link freestanding x86 code into added PE sections and verify the original bytes at each patch site before writing a branch. Addresses in the guides are virtual addresses for a PE image with base `0x400000`. Use `sage_patch.utils.file_offset` to translate them to file offsets. Locate the corresponding native functions, registers, stack cleanup, configuration hooks, and APT placements for a new build before changing the addresses or the fingerprint.

The published builders were checked against the executable and APT members of the reference archives. Windows integration checks are listed in each guide.

[pySAGE](https://github.com/ClementJ18/pySAGE/tree/10e069500929452ad96c3896bc04eb71e025dfb8) · [Open-BFME-2](https://github.com/Open-BFME/Open-BFME-2)
