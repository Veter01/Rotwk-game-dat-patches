# Building the in-game Wikipedia for ROTWK

The Wikipedia is an in-game encyclopedia and command hotkey editor for The Rise of the Witch-king. The v25 reference build covers Gondor, Elves, Dwarves, Mordor, Isengard, Goblins, and Angmar. Each faction has a Spellbook, Heroes, Units, Buildings, and Info page. The faction flags on the landing screen switch the four cover cards and all subsequent pages to the selected faction.

The guide covers the menu and data wiring, the image and language packs, and the engine integration. The [reference port](#rebuild-the-v25-port-for-rotwk-993) rebuilds the exact 9.9.3 executable from a matching base executable and an existing v25 Wikipedia executable. A new implementation needs its own native module and catalog data.

## Files and responsibilities

| File in the game directory | Contents |
| --- | --- |
| `lotrbfme2ep1.exe` | Native encyclopedia, input handling, hotkey dispatch and tooltip integration, and the supplemental language loader |
| `apt/mainmenu.big` | Options submenu entry and its APT callback |
| `lang/ROTWKWikipedia.str` | Menu labels, faction information, names, descriptions, requirements, and feedback messages |
| `__wikipedia_art.big` | Frames, faction flags, and the four landing-page covers per faction |
| `__wikipedia_spellbook.big` | Large Spellbook illustrations keyed by faction and spell slot |

Use the main menu and INI files from the build you are targeting. You will need a BIG extractor and packer, an APT editor or assembler, and a 32-bit native build toolchain if you are changing the engine code.

## 1. Add the entry to the Options submenu

1. Extract the target build's `apt/mainmenu.big`. Work with `MainMenu.apt` and preserve its companion `MainMenu.const`, `MainMenu.dat`, and geometry members. Rebuild any companion data your APT tool changes.
2. Add a button beside the existing Options entries. In the reference APT the instance is `ETWikipediaEntry` and its label token is `$ETWikipedia`, which resolves to `APT:ETWikipedia`.
3. Give the entry the submenu's existing font, rollover, press, and transition behavior. Route its click through `FSCommand:AptMainMenu::Options` with the argument `ETWikipedia`.
4. In the native Options handler, match that argument and open the encyclopedia. Keep the original callback path for every other argument. Repack the APT files and their geometry under their original archive paths.

The APT entry and its native handler form one feature. Test the entry by opening it from the real main menu, returning with **Back**, and opening it again after finishing a match.

## 2. Build the catalog from the target mod's INI data

Load the effective INI definitions after the mod's overrides. Use stable IDs from the INIs to join records and use language keys for their display text. A generator can build the tables at packaging time. The v25 executable contains compiled tables, so INI changes that affect the roster or command sets need a catalog rebuild.

| Encyclopedia page | Data to collect |
| --- | --- |
| Spellbook | Follow the faction's spellbook command set to its buttons, special powers, and sciences. Keep the command-set order and the actual power-point costs. |
| Heroes | Read recruitable heroes for the faction. Use their object portrait and command set, including the abilities from supported form changes. |
| Units | Read recruitable unit or horde objects, grouped by the building or ability that provides them. Keep the actual object identity and its portrait separate from the recruiting button. |
| Buildings | List buildable structures. Split their command buttons into **Recruitment** and **Upgrades**. Preserve each recruitment button's command ID and its requirements, including building level where applicable. |
| Info | Give each faction its own localized title and description. |

Join the object `CommandSet` to the entries in `CommandSet.ini`, then resolve those entries through `CommandButton.ini`. Use the object's `SelectPortrait` for its large portrait and the command's `ButtonImage` for its in-game button icon. Resolve those names through the mapped-image definitions. For example, Angmar summons four different troops from the Thrall Master. Use each summoned unit's portrait and retain the summoning context and command for its list entry.

Filter out catalog commands that should stay hidden, such as **Capture Building**, **Construct Mordor - Base Test**, and **Build Base**. Identify their command IDs in the target mod so translations do not affect the filter.

## 3. Wire the pages, descriptions, and hotkeys

Keep the active faction, page, selected catalog entry, and selected action as separate pieces of state. Clicking a recruitment, upgrade, or ability row selects it and shows its description and requirements below the list. Clicking its key cell starts key capture. Reset selection and scroll offsets when switching faction or page.

Make the catalog list, action list, and long descriptions scroll independently with vertical scrollbars. Measure the wrapped lines before laying out rows and clip each list to its viewport. Draw and hit-test against the same layout so a key cell keeps working after a resize. Use a single visible cursor and release mouse capture when leaving the overlay. Run the entry and exit animations on the game UI thread.

The encyclopedia, gameplay command handler, and command tooltip all use the same effective key.

1. Resolve the saved override by the command identity and the command-button context. Retain the game's normal key lookup if there is no override.
2. Capture `A`–`Z`, allow `Esc` to cancel key capture, and check for collisions with commands on the same card and reserved game controls.
3. Persist successful edits and update the live command lookup. Resolve that same key when formatting the tooltip's **Shortcut** field, including for units recruited from a building.
4. Put **Back** at the bottom left, **Defaults** in the center, and **Accept** at the bottom right. Defaults clears the Wikipedia overrides so the normal defaults take effect again. Keep the footer consistent across the detail pages.

The reference executable stores its overrides per user under `HKEY_CURRENT_USER\Software\Ennorath\RotWK\Wikipedia`. The Stop and Attack Move commands also interact with the general command options, so test their keys in both menus.

## 4. Add artwork and localization

### Artwork

Use the game atlas icons for the small lists. Pack the flags and four covers as custom TGA art in `__wikipedia_art.big`. The internal paths for the Gondor emblem and covers follow this layout.

```text
art\textures\wikipedia\gondor\hub_emblem.tga
art\textures\wikipedia\gondor\cover_spellbook.tga
art\textures\wikipedia\gondor\cover_heroes.tga
art\textures\wikipedia\gondor\cover_units.tga
art\textures\wikipedia\gondor\cover_buildings.tga
```

In the reference release each of the seven factions has 12 large Spellbook images. Pack them into `__wikipedia_spellbook.big` as uncompressed, top-origin, 24-bit TGA files at 512 × 512 pixels. The files are named after the point tier and the spell's position in that tier. Gondor uses the `men` folder for these images. For example, `art\textures\wikipedia\spellbook\men\05-01.tga` is the large portrait for Heal. When changing a spell list, regenerate the slot-to-path table against the new spell order.

Resolve the archive path through the game's file system. Load the large custom portrait for the selected spell and fall back to its native image if the custom portrait is absent. Read small icons from their mapped-image atlas and crop to the image's coordinates. The v25 renderer decodes full-resolution atlas pixels separately from the active graphics quality setting and area-filters images when reducing their size. This keeps small icons legible and prevents the large portraits from picking up scaling artifacts.

### Localization

The SAGE STR file uses `APT:ETWikipedia` for the submenu entry and `WIKI:` keys for the encyclopedia. The reference entries for the Spellbook tab and Gondor Barracks use these same three-line blocks.

```text
APT:ETWikipedia
"WIKIPEDIA"
END

WIKI:Spellbook
"Spellbook"
END

WIKI:Building.GondorBarracks.Name
"Barracks"
END

WIKI:Building.GondorBarracks.Description
"Trains Soldiers, Spearmen, and Tower Guards\nBuild Time: 30s"
END
```

Apply the same scheme to the title, tabs, buttons, faction Info pages, ability and spell names, descriptions, and requirements. For example, the Info page uses `WIKI:Faction.Angmar.InfoTitle` and `WIKI:Faction.Angmar.InfoDescription`.

In the 9.9.3 port, the active game language has priority. The native loader consults `lang/ROTWKWikipedia.str` for missing `WIKI:` keys and the exact `APT:ETWikipedia` key, then passes any remaining misses back to the engine. A key missing from all applicable tables follows the game's normal missing-string behavior. To translate the feature, add the same keys to your active language package or supply a translated supplemental STR in the encoding supported by your build. The English example is Windows-1252.

## 5. Integrate with the engine and handle graphics resets

Wire the APT callback, frame rendering, window input, command-key lookup, tooltip formatting, and language fallback into the target executable. When porting a compiled module, validate the original instructions at each hook, the calling conventions, and the return paths. Preserve the target executable's existing sections and allocate aligned space after them for the module. Update absolute references and relative branches where required. For a different EXE, rediscover the native targets and disassemble the result before testing it.

On Direct3D device reset, device loss, or a size change, invalidate device-dependent resources and pointer capture. Recalculate layout and enable hit testing when the overlay has a valid frame again. Clear stale state when the game loses focus or leaves a match. Recheck opening and closing the encyclopedia under both Medium and Ultra graphics settings.

## Rebuild the v25 port for ROTWK 9.9.3

The helper below migrates the existing v25 native code. In this 9.9.3 executable, the enlarged `.moteur` section already occupies the donor's original Wikipedia address range. The port moves the four donor sections by `0x17000` and appends `.wikiloc` for supplemental language loading.

| Section | Contents |
| --- | --- |
| `.gondor` | Encyclopedia UI, catalog, and hotkey code |
| `.wikisp` | Large Spellbook portrait paths and loader glue |
| `.wikifx` | Graphics reset and native image handling |
| `.wikiico` | Image resampling |
| `.wikiloc` | Supplemental STR lookup |

| Executable | SHA-256 of the extracted EXE |
| --- | --- |
| 9.9.3 base from `993Version.zip` | `631c2fd7013c425af1253258fcd32712bdefdf21b96d1b14fd13dd8160fcab25` |
| Wikipedia donor from `ROTWK-Wikipedia-v25.zip` | `662ce15c51e7ea653bad862a37856f354b8c90ba51d750117c82e1df87b00fe0` |
| 9.9.3 port built with GCC 14.2.0 and GNU binutils 2.44 | `87bebed553cfa3004cb2a82531c83915ee4b88d75dde758823ffcf215d1be236` |

Extract the two input executables as `inputs/993.exe` and `inputs/wiki-v25.exe`. Copy the Python helper below into `port_wikipedia_993.py`. Run with Python 3, GCC with `-m32` support, and GNU binutils on Linux or WSL. The helper uses assertions to check instruction bytes, so run Python with its default optimization level.

```bash
python3 port_wikipedia_993.py inputs/993.exe inputs/wiki-v25.exe dist/lotrbfme2ep1.exe
sha256sum dist/lotrbfme2ep1.exe
```

Copy the four resource files into `dist` using the paths in the [file table](#files-and-responsibilities). They are all available in the complete `ROTWK-9.9.3-Wikipedia-v25.zip` package. The table gives the source paths for assembling the same files from the earlier archives.

| Source ZIP | Member | Destination in `dist` |
| --- | --- | --- |
| `ROTWK-Men-Wikipedia-v2.zip` | `apt/mainmenu.big` | `apt/mainmenu.big` |
| `ROTWK-Wikipedia-v15.zip` | `__wikipedia_art.big` | `__wikipedia_art.big` |
| `ROTWK-Wikipedia-v22.zip` | `__wikipedia_spellbook.big` | `__wikipedia_spellbook.big` |
| `ROTWK-Wikipedia-v19.zip` | `Wikipedia-lotr.str` | `lang/ROTWKWikipedia.str` |

Run the packaging commands inside `dist` so users can extract the five files directly into the game directory.

```bash
cd dist
python3 - <<'PY'
from zipfile import ZIP_DEFLATED, ZipFile

files = [
    "lotrbfme2ep1.exe",
    "apt/mainmenu.big",
    "lang/ROTWKWikipedia.str",
    "__wikipedia_art.big",
    "__wikipedia_spellbook.big",
]
with ZipFile("../ROTWK-9.9.3-Wikipedia-v25.zip", "w", ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, arcname=path)
PY
python3 -m zipfile -t ../ROTWK-9.9.3-Wikipedia-v25.zip
```

<details>
<summary>Reference Python port helper</summary>

```python
"""Port one known Wikipedia v25 executable to the matching ROTWK 9.9.3 build."""
import argparse
import hashlib
import re
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

LOCALE_SOURCE = r"""
/* Supplemental text follows the game's active string tables and precedes its MISSING label. */
#define STDCALL __attribute__((stdcall))
#define THISCALL __attribute__((thiscall))

struct Table {
    unsigned count;
    void *entries;
    void *sorted_entries;
};

typedef unsigned char THISCALL LoadStrings(struct Table *, const char *, const char *, unsigned char *);
typedef void *THISCALL FindString(struct Table *, const char *);
typedef void *STDCALL EngineSupplement(const char *);

static struct Table wiki_text;
static int loaded;

static int match_key(const char *text, const char *expected)
{
    for (; *expected; ++expected, ++text) {
        unsigned char c = *text;
        if (c >= 'a' && c <= 'z')
            c -= 'a' - 'A';
        if (c != (unsigned char)*expected)
            return 0;
    }
    return 1;
}

void *STDCALL lookup_supplement(const char *key)
{
    if (key && (match_key(key, "WIKI:") ||
                (match_key(key, "APT:ETWIKIPEDIA") && !key[15]))) {
        if (!loaded && *(void * volatile *)0xdec598) {
            loaded = 1;
            ((LoadStrings *)0x6e7d9e)(&wiki_text, "lang\\ROTWKWikipedia.str", 0, 0);
        }
        if (wiki_text.count && wiki_text.sorted_entries) {
            void *result = ((FindString *)0x6e7903)(&wiki_text, key);
            if (result)
                return result;
        }
    }
    return ((EngineSupplement *)0x106acfb)(key);
}
"""

def u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def u16(data, offset):
    return struct.unpack_from("<H", data, offset)[0]


def align(size, alignment):
    return (size + alignment - 1) & -alignment


class PeImage:
    def __init__(self, path):
        self.data = bytearray(path.read_bytes())
        self.pe = u32(self.data, 0x3c)
        assert self.data[self.pe:self.pe + 4] == b"PE\0\0"
        self.coff = self.pe + 4
        assert u16(self.data, self.coff) == 0x14c
        self.optional = self.coff + 20
        assert u16(self.data, self.optional) == 0x10b
        self.sections_offset = self.optional + u16(self.data, self.coff + 16)
        self.base = u32(self.data, self.optional + 28)
        self.section_alignment = u32(self.data, self.optional + 32)
        self.file_alignment = u32(self.data, self.optional + 36)
        self.section_count = u16(self.data, self.coff + 2)
        self.sections = []
        for i in range(self.section_count):
            entry = self.sections_offset + 40 * i
            name, vs, va, rs, ro = struct.unpack_from("<8sIIII", self.data, entry)
            self.sections.append((name.rstrip(b"\0"), va + self.base, vs, ro, rs))

    def offset(self, address):
        for _, va, _, ro, rs in self.sections:
            if va <= address < va + rs and ro:
                return ro + address - va
        raise ValueError(f"No file-backed data at {address:#x}")

    def read32(self, address):
        return u32(self.data, self.offset(address))

    def replace(self, address, original, new):
        offset = self.offset(address)
        assert len(new) == len(original) and self.data[offset:offset + len(original)] == original, hex(address)
        self.data[offset:offset + len(new)] = new

    def replace32(self, address, original, new):
        self.replace(address, struct.pack("<I", original), struct.pack("<I", new))

    def append_code_and_data(self, code, address):
        header_offset = self.sections_offset + 40 * self.section_count
        assert header_offset + 40 <= u32(self.data, self.optional + 60)
        assert self.data[header_offset:header_offset + 40] == bytes(40)
        rva = address - self.base
        assert rva == u32(self.data, self.optional + 56)
        data_offset = align(len(self.data), self.file_alignment)
        raw_size = align(len(code), self.file_alignment)
        self.data.extend(bytes(data_offset - len(self.data)))
        self.data.extend(code)
        self.data.extend(bytes(raw_size - len(code)))
        header = struct.pack("<8sIIIIIIHHI", b".wikisp", len(code), rva, raw_size, data_offset,
                             0, 0, 0, 0, 0xe0000060)
        self.data[header_offset:header_offset + 40] = header
        struct.pack_into("<H", self.data, self.coff + 2, self.section_count + 1)
        struct.pack_into("<I", self.data, self.optional + 56, align(rva + len(code), self.section_alignment))
        struct.pack_into("<I", self.data, self.optional + 64, 0)


def run(*args):
    return subprocess.check_output(args, text=True)


EXPECTED_TARGET = "631c2fd7013c425af1253258fcd32712bdefdf21b96d1b14fd13dd8160fcab25"
EXPECTED_DONOR = "662ce15c51e7ea653bad862a37856f354b8c90ba51d750117c82e1df87b00fe0"

CODE_END = {b".gondor": 0x1074B75, b".wikisp": 0x10B2101, b".wikifx": 0x10B4628, b".wikiico": 0x10B5671}
# Pairs of packed 16-bit list entries whose little-endian representation resembles a pointer.
PACKED_LIST_VALUES = {0x1079200: 0x1070106, 0x107965C: 0x1090108, 0x1079660: 0x10B010A}
HOOKS = (
    (0x522202, bytes.fromhex("a17434dd008b1068f82fdd0050ff5240"), (0,)),
    (0x52263E, bytes.fromhex("385c2418746ba17434dd008b10e8cce3a7009090908305d834dd0001"), (0, 13, 21)),
    (0x522860, bytes.fromhex("5353535350ff5244"), (0,)),
    (0x71D0E0, bytes.fromhex("e8e6d60300"), (0,)),
    (0x91AF18, bytes.fromhex("56683024bd00"), (0,)),
    (0xF23334, bytes.fromhex("c7058476f20001000000"), (0,)),
    (0xF23DC5, bytes.fromhex("e8fafbffff"), (0,)),
)


def decode_code(file, start, end):
    output = run("objdump", "-d", "-Mintel", "--insn-width=16", f"--start-address={start:#x}",
                 f"--stop-address={end:#x}", str(file))
    instructions = []
    for line in output.splitlines():
        match = re.fullmatch(r"\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(\S.*)", line)
        if match:
            pc, encoding, asm = match.groups()
            instructions.append((int(pc, 16), bytes.fromhex(encoding), asm))
    assert instructions[0][0] == start and instructions[-1][0] + len(instructions[-1][1]) == end
    expected = start
    for pc, encoding, asm in instructions:
        assert pc == expected and "(bad)" not in asm, (hex(pc), asm)
        expected += len(encoding)
    return instructions


def relative_call(source, opcode, target):
    return bytes([opcode]) + struct.pack("<i", target - source - 5)


def relocate_section(donor, donor_path, section, sections, delta):
    name, start, size, offset, raw_size = section
    payload = bytearray(donor.data[offset:offset + size])
    recorded = set()

    def is_wiki(address):
        return any(va <= address < va + size for _, va, size, _, _ in sections)

    def rebase_pointers(base_offset, data, allowed=None):
        indexes = range(len(data) - 3) if allowed is not None else range(-base_offset % 4, len(data) - 3, 4)
        for i in indexes:
            number = u32(data, i)
            if is_wiki(number) and (allowed is None or number in allowed):
                position = base_offset + i
                if allowed is None and start + position in PACKED_LIST_VALUES:
                    assert number == PACKED_LIST_VALUES[start + position]
                    continue
                assert not any(n in recorded for n in range(position, position + 4)), (hex(start + position), hex(number))
                struct.pack_into("<I", payload, position, number + delta)
                recorded.update(range(position, position + 4))

    outside_branches = []
    for pc, encoding, asm in decode_code(donor_path, start, CODE_END[name]):
        assert payload[pc - start:pc - start + len(encoding)] == encoding
        branch = re.fullmatch(r"(?:call|j[a-z]+)\s+(0x[0-9a-f]+)", asm)
        if branch:
            destination = int(branch[1], 16)
            if not is_wiki(destination):
                assert len(encoding) in (5, 6), (hex(pc), asm)
                struct.pack_into("<i", payload, pc - start + len(encoding) - 4,
                                 destination - (pc + delta + len(encoding)))
                outside_branches.append((pc, destination))
        else:
            displayed = {int(word, 16) for word in re.findall(r"0x[0-9a-f]+", asm)}
            rebase_pointers(pc - start, encoding, displayed)

    data_start = CODE_END[name] - start
    rebase_pointers(data_start, bytes(payload[data_start:]))
    print(f"{name.decode()} {start:#x} -> {start + delta:#x}, {len(recorded) // 4} addresses, "
          f"{len(outside_branches)} external branches")
    return bytes(payload), outside_branches


def append_section(target, name, data, address):
    header = target.sections_offset + 40 * target.section_count
    target.append_code_and_data(data, address)
    assert len(name) <= 8
    target.data[header:header + 8] = name.ljust(8, b"\0")
    target.section_count += 1


def add_localization(target, work):
    address = target.base + u32(target.data, target.optional + 56)
    source = work / "wiki_locale.c"
    source.write_text(LOCALE_SOURCE, encoding="ascii")
    script = work / "wiki_locale.ld"
    script.write_text(
        f"SECTIONS {{ . = 0x{address:x}; "
        ".patch : { *(.text*) *(.rodata*) *(.data*) *(.bss*) BYTE(0) } "
        "/DISCARD/ : { *(.note*) *(.eh_frame*) *(.comment*) } }\n", encoding="ascii")
    obj = work / "wiki_locale.o"
    elf = work / "wiki_locale.elf"
    binary = work / "wiki_locale.bin"
    run("gcc", "-m32", "-Os", "-ffreestanding", "-fno-pic", "-fno-pie", "-fno-stack-protector",
        "-fno-asynchronous-unwind-tables", "-fno-unwind-tables", "-fno-ident", "-mno-sse", "-mno-mmx",
        "-mpreferred-stack-boundary=2", "-mincoming-stack-boundary=2", "-Wall", "-Wextra", "-Werror",
        "-c", str(source), "-o", str(obj))
    run("ld", "-m", "elf_i386", "--no-undefined", "--no-warn-rwx-segments", "-T", str(script),
        str(obj), "-o", str(elf))
    run("objcopy", "-O", "binary", "-j", ".patch", str(elf), str(binary))
    symbol = next(line.split()[0] for line in run("nm", str(elf)).splitlines() if line.endswith(" lookup_supplement"))
    target.replace(0x106ACC3, relative_call(0x106ACC3, 0xE8, 0x106ACFB),
                   relative_call(0x106ACC3, 0xE8, int(symbol, 16)))
    append_section(target, b".wikiloc", binary.read_bytes(), address)


def port(target_path, donor_path):
    donor = PeImage(donor_path)
    target = PeImage(target_path)
    for path, image, expected in ((target_path, target, EXPECTED_TARGET),
                                  (donor_path, donor, EXPECTED_DONOR)):
        actual = hashlib.sha256(image.data).hexdigest()
        if actual != expected:
            raise SystemExit(f"Unsupported executable {path}. Expected {expected}, found {actual}.")
    sections = donor.sections[-4:]
    delta = target.base + u32(target.data, target.optional + 56) - sections[0][1]

    loose_changes = [(location, location + len(old)) for location, old, _ in HOOKS]
    for section in sections:
        name, va, _, _, _ = section
        relocated, edges = relocate_section(donor, donor_path, section, sections, delta)
        for pc, destination in edges:
            if any(start <= destination < end for start, end in loose_changes):
                continue
            a, b = target.offset(destination), donor.offset(destination)
            assert target.data[a:a + 8] == donor.data[b:b + 8], (hex(pc), hex(destination))
        append_section(target, name, relocated, va + delta)

    for pc, expected, offsets in HOOKS:
        source = donor.offset(pc)
        patch = bytearray(donor.data[source:source + len(expected)])
        for offset in offsets:
            assert patch[offset] in (0xE8, 0xE9)
            old_destination = pc + offset + 5 + struct.unpack_from("<i", patch, offset + 1)[0]
            assert any(start <= old_destination < start + size for _, start, size, _, _ in sections)
            patch[offset:offset + 5] = relative_call(pc + offset, patch[offset], old_destination + delta)
        target.replace(pc, expected, patch)
    tooltip_slot = 0xC4EE14
    assert donor.read32(tooltip_slot) == 0x10726D6
    target.replace32(tooltip_slot, 0x807A81, 0x10726D6 + delta)
    with TemporaryDirectory(prefix="rotwk-wiki-") as directory:
        add_localization(target, Path(directory))
    return target.data



def main():
    if not __debug__:
        raise SystemExit("Run Python without -O so the instruction-byte checks are enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="unpatched 9.9.3 executable")
    parser.add_argument("donor", type=Path, help="unported v25 Wikipedia executable")
    parser.add_argument("output", type=Path, help="new output file")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose an output path that does not exist.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = port(args.target, args.donor)
    with args.output.open("xb") as output:
        output.write(data)
    print(hashlib.sha256(data).hexdigest(), args.output)


if __name__ == "__main__":
    main()
```

</details>

## Verify the build in-game

- Open the Wikipedia from Options, use **Back** and **Accept**, and reopen it after returning from a match. Check input after Alt-Tab and after changing display mode.
- Switch through all seven factions and open each tab. Check that long action names wrap, descriptions scroll to the final line, and the four Thrall Master units use their own portraits.
- Remap a recruitment command from **Buildings → Recruitment**, confirm it, restart the game, and compare the actual command and the tooltip's **Shortcut** value. Repeat with an ability, then use **Defaults** to restore the original keys.
- Change graphics quality from Medium to Ultra. Reopen the Wikipedia, check small icons against their original game images, and inspect several large Spellbook images.
- Load a language pack with a translated Wikipedia key and verify that it takes precedence over the supplemental English text. Test a key absent from both tables to verify normal missing-string handling.

The embedded helper was verified against the reference EXE byte for byte. The port's text lookup, portraits, hotkey resolution, and graphics reset were checked on a test harness. The full in-game checks above require a Windows ROTWK installation.

## Ennorath port and fixes

The Ennorath build targets the mod's own `game.dat`, menu and INI definitions. Use those inputs when regenerating the catalog or rebuilding the native integration. The 9.9.3 helper above targets a different executable. Ennorath's faction order is **Gondor, Arnor, Rohan, Lothlórien, Imladris, Dwarves, Isengard, Mordor, Misty Mountains, Angmar, Harad**.

### Menu and engine

1. Copy the target main menu and its companions to the `EnnoMenu` asset family. Rename the APT, constants, DAT, geometry directory and menu texture consistently. Point the engine's menu references to `EnnoMenu.apt`.
2. Keep the **Wikipedia** button in **Options**. Its label is `APT:ETWikipedia` and its Options callback argument is `ETWikipedia`. Replace the `MyHeroes` movie clip with an empty clip at the same instance name so the existing timeline can resolve it. Center the four visible main-menu buttons and omit player-created hero entries from the catalog.
3. Validate the original hook bytes and the PE layout before shipping `game.dat`. In the Ennorath port, a zero-filled section covers the aligned virtual address gap before the relocated code. When the section table has no room for another entry, extend the last section and update its virtual size, raw size and `SizeOfImage`.
4. On building cards, leave room for the key header when the right-hand list has a scrollbar. Use matching rectangles for drawing and hit-testing **Recruitment** and **Upgrades**.

### Catalog and artwork corrections

| Area | Ennorath behavior |
| --- | --- |
| Ability lists | Hide neutral, aggressive and defensive stance controls, internal ring transitions such as `WK Ring Gain`, and helper buttons such as `Ara King Hidden` and `GandalfderWeie`. Put Attack Move and Stop at the end of the list. Keep the visible Gandalf the White entry. |
| Ability variants | Merge duplicate buttons that represent one visible action while keeping their command IDs for hotkey lookup. Uglúk's Hard March uses one row for both ranks. Normal Saruman uses the regular and level-up command sets, with the level-five speech upgrade alongside his leadership ability. |
| Unit and recruitment lists | Deduplicate summons from the Thrall Master and recruits from the Arthedain camp. Omit Hunters of Rhudaur and merge the Citadel Guards' two Shield Wall entries. Include all seven Dwarven siege entries, including the Iron Hills ram and catapult. Hide the internal ring-icon upgrades on the Veterans of Khazad-Dûm. |
| Sorcerers | Follow each school upgrade to the replacement horde and its command sets. Show three school selectors, six spells and three passive effects. Label the school and any additional requirement for each effect. Omit the automatic summon transitions from the visible list. |
| Hero forms | Keep 19 Ring Hero profiles in a separate group, including both Galadriels, Sauron and the Necromancer. Add a regular Théoden card beside Théoden the Reckless, with his own portrait, mount command and abilities. Follow the Mordor Witch-king's supported forms to collect his abilities. |
| Isengard buildings | Use the construction button's `BIFortress` image in the small list and `BPIFortress` for the portrait. Add 15 entries under **Add-ons**, including the Warg Pit's Auxiliary Mechanism. Read the construction buttons from the expansion pads. |
| Icons and portraits | Use the mod's current portraits for heroes such as Beregond and Bard. Resolve mapped images for mount and weapon toggles, Mountain Troll rock throw and catapult targeting. Hide the troll's internal toggle and passenger-grab rows and the Mordor Siege Tower's two Retract rows. |
| Image scaling | Decode the original atlas or TGA at full resolution. Crop icons to their mapped-image rectangle, area-filter when shrinking, and interpolate when enlarging. Check both the faction covers and large Spellbook portraits for color noise or excessive pixelation. |

### Combined BIG and Russian text

The release is `Ennorath-Wikipedia-RU.zip`. Its `__ennorath_wikipedia.big` combines the 101 resources from `__ennorath_wikipedia_menu.big`, `__wikipedia_art.big`, and `__wikipedia_spellbook.big` and adds `data\EnnorathWiki.csf`. Preserve the exact internal paths for the renamed menu assets, faction covers and Spellbook images. When merging, compare paths case-insensitively with normalized path separators so duplicate virtual paths cannot silently overwrite one another.

The bundled `lotr.str` is the editable Russian source for the Wikipedia strings. It contains 5,758 labels and uses UTF-8 with a BOM. Keep all `WIKI:` IDs and `APT:ETWikipedia` when translating and preserve escape sequences such as `\n`. The shipped engine reads the Unicode CSF from the combined BIG through the supplemental language loader. The active game language still has priority for keys it already defines.

After editing `lotr.str`, compile the updated strings to CSF and replace `data\EnnorathWiki.csf` in the BIG. The following Python snippet converts the three-line STR format used in the release. Run it beside `lotr.str`, then import the output at the internal path above using your BIG packer.

```python
from pathlib import Path
import re
import struct

source = Path("lotr.str").read_text(encoding="utf-8-sig")
pattern = r'^(\S+)\n"((?:\\.|[^"\\\n])*)"\nEND$'
rows = re.findall(pattern, source, re.M)
if not rows or len(rows) != source.count("\nEND"):
    raise ValueError("Check the key, quoted text and END block for each string.")
if len({key.casefold() for key, _ in rows}) != len(rows):
    raise ValueError("Duplicate language key.")

escapes = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}
data = bytearray(struct.pack("<4s5I", b" FSC", 3, len(rows), len(rows), 0, 0))
for key, value in rows:
    label = key.encode("ascii")
    text = re.sub(r'\\([nrt"\\])', lambda match: escapes[match[1]], value)
    if "\0" in text or "\uffff" in text:
        raise ValueError(f"Unsupported character in {key}.")
    utf16 = text.encode("utf-16le")
    data.extend(struct.pack("<4sII", b" LBL", 1, len(label)) + label)
    data.extend(struct.pack("<4sI", b" RTS", len(utf16) // 2))
    data.extend(byte ^ 0xff for byte in utf16)
Path("EnnorathWiki.csf").write_bytes(data)
```

### Install and verify

- Close the game and move the three superseded Wikipedia BIGs out of the mod directory. Copy `game.dat` and `__ennorath_wikipedia.big` from the ZIP into the mod directory. Keep `lotr.str` with the translation sources.
- Open **Options → Wikipedia**, check the faction order and switch through the five tabs. Check the Russian labels, long descriptions and graphics at different quality settings.
- Check the ordinary Théoden card, Saruman, Uglúk, the Angmar Sorcerers and the Isengard Add-ons. In Gondor Barracks, switch both right-panel tabs and make sure the key header has room when the list scrolls.
- Remap Hard March and test its original and upgraded buttons. Check that the selected key also appears in the tooltip.

The release checks covered the archive payloads, the STR-to-CSF round trip and the native test harness for locale lookup, tab hit-testing and hotkey resolution. Full in-game verification requires Ennorath on Windows. The Russian catalog names and key terms were reviewed manually, with machine translation used for some descriptions and tooltips.
