"""Offline x86 checks. Run with the unmodified editor, reference game.dat and output as arguments.

The dispatcher, scoped lookup, generated tables, binder, nested block handling and
transform arithmetic run as machine code. A test harness supplies INI lines, token
services, imported C library functions, module allocation, time conversion and
the base matrix. No Windows program is launched.
"""

import argparse
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX as AX,
    UC_X86_REG_ECX as CX,
    UC_X86_REG_EDX as DX,
    UC_X86_REG_EIP as IP,
    UC_X86_REG_ESP as SP,
    UC_X86_REG_ESI as SI,
    UC_X86_REG_EDI as DI,
    UC_X86_REG_EBP as BP,
    UC_X86_REG_EBX as BX,
)
from build import (
    Image,
    EDITOR,
    GAME,
    RESULT,
    CODE,
    DATA,
    API,
    ABILITY,
    NUGGET,
    DRAW_CALLS,
    RULES,
    call,
    u,
    p,
    rebuild,
    check,
)

STACK, STOP, STUB = 0x3600000, 0x3000000, 0x3000100
INI, MEM, MOD, MAT, OBJ, CHAIN = (0x3100000 + 0x10000 * i for i in range(6))
F = lambda x: struct.pack("<f", x)


def audit(w, game, e):
    rebuilt, sym, fixes = rebuild(w, game)
    check(rebuilt == e.raw, "Rebuild differs")
    check(e.pe.OPTIONAL_HEADER.CheckSum == e.pe.generate_checksum(), "PE checksum")
    check(
        e.mem[0x253A000:0x2558000] == w.mem[0x253A000:0x2558000],
        "Old extensions changed",
    )
    for start, end in [
        (0x5805C2, 0x5805C7),
        (0xC2AD60, 0xC30100),
        (0x14A60D1, 0x14A6242),
        (0xBF4CF0, 0xBF52E0),
    ]:
        check(w.mem[start:end] == e.mem[start:end], "Previous code changed")
    for addr in DRAW_CALLS:
        check(e.mem[addr : addr + 5] == call(addr, sym["draw_transform"]), "Draw call")
    pos = sym["compat_start"]
    check(e.mem[pos : pos + 41 * 12] == w.mem[0x255717C:0x2557368], "Lost old rules")
    check(sym["compat_end"] - pos == 47 * 12, "Invalid compatibility table")

    def table(base, n):
        addr = sym[base]
        result = [e.label(addr + i * 16) for i in range(n)]
        check(
            len(set(result)) == n and all(result) and e.word(addr + n * 16) == 0, base
        )
        return result

    common = [game.label(0x14BA4F0 + i * 16) for i in range(60)]
    check(
        table("ability_fields", 74) == common + [x[0] for x in ABILITY], "Ability table"
    )
    check(table("nugget_fields", 9) == [x[0] for x in NUGGET], "Nugget table")
    check(table("draw_fields", 2) == ["W3DScale", "ModelOffset"], "Draw table")
    # Inspect the actual output relocation directory, including old and new ranges.
    directory = e.pe.OPTIONAL_HEADER.DATA_DIRECTORY[5]
    off = 0x400000 + directory.VirtualAddress
    stop = off + directory.Size
    active = []
    while off < stop:
        rva, size = struct.unpack_from("<II", e.mem, off)
        for (val,) in struct.iter_unpack("<H", e.mem[off + 8 : off + size]):
            if val >> 12 == 3:
                active.append(0x400000 + rva + (val & 4095))
        off += size
    added = [i for i in active if CODE <= i < DATA]
    check(set(added) == fixes and len(added) == len(fixes), "Bad new relocations")
    check(active.count(0x250AF4E) == active.count(0x250AF9C) == 1, "Rule bounds")
    print(
        "PASS  PE checksum, exact rebuild, inherited sections, tables and relocations"
    )
    return sym


class Runner:
    def __init__(self, img, sym):
        self.z = sym
        self.img = img
        self.vm = Uc(UC_ARCH_X86, UC_MODE_32)
        m = self.vm
        m.mem_map(0, 0x1000)
        m.mem_map(0x400000, 0x2300000)
        m.mem_write(0x400000, img.mem[0x400000:])
        m.mem_map(STOP, 0x700000)
        self.r, self.w = m.reg_read, m.reg_write
        self.rd, self.wr = m.mem_read, m.mem_write
        self.lines = []
        self.tokens = []
        self.done = []
        self.seen = []
        self.conditions = []
        self.reg = []
        self.base_calls = 0
        self.reject = None
        self.wr(INI + 0x428, p(INI + 0x900))
        self.wr(INI + 0x900, b"End\0")
        for i, slot in enumerate([0x22F5188, 0x22F4FF8, 0x22F51B4]):
            self.wr(slot, p(STUB + i * 16))
        points = [
            STUB,
            STUB + 16,
            STUB + 32,
            0x6D1070,
            0x6D20A0,
            0x6D0580,
            0x6D22F0,
            0x6D1518,
            0x9527B4,
            0x16C37D8,
            0xE6CB10,
            0x6D4430,
            0x6FC1A0,
            0x11D0050,
            0x253EF50,
            0x402EE1,
            0x40B0E6,
            0xC93CC0,
            0x92ADD0,
            0x6D167F,
        ]
        for x in points:
            m.hook_add(UC_HOOK_CODE, self.stub, begin=x, end=x)

    def word(self, ptr):
        return u(self.rd(ptr, 4), 0)

    def string(self, ptr):
        return bytes(self.rd(ptr, 128)).split(b"\0")[0].decode("ascii")

    def get(self):
        check(bool(self.tokens), "Missing token")
        return self.tokens.pop(0)

    def stub(self, m, a, size, unused):
        sp = self.r(SP)
        arg = lambda i: self.word(sp + 4 * i)

        def ret(count=0, value=0):
            self.w(AX, value)
            self.w(SP, sp + 4 + 4 * count)
            self.w(IP, arg(0))

        def string_token(data):
            self.wr(INI + 0xB00, data.encode() + b"\0")
            return INI + 0xB00

        if a == 0x6D1070:
            check(not self.tokens, "Previous line has unread tokens")
            check(bool(self.lines), "Read beyond block")
            line = self.lines.pop(0)
            self.done.append(line)
            self.current, *self.tokens = line.replace("=", " ").split()
            self.wr(INI + 0x14, self.current.encode() + b"\0")
            ret()
        elif a == STUB:
            ret(0, arg(1))
        elif a == STUB + 16:
            ret(0, int(self.string(arg(1)).lower() != self.string(arg(2)).lower()))
        elif a == STUB + 32:
            self.wr(arg(3), F(float(self.string(arg(1)))))
            ret(0, 1)
        elif a == 0x6D0580:
            ret(0, arg(1))
        elif a == 0x6D20A0:
            ret(1, string_token(self.get()) if self.tokens else 0)
        elif a == 0x6D22F0:
            label, val = self.get().split(":")
            check(label == self.string(arg(1)), "XYZ label")
            ret(1, string_token(val))
        elif a == 0x6D1518:
            self.reject = self.current
            m.emu_stop()
        elif a == 0x16C37D8:
            check(arg(3) == 76, "Model-condition byte count")
            self.wr(arg(1), bytes([arg(2)]) * arg(3))
            ret(0, arg(1))
        elif a == 0x9527B4:
            mask = self.word(self.r(BP) - 0x18)
            self.conditions.append(int.from_bytes(self.rd(mask, 76), "little"))
        elif a in (0xE6CB10, 0x6D4430):
            self.wr(arg(3), p(int(self.get())))
            ret()
        elif a == 0x6FC1A0:
            check(arg(1) == 0xFC, "Allocation size")
            self.wr(MOD, b"\xab" * 0x100)
            ret(0, MOD)
        elif a == 0x11D0050:
            check(self.r(CX) == MOD, "Wrong base object")
            ret(0, MOD)
        elif a == 0x253EF50:
            self.reg.append((self.r(CX), [arg(i) for i in range(1, 7)]))
            ret(6)
        elif a == 0x402EE1:
            check(self.string(arg(1)) == "AbilityLockSpecialPower", "Wrong module name")
            ret(1, self.r(CX))
        elif a == 0x40B0E6:
            ret()
        elif a == 0xC93CC0:
            check(
                arg(1) == API["generic_activation"]
                and arg(2) == self.z["construct_ability"]
                and arg(3) == arg(4) == 0
                and arg(6) == 1,
                "Bad registration",
            )
            self.reg.append(self.r(CX))
            ret(6)
        elif a == 0x92ADD0:
            self.wr(arg(1), self.matrix)
            self.base_calls += 1
            ret(1)
        elif a == 0x6D167F:
            bp = self.r(BP)
            obj = self.word(bp + 8)
            self.seen.append((obj, bytes(self.rd(obj, 16))))

    def run(self, addr, args=(), cx=0, dx=0, pop=0, lines=(), bad=None):
        self.lines = list(lines)
        self.tokens = []
        self.reject = None
        regs = {SI: 0xA1, DI: 0xA2, BX: 0xA3, BP: 0xA4}
        for k, v in regs.items():
            self.w(k, v)
        self.wr(0, b"\0" * 4)
        self.w(SP, STACK)
        self.wr(STACK, b"".join(p(v) for v in [STOP, *args]))
        self.w(CX, cx)
        self.w(DX, dx)
        self.vm.emu_start(addr, STOP, count=1600000)
        check(self.reject == bad, f"Expected diagnostic {bad}, got {self.reject}")
        if bad is None:
            check(
                self.r(IP) == STOP and self.r(SP) == STACK + 4 + pop * 4,
                f"Stack at {addr:#x}",
            )
            check(
                all(self.r(k) == v for k, v in regs.items()),
                f"Saved registers at {addr:#x}",
            )
            check(not self.lines and not self.tokens, "Incomplete block")
        return self.r(AX)

    def test_scoped(self):
        examples = [
            "WormtongueVenomousWordsDebuff",
            "ANY +INFANTRY +CAVALRY ENEMIES",
            "FX_KhamulOblivionBlast",
            "USER_20",
            "Portrait_Test",
            "Yes",
        ]
        for (key, marker, mode), value in zip(RULES, examples):
            table = {
                0x1F5B8E0: 0x1F5B8C0,
                0x1F3E3B0: 0x1F3E3A0,
                0x250CD8C: 0x250CD3C,
                0x1F1D6A0: 0x1F1D690,
            }[marker]
            lines = [f"{key} = {value}", "End"]
            self.wr(MEM, b"\x5a" * 512)
            self.run(API["parse_single"], [MEM, table], INI, pop=2, lines=lines)
            check(self.rd(MEM, 512) == b"\x5a" * 512, key + " modified the old object")
            self.run(
                API["parse_single"], [MEM, 0x1E45920], INI, pop=2, lines=lines, bad=key
            )
        self.run(
            API["parse_single"],
            [MEM, 0x1F5B8C0],
            INI,
            pop=2,
            lines=[
                "AttributeModifierTargets = Bonus",
                "AttributeModifierFilter = ANY +HERO",
                "TargetFX = FX_Test",
                "RadiusEffect = 121.5",
                "End",
            ],
        )
        check(self.rd(MEM + 0xD4, 4) == F(121.5), "Next field was lost")
        check(self.conditions == [1 << 472], "USER_20 was not set at index 472")
        print("PASS  six fields, six wrong contexts, following native field")

    def test_previous(self):
        for j in range(1, 11):
            self.wr(MEM, f"+STACKABLE_{j}".encode() + b"\0")
            check(self.run(0x250AEEB, [MEM]) == 1, "KindOf extension")
        self.wr(MEM, b"STACKABLE_11\0")
        check(self.run(0x250AEEB, [MEM]) == 0, "KindOf range")
        for table, lines in [
            (
                0x22302F0,
                [
                    "DisplayMovementSpeed = Yes",
                    "DisplayArmor = Yes",
                    "DisplayRechargeTime = No",
                    "DisplayRechageTime = Yes",
                    "DisplayAttackSpeed = Yes",
                ],
            ),
            (
                0x1F1DA50,
                [
                    "UseOnSelfOnly = Yes",
                    "EnableOnModelCondition = USER_20",
                    "DisableOnModelCondition = MOVING",
                ],
            ),
            (0x1EA77F0, ["AttachToObject = Yes"]),
        ]:
            self.run(
                API["parse_single"], [MEM, table], INI, pop=2, lines=[*lines, "End"]
            )
        check(self.conditions[-2:] == [1 << 472, 1 << 61], "Earlier condition readers")
        print("PASS  inherited object, attribute, spawn and STACKABLE readers")

    def test_power(self):
        self.run(self.z["register_ability"], [1, 2, 3, 4, 5, 6], OBJ, pop=6)
        check(self.reg == [(OBJ, [1, 2, 3, 4, 5, 6]), OBJ], "Existing registrations")
        lines = [
            "SpecialPowerTemplate = TestPower",
            "UnpackingVariation = 2",
            "StartAbilityRange = 300",
            "PreparationTime = 1",
            "UnpackTime = 2000",
            "FreezeAfterTriggerDuration = 1000",
            "RadiusEffect = 100",
            "LockDuration = 6000",
            "LockNonSpecialPowerAbilites = Yes",
            "TargetIsInvulnerable = No",
            "TargetFX = FX_Test",
            "AcceptanceFilter = ANY +INFANTRY",
            "AttributeModifierOnTargets = TestEffect",
            "MorphTarget = Yes",
            "MorphTemplate = FarmPig",
            "DamageBreakMorph = Yes",
            "MorphTargetControllable = No",
            "MorphTargetWandering = Yes",
            "WanderingRadius = 50",
            "End",
        ]
        check(
            self.run(self.z["construct_ability"], [INI], lines=lines) == MOD,
            "Data constructor",
        )
        expected = F(100) + p(6000) + p(1) + p(0) + p(1) + p(1) + p(0) + p(1) + F(50)
        check(self.rd(MOD + 0xD8, len(expected)) == expected, "New fields")
        check(self.rd(MOD + 0xFC, 4) == b"\xab" * 4, "Overran allocation")
        self.run(
            self.z["construct_ability"],
            [INI],
            lines=[
                "LockNonSpecialPowerAbilities = Yes",
                "TargetFX =",
                "MorphTemplate =",
                "End",
            ],
        )
        check(
            self.word(MOD + 0xE0) == 1 and self.word(MOD + 0xF8) == 0,
            "Defaults and alias",
        )
        self.run(
            self.z["construct_ability"],
            [INI],
            lines=["TauntRadius = 1", "End"],
            bad="TauntRadius",
        )
        print(
            "PASS  registration chain, constructor, power fields, alias and negative case"
        )

    def test_weapon(self):
        self.wr(MEM, b"\xa5" * 512)
        vals = [
            "AbilityLockNugget",
            "Radius = 25.5",
            "Duration = 60000",
            "LockNonSpecialPowerAbilites = Yes",
            "SpecialObjectFilter = ALL -MordorBalrog ENEMIES",
            "LockFX = FX_CorpseRainExplosionMod",
            "End",
            "AttackRange = 305",
            "End",
        ]
        self.run(self.z["weapon_block"], [MEM, 0x1E8C228], INI, pop=2, lines=vals)
        check(self.seen[-2][1] == F(25.5) + p(60000) + p(1) + p(0), "Nested block")
        check(
            self.rd(MEM, 512) == b"\xa5" * 20 + F(305) + b"\xa5" * 488,
            "Wrong weapon bytes",
        )
        self.run(
            self.z["weapon_block"],
            [MEM, 0x1E8C228],
            INI,
            pop=2,
            lines=[
                "AbilityLockNugget",
                "LockNonSpecialPowerAbilities = Yes",
                "CriticalStrikeOnly = Yes",
                "End",
                "AbilityLockNugget",
                "End",
                "End",
            ],
        )
        check(
            self.seen[-3][1] == p(0) * 2 + p(1) * 2 and self.seen[-2][1] == bytes(16),
            "Repeated nuggets",
        )
        self.run(
            self.z["weapon_block"],
            [MEM, 0x1E8C228],
            INI,
            pop=2,
            lines=["AbilityLockNugget", "Duraton = 9", "End", "End"],
            bad="Duraton",
        )
        print(
            "PASS  inner End, next Weapon field, two consecutive nuggets and typo rejection"
        )

    def test_draw(self):
        def parse(ptr, *lines):
            self.run(
                API["parse_bound"], [ptr, 0x9254B0], INI, pop=2, lines=[*lines, "End"]
            )

        def matrix(*values):
            return struct.pack("<12f", *values)

        def preview(ptr, expected):
            self.wr(OBJ + 4, p(ptr))
            self.wr(MAT - 4, b"\xb0" * 56)
            self.run(self.z["draw_transform"], [MAT], OBJ, pop=1)
            check(
                self.rd(MAT - 4, 56) == b"\xb0" * 4 + expected + b"\xb0" * 4,
                "Matrix mismatch",
            )

        self.wr(MEM, b"\x00" * 0x160)
        self.wr(MEM + 0x154, b"\xff" * 8)
        self.run(self.z["clear_draw"], dx=MEM)
        check(self.rd(MEM + 0x154, 8) == bytes(4) + b"\xff" * 4, "Clear tag")
        self.matrix = matrix(1, 0, 0, 100, 0, 1, 0, 200, 0, 0, 1, 10)
        preview(MEM, self.matrix)
        parse(MEM, "ModelOffset = X:4 Y:-1 Z:5", "BirthFadeAdditive = Yes")
        check(self.rd(MEM + 0x154, 1) == b"\x01", "Adjacent Boolean")
        preview(MEM, matrix(1, 0, 0, 104, 0, 1, 0, 199, 0, 0, 1, 15))
        self.wr(MOD, bytes(self.rd(MEM, 0x160)))
        parse(MOD, "W3DScale = 1.5")
        before = self.word(self.z["pose_count"])
        parse(MOD, "ModelOffset = X:4 Y:-1 Z:5")
        check(
            self.word(self.z["pose_count"]) == before == 2, "Reusing identical record"
        )
        self.matrix = matrix(0, -1, 0, 100, 1, 0, 0, 200, 0, 0, 1, 10)
        preview(MEM, matrix(0, -1, 0, 101, 1, 0, 0, 204, 0, 0, 1, 15))
        for _ in range(3):
            preview(MOD, matrix(0, -1.5, 0, 101.5, 1.5, 0, 0, 206, 0, 0, 1.5, 17.5))
        parse(MOD, "ModelOffset = X:0 Y:0 Z:0", "W3DScale = 0")
        preview(MOD, matrix(0, -1.5, 0, 100, 1.5, 0, 0, 200, 0, 0, 1.5, 10))
        self.wr(MOD + 0x155, b"\xff\xff\xa6")
        preview(MOD, self.matrix)
        check(self.base_calls == 8, "Original transform count")
        print(
            "PASS  model scale and offset, rotation, copy, repeat draw, guard bytes, invalid ID"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("editor", "game", "patched"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    w, g, e = (
        Image(args.editor, EDITOR),
        Image(args.game, GAME),
        Image(args.patched, RESULT),
    )
    z = audit(w, g, e)
    runner = Runner(e, z)
    runner.test_scoped()
    runner.test_previous()
    runner.test_power()
    runner.test_weapon()
    runner.test_draw()
