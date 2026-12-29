# ROTWK WorldBuilder • Unit search in the object panel

**Ennorath · 18 December 2026 test build**

The search box sits above the existing object tree. It searches units, hordes, heroes, buildings and other objects available for placement. The result list uses the same objects as the tree, so clicking a result updates WorldBuilder's normal preview and placement tool.

The implementation uses `Patch.search` in `src/build.py` and the search routines in `src/find.c`. The addresses below are virtual addresses for the [specified Ennorath editor](#identify-the-inputs) at image base `0x00400000`. See [Build and install](#build-and-install) for the combined patch.

## Using the search box

Open the object placement tool and click the field beside **Search**. Try `GondorArcher`, part of an internal ID, or two words such as `archer horde`. All words must occur. The order can change the ranking, and capitalization is ignored.

| Action | Result |
| --- | --- |
| **Ctrl+F** in the tree, list or search field | Focus the search box and select its contents |
| **Ctrl+A** in the search field | Select the query |
| **↑** or **↓** in the search field | Preview the previous or next result, wrapping at either end |
| Click a result | Select the corresponding object for preview and placement |
| **Enter** | Return to the selected object in the tree, using the first result if none is highlighted |
| Double-click a result | Return to that object in the tree |
| **Esc** in the field or list | Clear the query and focus the tree. The last previewed object stays selected. |
| **×** | Clear the query and keep focus in the search box |

## 1. Attach after the tree is ready

The object panel is dialog 145. Control 1033 is a placeholder for the tree that WorldBuilder creates during initialization. The patch waits until the end of `ObjectOptions::OnInitDialog`, which starts at `0x0057FB60`. At that point the real tree handle is available.

1. In `Patch.search`, verify the five bytes at `0x005805C2`. The original instruction `B8 01 00 00 00` returns `TRUE`. Replace it with `E8 39 AE FB 01`, a relative call to `0x0253B400` in this build.
2. The adapter pushes the dialog pointer from `[ebp - 0x1B8]`, calls `initSearch` at `0x0253AADB`, removes the argument and restores `EAX = 1`. Execution returns to `0x005805C7`, preserving the original function cleanup.
3. Read the host window handle at `dialog + 0x20` and the tree handle at `dialog + 0xA8`. Verify their parent-child relationship before creating any controls.

## 2. Create the controls at runtime

`initAPI` resolves the required functions from `user32.dll` and `comctl32.dll`. `src/wb.ld` binds the existing editor import slots. `initSearch` converts the tree rectangle to client coordinates and reserves one row at the top. It leaves the original tree untouched if the rectangle is smaller than 155 × 110 pixels.

| Control ID | Window class | Purpose |
| --- | --- | --- |
| `0x7351` | `STATIC` | Caption |
| `0x7352` | `EDIT` | Query, limited to 128 UTF-16 code units |
| `0x7353` | `STATIC` | Match count |
| `0x7354` | `BUTTON` | Clear the query |
| `0x7355` | `LISTBOX` | Search results in the same space as the resized tree |

The controls inherit the tree or dialog font. The language flag at `0x02539844` selects **Поиск** for 4, **Suche** for 8 and **Search** otherwise. The implementation uses Unicode controls and needs no new strings in the language archive.

## 3. Index the objects already in the tree

`reindex` runs on the first nonempty query. It reads `TVM_GETCOUNT`, then traverses root, child, next sibling and parent handles with `TVM_GETNEXTITEM`. This visits collapsed branches without expanding them on screen.

1. Skip folders. Request each leaf's label and item data through `TVM_GETITEMA` with `TVIF_TEXT | TVIF_PARAM`. Skip empty labels and missing object pointers.
2. Deduplicate entries by the `MapObject*` in the item data, using 8,192 buckets. Two different objects with the same display text remain separate.
3. Read the template pointer at `object + 0x18` and the string reference at `template + 0x64`. Its text begins 12 bytes into the referenced string. When the internal name differs from the label, display it in brackets.
4. Convert the editor text through the active Windows ANSI code page to UTF-16. Keep the display label and a lowercase copy for comparison. Store the original tree handle and object pointer alongside them.

The index is rebuilt when the tree item count changes. Reopen the panel after a rename or replacement that leaves the count unchanged. Hidden templates absent from the tree and separate translations in `lotr.str` are outside the index. Text already misdecoded by the Windows code page may also be difficult to find.

## 4. Filter without changing the original tree

The host receives `EN_CHANGE` from the edit control. `filter` lowercases the query, splits it at spaces or tabs and runs `match` over the cached labels. A row is excluded if any term is missing. The first term determines the rank using its first occurrence.

1. A complete label or bracketed internal ID comes first.
2. A prefix of the label or internal ID comes next.
3. A substring elsewhere comes last.

Each pass preserves tree order within its rank. The list stores the original row index with `LB_SETITEMDATA`. Redrawing is suspended while rows are added. An empty query restores the tree and scrolls the current selection into view. A query with no matches shows a count of zero.

## 5. Reuse native selection and clean up

On a click or arrow-key change, `selectRow` reads the stored index, requests the tree item's current data again and checks that the object pointer still matches. It sends `TVM_SELECTITEM` with `TVGN_CARET` and then `TVM_ENSUREVISIBLE`. WorldBuilder handles the resulting selection notification and updates its own preview. The search code never places a second copy of the object.

The dialog, tree, edit box and list use `SetWindowSubclass`. The message procedure handles local keyboard shortcuts, forwards other messages through `DefSubclassProc` and removes the subclasses at `WM_NCDESTROY`. The host frees the cached rows and search state. If initialization fails, the code removes partially created controls and leaves the original tree available.

## Test in WorldBuilder

1. Collapse the tree, search for a known object by its internal ID, and compare the preview with manual selection of the same object.
2. Try `archer horde` and `HORDE ARCHER` on a mod that contains matching objects. The match set should be the same even if the order changes.
3. Search for a localized label actually present in the tree. Check it with mixed case. Try a deliberately missing string and press **Enter**. No object should be selected from the empty list.
4. Use the arrows, press **Esc**, then **Ctrl+F**. Check the preserved selection and the focus. Test the **×** button and double-click separately.
5. Close and reopen the placement panel. Find a unit, place it on a copy of the map, save under a new name and reopen the map in a fresh session. Verify the unit type and location.

## Build and install

The companion archive `ROTWK_WorldBuilder_GitHub_Guides.zip` includes a reproducible builder under `WorldBuilder-INI-and-Search/src/`. It applies the INI changes and unit search together. Its output matched the 18 December 2026 reference executable byte for byte. It reads both input binaries as data and leaves them unchanged.

### Identify the inputs

Use the editor **before** the unit search and INI patch. A stock editor, a different mod revision or a previously patched copy will fail the input check. Identify files by SHA-256, even if their names match.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Input `worldbuilder.exe` | 34,451,456 | `25a8a27f2f12e6575f19a7a49c2dbed5b5392e57eeac0334c9d5c0501f2a376d` |
| Input `game.dat` | 29,184,000 | `b9a948436ef1b88c36cfab19f7c52369165511d9c1c79d89671eb21a1027be33` |
| Output `worldbuilder.exe` | 34,476,032 | `f84ce5a70ec6f6c4804c9fb25365bcb4ad86c49183403cba6be4aa8520ce3401` |

### Rebuild the editor

Use the directory containing `src/` as the working directory. The verified build used x86-64 Debian 13, Python 3.12.16, GCC 14.2.0 (Debian 14.2.0-19) with `-m32` support and GNU ld 2.44 with `elf_i386` support. Copy the two matching input files into `input/` and use an unused output path.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r src/requirements.txt
mkdir -p out
sha256sum input/worldbuilder.exe input/game.dat
python src/build.py input/worldbuilder.exe input/game.dat out/worldbuilder.exe
sha256sum out/worldbuilder.exe
```

The builder verifies the input hashes and original edit sites. It compiles `src/find.c`, links the helper with `src/wb.ld` and writes the generated code and tables to `.wbfind` at `0x0253A000`. The zero-filled `.wbcache` section starts at `0x02546000`. The builder updates PE relocations, sizes and checksum, then verifies the output digest before writing the file. If the digest differs, check the compiler, linker and source versions.

### Install and roll back

1. Close WorldBuilder. Back up the current `worldbuilder.exe` outside the game directory.
2. Copy the verified output into the ROTWK directory under the original filename. Keep the installed `game.dat`, BIG archives, language files and mod launch arguments unchanged.
3. Launch WorldBuilder with the mod enabled. Open a copy of a map. Find a unit, select it, place it and use **Save As** with a new filename.
4. Exit WorldBuilder, reopen the saved copy in a fresh session and check the object type and position. Start the map in the game to test any gameplay effects.
5. To roll back, close the editor and restore the backed-up executable. If loading fails, keep the exact INI path, line number, error text and any crash dump together with the two input hashes.

### Verification status

The original development checks exercised INI parsing, command slots, upgrade flags and simulated UI messages in an x86 emulator. The complete Windows workflow with the full mod, including saving and reopening a map, still needs a live test.
