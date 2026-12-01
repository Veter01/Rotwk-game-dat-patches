# Add GIF and MP4 backdrops to the menus

For the input archives and build commands, see the [build guide](interface-colors-and-animation.md#reproduce-the-reference-build).

This patch replaces two static images at their native draw calls. Each screen has its own decoder and media file. Playback loops and is silent.

| Screen | Native mapped image | GIF | MP4 |
| --- | --- | --- | --- |
| Main menu and its background during transitions | `ShellMapLowLOD` | `media/main-menu.gif` | `media/main-menu.mp4` |
| Startup title screen | `TitleScreenLogo` | `media/loading-screen.gif` | `media/loading-screen.mp4` |

Keep the files beside the engine under `media/`. The patch checks the executable directory first and the working directory second. It tries GIF before MP4 in each directory. Use one file per screen to select the format explicitly. H.264 in an MP4 container is the recommended video input. Both formats are limited to 4096 pixels per side by this implementation. If no file yields a frame, the static image is used. The startup title screen in this guide is the full-screen image shown while starting the game.

## Replace the native background draw

The initial implementation drew a full-screen quad from a named APT clip. That draw could cover button art that had already been submitted, which left the Exit caption visible without its frame. During transitions, the clip could disappear while the static background was still visible. The current patch uses the stock image layer and lets the game handle the order of buttons, captions, and other UI.

| Reference hook VA | Expected bytes | Purpose |
| --- | --- | --- |
| `0x402CB9` | `E8 F2 16 24 00` | Start both decoder workers just before the stock game main routine. |
| `0x75E2C3` | `E8 64 E1 EF FF` | Capture the `ShellMapLowLOD` image and call the stock static-image setter for slot 0. |
| `0x645C7D` | `E8 AA 67 01 00` | Capture the `TitleScreenLogo` image and call the same setter for slot 2. |
| `0x65D050` | `E8 D4 F4 FF FF` | Draw the matching animation in the static-image pass. Forward ordinary entries to the stock draw. |
| `0x65CFF0` | `E8 DE F5 FF FF` | Draw the matching animation with the transition's supplied opacity. |
| `0x645CDC` | `FF 15 B4 03 BD 00` | Reduce the title loop's sleep to at most 33 ms after a frame is available. The game's wall-clock deadline still controls how long the title screen stays open. |
| `0xF4CFD0` | `E8 7B E2 00 00` | Run the existing display tick, then release idle or obsolete textures. |

Port the setters and both draw hooks together. Store the mapped image pointer from the setter, then compare that pointer and the render pass in the draw hook. Checking the slot number alone would also match other screens that reuse it. Use the same calling conventions as the original routines. The two setter wrappers and the draw wrappers use x86 `thiscall`. The title delay wrapper uses `stdcall`.

The animation builder starts from the themed engine, adds `.menuav`, checks every hook signature, and retains the themed APT assets byte for byte. See the [build script](patches/animation/build.py) and [assembly entry points](patches/animation/hooks.s).

## Decode and render the frames

1. Give each screen its own playback state, CPU frame buffer, and render texture. The decoder worker finds a file and publishes a top-down BGRA frame under a short lock. Timing uses a monotonic tick count. The renderer uses the last uploaded texture if the lock is held.
2. For GIF, load Windows GDI+, select frames in the time dimension, and use the per-frame delay property when present. Draw each frame into a BGRA bitmap. For MP4, use the Windows Media Foundation Source Reader, select the video stream, and request RGB32. Convert applicable bottom-up or pitched buffers to the same BGRA layout. Pace frames by their timestamps and seek to zero at the end.
3. Keep Direct3D calls on the game render thread. Upload a new revision to a managed Direct3D 9 texture, draw a screen-aligned quad, and restore the captured render state. Crop the texture coordinates around the center to fill the viewport with the original aspect ratio. Use the transition opacity as the vertex alpha so it multiplies the texture's alpha.
4. Retain the latest main-menu texture across transitions. This lets the backdrop render while no fresh frame is available, even if the decoder has paused. Recreate the texture when the Direct3D device changes. If a frame cannot be drawn, call the original renderer.

The [decoder](patches/animation/decode.c) handles both formats and the [backdrop implementation](patches/animation/menu.c) owns the file lookup, frame buffers, and native draw hooks. The startup title uses its own media file. The Win32 splash bitmap displayed before the renderer initializes and the match-loading interface use their existing paths.

## Windows checks

- Test each GIF and MP4 separately. Verify that frames advance and loop and that startup and main-menu files are routed to their respective screens.
- Compare the Exit frame with the other buttons. Enter Options, Skirmish, and Network, then return to the main menu. Watch for a flash of the old backdrop and check that all controls remain clickable.
- Test with the files absent and with an unreadable media file. Check the original static fallback and examine `menu-video.log` in the game directory or `%TEMP%`. The log prefixes each decoder and draw message with its screen name.
- Switch between the supported display modes and return to the menu. Check the viewport crop and the native fade on startup.
