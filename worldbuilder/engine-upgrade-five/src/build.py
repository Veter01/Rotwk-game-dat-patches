"""Reproduce the Ennorath WorldBuilder 5 compatibility build from two local inputs."""

from pathlib import Path
import argparse
import hashlib
import struct
import subprocess
import tempfile

import pefile
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parent
BASE = 0x00400000
CODE = 0x02558000
DATA = 0x0255C000
EDITOR = "253f58953487c8603f8d4f20cbaa89c9e085f096e58fca2817a0fefc9208935b"
GAME = "9dfe77a76fde38ab5667a1bec77f076e13d45046315817352804c5948160e7bd"
RESULT = "ed52642d436ba22f5794c28e2c12a86621daf56a22dcf63c531297b1dbf463c5"
DRAW_CALLS = [0x92C389, 0x939A08, 0x93A20F, 0x93FD6E, 0x94B306]
API = dict(
    prior_registration=0x253EF50,
    read_name=0x402EE1,
    destroy_name=0x40B0E6,
    generic_activation=0xC7D770,
    register_module=0xC93CC0,
    allocate=0x6FC1A0,
    initialize_data=0x11D0050,
    parse_bound=0x6D2050,
    bind_table=0x6CD090,
    next_token=0x6D20A0,
    clear_chain=0x6CCD60,
    parse_chain=0x6D1310,
    parse_single=0x6D1FF0,
    read_float=0x6D46C0,
    read_vector=0x6D5320,
    read_bool=0x6D3400,
    read_time=0xE6CB10,
    read_tokens=0x250B0DB,
    base_transform=0x92ADD0,
)
# Each tuple is a field name, a native descriptor in the required parser and
# the corresponding .wbini reader mode. Only the exact block can match.
RULES = [
    ("AttributeModifierTargets", 0x1F5B8E0, 4),
    ("AttributeModifierFilter", 0x1F5B8E0, 4),
    ("TargetFX", 0x1F5B8E0, 3),
    ("ModelConditionTrigger", 0x1F3E3B0, 7),
    ("RespawnButtonImage", 0x250CD8C, 3),
    ("DeathTypeLikeNormal", 0x1F1D6A0, 1),
]
# The two spellings are intentional. The original design uses "Abilites".
ABILITY = [
    ("RadiusEffect", "read_float", 0xD8),
    ("LockDuration", "read_time", 0xDC),
    ("LockNonSpecialPowerAbilites", "read_bool", 0xE0),
    ("LockNonSpecialPowerAbilities", "read_bool", 0xE0),
    ("TargetIsInvulnerable", "read_bool", 0xE4),
    ("TargetFX", "optional_tokens", 0),
    ("AcceptanceFilter", "read_tokens", 0),
    ("AttributeModifierOnTargets", "optional_tokens", 0),
    ("MorphTarget", "read_bool", 0xE8),
    ("MorphTemplate", "optional_tokens", 0),
    ("DamageBreakMorph", "read_bool", 0xEC),
    ("MorphTargetControllable", "read_bool", 0xF0),
    ("MorphTargetWandering", "read_bool", 0xF4),
    ("WanderingRadius", "read_float", 0xF8),
]
NUGGET = [
    ("Radius", "read_float", 0),
    ("Duration", "read_time", 4),
    ("LockNonSpecialPowerAbilites", "read_bool", 8),
    ("LockNonSpecialPowerAbilities", "read_bool", 8),
    ("SpecialObjectFilter", "read_tokens", 0),
    ("LockFX", "optional_tokens", 0),
    ("RequiredUpgradeNames", "read_tokens", 0),
    ("ForbiddenUpgradeNames", "read_tokens", 0),
    ("CriticalStrikeOnly", "read_bool", 12),
]


def check(value, reason):
    if not value:
        raise ValueError(reason)


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def u(buf, i):
    return struct.unpack_from("<I", buf, i)[0]


def p(x):
    return struct.pack("<I", x & 0xFFFFFFFF)


def align(x):
    return (x + 4095) & ~4095


def call(at, target):
    return b"\xe8" + p(target - at - 5)


class Image:
    def __init__(self, path, digest):
        self.raw = path.read_bytes()
        check(sha(self.raw) == digest, f"Unexpected SHA-256 for {path}")
        self.pe = pefile.PE(data=self.raw, fast_load=True)
        check(self.pe.OPTIONAL_HEADER.ImageBase == BASE, "Wrong image base")
        self.mem = bytes(BASE) + self.pe.get_memory_mapped_image()

    def word(self, address):
        return u(self.mem, address)

    def label(self, row):
        ptr = self.word(row)
        return self.mem[ptr : ptr + 128].split(b"\0")[0].decode("ascii")


def generate(wb, game):
    """Emit the data tables as assembler so all absolute pointers are relocatable."""
    ext = dict(API)
    lines = [".equ ABILITY_SIZE, 0xFC", (ROOT / "editor.s").read_text()]
    labels = {}

    def text(key):
        return labels.setdefault(key, "key_" + str(len(labels)))

    def address(va):
        check(BASE <= va < CODE, "Invalid original reference")
        ext.setdefault(f"at_{va:x}", va)
        return f"at_{va:x}"

    def begin(name):
        lines.extend([".balign 16", name + ":"])

    def row(*values):
        lines.append(".long " + ", ".join(map(str, values)))

    def fields(items):
        for name, routine, dest in items:
            row(text(name), routine, 0, dest)
        lines.append(".zero 16")

    # Verify the existing Ennorath revision before extending it.
    expected = [
        "DisplayMovementSpeed",
        "DisplayAttackSpeed",
        "DisplayArmor",
        "DisplayRechageTime",
        "DisplayRechargeTime",
        "ModelOffset",
        "UseOnSelfOnly",
        "EnableOnModelCondition",
        "DisableOnModelCondition",
        "AttachToObject",
    ]
    game_rows = [0x1272250 + i * 16 for i in range(5)] + [
        0x25A7278,
        0x25A7348,
        0x25A7358,
        0x25A7368,
        0x25A74A8,
    ]
    for i, (va, key) in enumerate(zip(game_rows, expected)):
        check(
            game.label(va) == wb.label(0x25572F0 + i * 12) == key, "Wrong input field"
        )
    check(
        game.label(0x25A7268) == "W3DScale"
        and game.label(0x25A7388) == wb.label(0x1EAB690) == "SpawnPointBoneName",
        "Unexpected draw or spawn table",
    )
    check(wb.word(0x1EAB694) == 0x255740C, "Multi-bone reader missing")
    check(wb.label(0x1E8C8A8) == "DamageNugget", "Unexpected Weapon table")
    check(wb.label(0x1E45AA0) == "AttachModel", "Unexpected draw table")
    begin("compat_start")
    for j in range(0x255717C, 0x2557368, 12):
        row(address(wb.word(j)), address(wb.word(j + 4)), wb.word(j + 8))
    markers = ["LevelFX"] * 3 + ["HeroModeTrigger", "ButtonImage", "DamageTaperOff"]
    for (key, marker, mode), marker_name in zip(RULES, markers):
        check(wb.label(marker) == marker_name, "Bad marker " + key)
        row(text(key), address(marker), mode)
    lines.extend(["compat_end:", ".zero 12"])

    begin("ability_fields")
    # Keep only the shared prefix. All sixty entries are verified against the game.
    for i in range(60):
        at = 0x253EA70 + i * 16
        check(wb.label(at) == game.label(0x14BA4F0 + i * 16), "Bad common power key")
        check(
            wb.word(at + 8) == 0 and wb.word(at + 12) <= 0xD4, "Bad common power offset"
        )
        row(address(wb.word(at)), address(wb.word(at + 4)), 0, wb.word(at + 12))
    check(wb.label(at + 16) == "TauntRadius", "Wrong common field count")
    fields(ABILITY)
    begin("weapon_fields")
    fields([("AbilityLockNugget", "parse_nugget", 0)])
    begin("nugget_fields")
    fields(NUGGET)
    begin("draw_fields")
    row(text("W3DScale"), "read_pose", 0, 0x155)
    row(text("ModelOffset"), "read_pose", 1, 0x155)
    lines.append(".zero 16")
    lines.append('ability_name: .asciz "AbilityLockSpecialPower"')
    for key, symbol in labels.items():
        lines.append(f'{symbol}: .asciz "{key}"')
    script = f"""
ENTRY(register_ability)
PHDRS {{ code PT_LOAD FLAGS(5); data PT_LOAD FLAGS(6); }}
SECTIONS {{
 . = {CODE};
 .patch : {{ *(.text*) }} :code
 . = {DATA};
 .state (NOLOAD) : {{ *(.bss*) }} :data
 /DISCARD/ : {{ *(.comment*) *(.note*) }}
}}
"""
    script += "".join(f"{key} = {value};\n" for key, value in ext.items())
    return "\n".join(lines) + "\n", script


def assemble(wb, game):
    program, script = generate(wb, game)
    with tempfile.TemporaryDirectory() as temp:
        t = Path(temp)
        (t / "patch.s").write_text(program)
        (t / "layout.ld").write_text(script)
        subprocess.run(["as", "--32", "-o", "patch.o", "patch.s"], check=True, cwd=t)
        subprocess.run(
            [
                "ld",
                "-melf_i386",
                "--emit-relocs",
                "-T",
                "layout.ld",
                "-o",
                "patch.elf",
                "patch.o",
            ],
            check=True,
            cwd=t,
        )
        with (t / "patch.elf").open("rb") as stream:
            elf = ELFFile(stream)
            code = elf.get_section_by_name(".patch")
            data = elf.get_section_by_name(".state")
            check(
                code["sh_addr"] == CODE and data["sh_addr"] == DATA, "Layout mismatch"
            )
            symbols = {
                i.name: i["st_value"]
                for i in elf.get_section_by_name(".symtab").iter_symbols()
                if i.name
            }
            fixes = set()
            for item in elf.get_section_by_name(".rel.patch").iter_relocations():
                check(item["r_info_type"] in (1, 2), "Unknown relocation")
                if item["r_info_type"] == 1:
                    fixes.add(item["r_offset"])
            return code.data(), data["sh_size"], symbols, fixes


def rebuild(wb, game):
    code, bss, sym, fixes = assemble(wb, game)
    pe = wb.pe
    out = bytearray(wb.raw)
    hdr, opt = pe.FILE_HEADER, pe.OPTIONAL_HEADER

    def change(va, old, new):
        off = pe.get_offset_from_rva(va - BASE)
        check(
            len(new) == len(old) and out[off : off + len(old)] == old,
            f"Mismatch at {va:#x}",
        )
        out[off : off + len(new)] = new

    def write(structure, field, value):
        struct.pack_into("<I", out, structure.get_field_absolute_offset(field), value)

    def redirect(va, prev, name):
        change(va, call(va, prev), call(va, sym[name]))

    change(0x250AF4E, p(0x255717C), p(sym["compat_start"]))
    change(0x250AF9C, p(0x2557368), p(sym["compat_end"]))
    redirect(0xC75E1D, API["prior_registration"], "register_ability")
    redirect(0xBB6BCC, API["parse_single"], "weapon_block")
    redirect(0x9254BD, API["bind_table"], "bind_draw")
    change(
        0x924FA3,
        bytes.fromhex("c6825401000000"),
        call(0x924FA3, sym["clear_draw"]) + b"\x90\x90",
    )
    for va in DRAW_CALLS:
        redirect(va, API["base_transform"], "draw_transform")

    # Reuse the two old fixups for the redirected bounds and append new pages.
    reloc = opt.DATA_DIRECTORY[5]
    start = BASE + reloc.VirtualAddress
    end = start + reloc.Size
    pos = start
    needed = {0x250AF4E, 0x250AF9C}
    while pos < end:
        page, n = struct.unpack_from("<II", wb.mem, pos)
        check(n >= 8 and n % 4 == 0, "Invalid relocation page")
        if BASE + page == 0x250A000:
            for (v,) in struct.iter_unpack("<H", wb.mem[pos + 8 : pos + n]):
                if v >> 12 == 3:
                    needed.discard(BASE + page + (v & 4095))
        pos += n
    check(pos == end and not needed, "Input relocation mismatch")
    extra = bytearray()
    for page in sorted({i & ~4095 for i in fixes}):
        entries = sorted(0x3000 | (i & 4095) for i in fixes if i & ~4095 == page)
        if len(entries) % 2:
            entries.append(0)
        extra += struct.pack("<II", page - BASE, 8 + len(entries) * 2)
        extra += struct.pack(f"<{len(entries)}H", *entries)
    check(end + len(extra) <= 0x2507000, "No relocation space")
    change(end, bytes(len(extra)), extra)
    write(reloc, "Size", reloc.Size + len(extra))

    n = align(len(code))
    check(BASE + opt.SizeOfImage == CODE and CODE + n <= DATA, "No space for code")
    check(
        len(out) % 4096 == 0 and opt.SectionAlignment == opt.FileAlignment == 4096,
        "Unexpected alignment",
    )
    off = pe.sections[-1].get_file_offset() + 40
    check(
        off + 80 <= opt.SizeOfHeaders and not any(out[off : off + 80]),
        "No header space",
    )
    info = "<8sIIIIIIHHI"
    struct.pack_into(
        info,
        out,
        off,
        b".wb5",
        DATA - CODE,
        CODE - BASE,
        n,
        len(out),
        0,
        0,
        0,
        0,
        0x60000020,
    )
    struct.pack_into(
        info, out, off + 40, b".wbpose", bss, DATA - BASE, 0, 0, 0, 0, 0, 0, 0xC0000080
    )
    out += code + bytes(n - len(code))
    struct.pack_into(
        "<H",
        out,
        hdr.get_field_absolute_offset("NumberOfSections"),
        hdr.NumberOfSections + 2,
    )
    write(opt, "SizeOfCode", opt.SizeOfCode + n)
    write(opt, "SizeOfUninitializedData", opt.SizeOfUninitializedData + align(bss))
    write(opt, "SizeOfImage", DATA - BASE + align(bss))
    write(opt, "CheckSum", 0)
    total = sum(memoryview(out).cast("H"))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    write(opt, "CheckSum", total + len(out))
    return bytes(out), sym, fixes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("editor", "game", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    check(not args.output.exists(), "Use a new output path")
    wb, game = Image(args.editor, EDITOR), Image(args.game, GAME)
    result, symbols, fixes = rebuild(wb, game)
    digest = sha(result)
    print(f"SHA-256 {digest}   {len(fixes)} new relocations")
    for key in (
        "register_ability",
        "construct_ability",
        "weapon_block",
        "parse_nugget",
        "bind_draw",
        "read_pose",
        "draw_transform",
        "compat_start",
        "compat_end",
        "ability_fields",
        "nugget_fields",
        "draw_fields",
    ):
        print(f"{key:24s} 0x{symbols[key]:08X}")
    check(digest == RESULT, "Unexpected output. Check sources and binutils version.")
    with args.output.open("xb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
