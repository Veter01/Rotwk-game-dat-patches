# Reproduce the patched WorldBuilder executable

[Guide index](README.md) · [Verification](Verification.md) · [Builder](src/build.py) · [Assembly](src/editor.s)

## Input and output files

The input editor already contains `.wbfind`, `.wbcache` and `.wbini`. Use the **26 December editor** from the supplied pair. The earlier 18 December build and the stock EA editor have different layouts. Verify the SHA-256 values before making any change.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Input `worldbuilder.exe` | 34,480,128 | `253f58953487c8603f8d4f20cbaa89c9e085f096e58fca2817a0fefc9208935b` |
| Reference `game.dat` | 57,280,000 | `9dfe77a76fde38ab5667a1bec77f076e13d45046315817352804c5948160e7bd` |
| Output `worldbuilder.exe` | 34,484,224 | `ed52642d436ba22f5794c28e2c12a86621daf56a22dcf63c531297b1dbf463c5` |

## Build on Linux

The verified toolchain is Python 3.12.16 and GNU binutils 2.44 on x86-64 Debian 13. The assembler needs `--32` support and the linker needs the `elf_i386` emulation. The Python versions are pinned in [requirements.txt](src/requirements.txt). Unicorn is used by the tests.

1. In a shell, open the folder containing this file. Create an isolated environment and the input and output directories.

   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r src/requirements.txt
   as --version
   ld --version
   mkdir -p input out
   ```

2. Place the two original files in `input/`. Check the names, letter case and digests. The destination path must be unused.

   ```bash
   sha256sum input/worldbuilder.exe input/game.dat
   python src/build.py input/worldbuilder.exe input/game.dat out/worldbuilder.exe
   sha256sum out/worldbuilder.exe
   ```

3. Verify the output before installation.

   ```bash
   python src/test_editor.py input/worldbuilder.exe input/game.dat out/worldbuilder.exe
   ```

The builder rejects the wrong input revision, mismatched original instructions, an occupied output path or an unexpected final digest. If it reports an output mismatch, check the binutils version and source files. A port to a different revision needs a fresh review of addresses, calling conventions and structure layouts.

## How the patch is assembled

All addresses are **preferred virtual addresses** in a 32-bit PE image with base `0x00400000`. Obtain an RVA by subtracting the base, then translate it through the PE section table. The code uses `pe.get_offset_from_rva(va - BASE)`.

1. `Image` verifies each input hash, maps both images as data and resolves strings by virtual address. `generate` compares the shared power fields, draw settings and prior extensions against the game tables.
2. `generate` combines [editor.s](src/editor.s) with the field tables. The linker resolves references to editor functions. GNU `as --32` and `ld -melf_i386 --emit-relocs` build a temporary ELF image. Its symbols determine the final call targets.
3. `rebuild` checks the original instruction at every edit site. It redirects the six new field rules, module registration, weapon reader, draw binder, draw-data initialization and five calls that produce temporary matrices.
4. The builder translates new absolute `R_386_32` references to PE `HIGHLOW` relocations. The two existing table-bound fixups remain in the original directory. Relative branches retain their displacement encoding.
5. The builder adds two sections, adjusts PE sizes and checksums and validates the final file digest before saving it.

| Section | VA | File bytes | Virtual size | Use |
| --- | --- | ---: | --- | --- |
| `.wb5` | `0x02558000` | 4,096 | `0x4000` | Read-only executable helpers, tables and strings |
| `.wbpose` | `0x0255C000` | 0 | `0x100004` | Zero-initialized writable draw settings and counter |

The output has 19 sections, 280 additional relocation entries, `SizeOfImage = 0x0225D000` and PE checksum `0x020E78C4`.

## How a field reaches its reader

The native dispatcher at `0x006D1310` tries the active descriptor tables first. Each 16-byte row holds a key pointer, a reader pointer, a reader argument and a destination offset. A native match calls the reader with the destination computed from the current object.

On a miss, the existing matcher at `0x0250AF47` looks up a 12-byte compatibility rule. The rule contains a case-sensitive key, an existing descriptor address called a marker, and a reader mode. The matcher checks whether the active block includes that descriptor. The marker field can be absent from the INI text.

The builder copies the original 41 rules intact, then adds six. The operands at `0x0250AF4E` and `0x0250AF9C` now point to the range `[0x025582C0, 0x025584F4)`. A miss still reaches the editor's unknown-field path at `0x006D1518`.

| New rule mode | What it reads | Where it goes |
| ---: | --- | --- |
| 1 | Boolean | Temporary storage |
| 3 | One required token | Consumed during load |
| 4 | One required token and the rest of the line | Consumed during load |
| 7 | Model-condition flags | Temporary 76-byte mask |

Standalone modules and nested weapon blocks use separate tables. See [AbilityLockSpecialPower](guides/AbilityLockSpecialPower.md) and [AbilityLockNugget](guides/AbilityLockNugget.md) for their construction and lifetime.

## Install or roll back

1. Close WorldBuilder. Save a copy of the current `worldbuilder.exe` outside the ROTWK directory.
2. Copy the verified output into the ROTWK folder under its original name. Keep the existing `game.dat`, BIG archives, maps, language files and mod launch arguments.
3. Launch the editor with the mod. Use a disposable map copy and follow the [Windows checks](Verification.md#windows-checks).
4. To roll back, close the editor and restore the backed-up executable. Restore any test-only INI edits separately before launching the older version.
