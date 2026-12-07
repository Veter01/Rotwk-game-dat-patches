# ROTWK Ennorath Resource Distribution

The Players dialog includes a Distribution tab for transferring resources to active allies. It supports individual amounts, an equal split among selected allies, and a scrollable list. The `No_RMB` build removes right-click subtraction. Left-clicking `+100`, `+500`, or `+1000` adds that amount to the corresponding ally's draft.

## Install the test build

Extract `ROTWK_Ennorath_PlayerTribute_No_RMB.zip` and replace `game.dat` and `apt/playertribute.big` in the matching Ennorath build. Install both files from the same archive. If your language pack needs the new labels, merge the keys in the localization section into its existing string table.

## Remove right-click subtraction

The previous build intercepted right-button events in the native mouse dispatcher, looked up the preset under the cursor, and sent a `tr=b` command with the row and amount. The source rebuild removes that route in three places.

1. In `build_dat.py`, omit the patch at virtual address `0x005EDF3D`. The rebuilt file gets the original instruction, `mov eax, [esi+0x4F34]`, from the Ennorath base executable. In `tribute_hook.s`, remove `tribute_preset_hook` and its two branch targets from the linker arguments. The right button now follows the game's original event dispatch.
2. In `tribute.c`, remove `tribute_mouse_preset`, the preset hit test and right-button state, and the `b` operation in `tribute_command`. The down-arrow on an amount field still uses `tr=n<row>d` to subtract 100. The wheel handler still handles scrolling through its own hook at `0x0083EE14`.
3. In `build_apt.py`, remove `IsPresetPageActive` and the preset clip names used by the native right-click hit test. Each preset keeps its existing left-button release action, which sends `tr=a<row><amount>`.

The former `Mouse_Gray` build can also be updated at the binary level for testing. In that exact build, the six bytes at file offset `0x001EDF3D` are `E9 FF 4C C8 00 90`. Replacing them with `8B 86 34 4F 00 00` restores stock right-button dispatch. The example writes a separate test executable. The release was rebuilt from source to remove the obsolete code and APT callback as well.

```python
from hashlib import sha256
from pathlib import Path

source = Path("game.dat")  # Extracted from the Mouse_Gray archive
data = bytearray(source.read_bytes())
expected = "6acaf3b9e2d45eb2763e764eba0adc9130bcae2af79e24f0c8d35798a569ca61"
if sha256(data).hexdigest() != expected:
    raise SystemExit("This edit requires the exact Mouse_Gray game.dat.")

offset = 0x001EDF3D
patched = bytes.fromhex("E9 FF 4C C8 00 90")
stock = bytes.fromhex("8B 86 34 4F 00 00")
if data[offset:offset + len(patched)] != patched:
    raise SystemExit("Unexpected instructions at the mouse dispatcher.")

data[offset:offset + len(stock)] = stock
with Path("game.no-rmb.dat").open("xb") as output:
    output.write(data)
```

## Update the APT movie

Extract `PlayerTribute.apt`, `PlayerTribute.const`, and the geometry from `apt/playertribute.big`. Use `python -m sage_apt to-xml PlayerTribute.apt` to produce editable XML. After editing, use `python -m sage_apt to-apt PlayerTribute.xml` to regenerate the pair. The build script performs the same round trip through `sage_apt.aptfile` and repacks the BIG with the original archive paths. [pySAGE](https://github.com/ClementJ18/pySAGE)

If you start from the compiled release movie, the pinned pySAGE revision reports `unstable` on a plain round trip. Its disassembler emits these long integer pushes as generic `pushvalue` elements. Before recompiling that XML, change the listed tags to `pushlong` and retain their instruction anchors. Applying these three corrections to the decompiled release produces byte-identical `.apt` and `.const` files on an unedited round trip.

| APT function | Decompiled `val` | `pushlong` value |
| --- | --- | --- |
| `UpdateTributeRow` | `4294965496` | `-1800` |
| `WheelTribute` | `514` | `514` |
| `WheelTribute` | `151` | `151` |

1. Use the existing Players dialog as the host. Sprite `77` draws the Distribution tab strip, sprite `43` contains the enabled Distribution page, sprite `33` is the table, and frame 4 of sprite `32` defines a visible row. Sprite `17` displays the game's resource-transfer warning during the first five minutes.
2. Create two visible row slots with a 45-unit pitch. Each row has an ally checkbox, army and resource labels, a native amount field, steppers, and the three amount presets. Use the existing `GameWindowGadgets.TextEntry` import for the batch amount field, with `EnnorathTributeGroupInit` as its initializer and `EnnorathTributeGroupAmount` as its window ID.
3. Build the footer with editable batch amount, Split Evenly, Your Resources, To Send, Remaining, Reset, and Send. Draw the To Send and Remaining panels with the same neutral fill and outline as the normal Reset button. Use the normal button palette for all three Send states. The idle colors are `#3E4142` at the top, `#111314` at the bottom, and `#ABB2B4` on the outline. The two totals share one geometry asset.
4. Bind the row and footer controls to `TributeCommand` in the table. The table calls the existing `_OnRowShown` game-code handler through `GameCodeNoPrefix`. The native bridge intercepts its `tr=` payloads and forwards the original row messages to the handler already present in the base executable.

## Handle drafts and scrolling in the engine

| APT payload | Action |
| --- | --- |
| `tr=t2` | Toggle selection for native row 2. |
| `tr=a2500` | Add 500 to row 2, subject to the available balance, and select the ally. |
| `tr=n2u` or `tr=n2d` | Increase or decrease row 2 by 100. |
| `tr=gu` or `tr=gd` | Increase or decrease the batch amount by 100. |
| `tr=d` | Divide the batch amount among selected active allies. |
| `tr=v1` | Move the list to offset 1. The scroll arrows send `tr=vu` and `tr=vd`. |
| `tr=r` or `tr=s` | Reset the draft or send it through the game's existing transfer routine. |

The bridge reads the native amount fields, including the field that still has focus, and tracks drafts by native row index as allies scroll in and out of view. For an equal split, it reserves resources already assigned to other allies, divides the available batch amount, and gives any remainder one resource at a time to the first selected rows. A batch amount can also be sent directly when allies are selected and there are zero individual drafts. `UpdateTributeSummary` receives the balance, amount to send, amount remaining, scroll offset, and maximum scroll offset.

The wheel translator reads the signed detent count and checks that the pointer is over the Distribution table. Positive detents scroll toward the top and negative detents scroll toward the bottom. The wheel changes the list position. The amount fields use typed digits and their own steppers.

## Localization

The built-in labels for the tab strip, army and resource headers, Reset, Send, Cancel, and the five-minute warning use the game's existing language keys. For the new labels, the native bridge looks up each `APT:EnnorathTribute...` key through `TheGameText` and registers the result with APT. The new fields bind to those values through `BindTributeCaptions`. A missing custom key displays `MISSING`.

Merge the following entries into the active `lotr.str` or import the key/value pairs into the active `lotr.csf`. The values below are an English example. The Russian fragment was provided as `localization/PlayerTribute_RU.str` in the localization build.

```text
APT:EnnorathTributeAlly
"Ally"
END

APT:EnnorathTributeTransfer
"Transfer"
END

APT:EnnorathTributeOwn
"Your Resources"
END

APT:EnnorathTributeSelected
"Selected Total"
END

APT:EnnorathTributeDivide
"Split Evenly"
END

APT:EnnorathTributePending
"To Send"
END

APT:EnnorathTributeRemaining
"Remaining"
END

APT:EnnorathTributePreset100
"+100"
END

APT:EnnorathTributePreset500
"+500"
END

APT:EnnorathTributePreset1000
"+1000"
END

APT:EnnorathTributeUnavailable
"Unavailable"
END
```

## Build and verify

The source build uses Python 3.12, pySAGE, and an x86 toolchain with GCC and GNU binutils. The test scripts use Unicorn. The source inputs are the Ennorath `game.dat` from before the Distribution patch and the original `playertribute.big`. The following paths refer to the source build workspace. The test ZIP contains the two runtime files.

| Workspace input | Used for |
| --- | --- |
| `work/reference/game.dat` | Base for the native patch. SHA-256 `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9`. |
| `upload/playertribute(2).big` | Source archive. Unpack its APT pair into `work/tribute/` and decompile it to `work/tribute/PlayerTribute.xml`. |
| `work/tribute_no_rmb/` | Contains `build_apt.py`, `build_dat.py`, `tribute.c`, `tribute_hook.s`, `tribute.ld`, `test_native.py`, and `verify_apt.py`. |
| `work/pySAGE/` | pySAGE source checkout at commit `1e537551530d595bbd2163c544f6f34b5506d1c5`. |

```bash
PYTHONPATH=work/pySAGE python -m sage_apt to-xml work/tribute/PlayerTribute.apt
PYTHONPATH=work/pySAGE python work/tribute_no_rmb/build_apt.py
PYTHONPATH=work/pySAGE python work/tribute_no_rmb/build_dat.py
```

The executable builder checks the original instruction bytes before patching. It compiles the freestanding 32-bit C payload and its assembly entry points, appends the payload to the base build's `.wikisor` section, and updates the PE section and image sizes. The three installed entry points are the tribute row callback at `0x009162F5`, the widget initializer lookup at `0x00814CEE`, and the wheel translator at `0x0083EE14`. These virtual addresses are specific to the documented executable build. Package the generated `game.dat` at the ZIP root and place the generated `playertribute.big` under `apt/`.

With Unicorn installed and the comparison APT pairs from the Controls and Preset Fix builds in `work/tribute_controls/` and `work/tribute_align/`, run the verification script.

```bash
PYTHONPATH=work/pySAGE python work/tribute_no_rmb/verify_apt.py
```

The APT action tests and x86 emulation covered all three left-click presets, stock right-button dispatch, the amount steppers, both directions of wheel scrolling, the gray footer palette, and language lookups with complete and partial translations. For an in-game check, open Distribution with at least three eligible allies. Confirm that left-click adds, right-click leaves the draft unchanged, the wheel reaches the lower rows, the typed batch amount splits correctly, and Send transfers the displayed total.
