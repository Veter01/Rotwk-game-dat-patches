# Add GIF and MP4 menu backdrops

The main menu and the startup title screen can each play a looping, silent backdrop using their existing image layers. The startup title here is the full-screen image shown while the game starts.

| Screen | Native mapped image | GIF path | MP4 path |
| --- | --- | --- | --- |
| Main menu, including transitions | `ShellMapLowLOD` | `media/main-menu.gif` | `media/main-menu.mp4` |
| Startup title | `TitleScreenLogo` | `media/loading-screen.gif` | `media/loading-screen.mp4` |

Use these exact names under `media/`. The executable directory is searched first and the working directory second. Each directory is checked for GIF before MP4. Use one file per screen to select the format explicitly. Both dimensions must be at most 4096 pixels. H.264 in an MP4 container with `yuv420p` is a suitable video format if the Windows Media Foundation components are available.

## Build and install

Follow the [tools and baseline steps](interface-colors-and-animation.md#reproduce-the-reference-build) to build `build/themed.zip`. Then run the animation builder from `source/`. Omit either media argument if you want to supply that file later.

```sh
python -m patches.animation.build build/themed.zip build/animated.zip \
    --main-menu /path/to/main-menu.gif --loading-screen /path/to/loading-screen.mp4
```

Extract the archive into a test installation. Place your media beside the executable under `media/` and restart the game. The companion files archive includes two test GIFs and a main-menu MP4 under `examples/media/`. Copy the example you want to test into `media/`. To try the MP4, move any existing `media/main-menu.gif` out of that directory first. If neither format produces a frame, the draw uses the native backdrop.

For a custom still image, convert it to a one-frame GIF and give it the same filename the animation would use. Run the following command from the game directory with an existing `media/` folder.

```sh
ffmpeg -i my-background.jpg -frames:v 1 media/main-menu.gif
```

The supported file extensions are `.gif` and `.mp4`. Remove both files for the relevant screen to restore its original backdrop.

## Use the native background draw

Link the backdrop code and x86 wrappers into the `.menuav` section. Use the setters to associate each native mapped-image pointer with its playback state. At draw time, check both the pointer and the render pass. This slots the video into the native background layer behind the buttons and preserves the fade during transitions.

| Hook VA | Original bytes | Purpose |
| --- | --- | --- |
| `0x402CB9` | `E8 F2 16 24 00` | Start the decoder workers before the stock game main routine. |
| `0x75E2C3` | `E8 64 E1 EF FF` | Capture `ShellMapLowLOD` and forward to the stock image setter for slot 0. |
| `0x645C7D` | `E8 AA 67 01 00` | Capture `TitleScreenLogo` and forward to the same setter for slot 2. |
| `0x65D050` | `E8 D4 F4 FF FF` | Draw the matching backdrop in the native image pass. |
| `0x65CFF0` | `E8 DE F5 FF FF` | Draw the matching backdrop with the transition's supplied opacity. |
| `0x645CDC` | `FF 15 B4 03 BD 00` | Cap the startup loop's sleep at 33 ms after a frame is available. The game's deadline still controls how long it stays open. |
| `0xF4CFD0` | `E8 7B E2 00 00` | Call the existing display tick, then release idle or obsolete textures. |

The setter and render wrappers match the original x86 `thiscall` convention. The startup sleep wrapper uses `stdcall`. The builder verifies the original bytes at every hook before patching and copies the themed APT assets into the output. Builder (`source/patches/animation/build.py`) · x86 wrappers (`source/patches/animation/hooks.s`)

## Decode and display frames

1. Create a separate decoder state, CPU frame buffer and Direct3D texture for each screen. The worker publishes top-down BGRA with a monotonically increasing revision. Pace frames using the monotonic tick count and keep the lock short.
2. Use Windows GDI+ for GIF. Compose each frame in BGRA and honor the frame delay property. A one-frame GIF draws the same still on each update without selecting an animation frame.
3. Use a Windows Media Foundation Source Reader for MP4. Select the video stream, request RGB32 and normalize pitched or bottom-up buffers into the same BGRA format. Pace frames by their timestamps and seek to zero for looping.
4. On the render thread, upload new frames to a managed Direct3D 9 texture. Draw a screen-aligned quad, center-crop to the viewport aspect ratio and multiply by the native transition alpha. Restore the captured render state afterward.
5. Keep the last main-menu texture through transitions. Recreate it when the Direct3D device changes. If a matching texture is unavailable, pass the draw to the original image renderer.

Decoder (`source/patches/animation/decode.c`) · Media lookup and renderer (`source/patches/animation/menu.c`)

## Keep padding out of the picture

A 1920 × 1080 H.264 video can decode to a surface with 1088 rows. Use the visible region reported by Media Foundation before handing the frame to the renderer. The patch looks for the minimum display aperture, then the geometric aperture. When the output type lacks a useful rectangle, it checks the native stream's size and aperture for a small padding difference. It rereads this layout when the reader signals a type change. [Media Foundation display aperture](https://learn.microsoft.com/en-us/windows/win32/medfound/mf-mt-minimum-display-aperture-attribute)

Keep the decoded dimensions and signed row pitch when locating the first pixel. Copy only the display rectangle to the frame buffer and use its dimensions for aspect-ratio calculation. Handle both a pitched `IMF2DBuffer` and the contiguous buffer used by bottom-up RGB frames. When the Direct3D texture has padding on the right or bottom, copy the edge pixels into the adjacent texels so bilinear filtering samples valid colors. Decoder (`source/patches/animation/decode.c`) · Texture upload (`source/patches/animation/menu.c`)

For a compatibility copy of a 1920 × 1080 source, you can fill four extra rows at each edge. At a 1920 × 1080 viewport the game's center crop trims those rows.

```sh
ffmpeg -i original.mp4 -an \
    -vf "pad=1920:1088:0:4,fillborders=top=4:bottom=4:mode=smear,setsar=1" \
    -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart media/main-menu.mp4
```

## Language packs

The backdrop loader uses the same filenames for every language. The existing APT movies draw the localized buttons and captions over the media. Set menu labels and the Help link through the [Help language keys](options-help.md#translate-help-and-set-the-link) and [Interface language keys](interface-colors.md#translate-the-interface-and-palette). Keep translated wording in those UI strings when you want to reuse one backdrop across languages.

## Verify on Windows

- Test each format on both screens. Check looping, crop, opacity and playback after switching display modes.
- Play a 1920 × 1080 H.264 clip with a padded coded height. Check the bottom edge in windowed and fullscreen modes.
- Check that Exit has its frame and stays clickable. Open Options, Skirmish and Network, then return to the main menu. Watch for flashes of the old backdrop during transitions.
- Repeat with a one-frame GIF, a missing file and an unreadable media file. Check the original backdrop fallback and review `menu-video.log` beside the executable or in `%TEMP%`. Entries identify the screen as `main-menu` or `loading-screen`.
