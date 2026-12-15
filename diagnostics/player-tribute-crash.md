# Fix crash when updating hidden player rows

**Reference release:** `TestNEWFITCH_Crash_Fix.zip`

## Problem

When the Players dialog updates a hidden tribute row, an invalid APT opcode tries to resolve a constant-pool entry that is not available in the function's context. This can crash the game when the row is hidden.

## Exact repair for the provided build

The broken movie is apt/playertribute.big, internal PlayerTribute.apt. In the UpdateTributeRow function, the hidden-row branch should set _y to -8. It encoded a PushValueOfVar with operand 248 (0xF8) instead of PushByte with the same signed-byte operand.

The unique surrounding byte signature is:

```text
70 A1 00 00 2C EE 00 00 AE F8 4F 76 3E 9B
```

At the instruction starting eight bytes into that pattern, replace the EA_PUSHVALUEOFVAR opcode with EA_PUSHBYTE. Keep the operand 0xF8 and every other byte unchanged. Use symbolic opcode constants from the APT assembler; do not guess an opcode number. Verify the signature occurs exactly once and only in the intended PlayerTribute.apt member.

In XML/disassembly the change is pushvalue val="248" -> pushbyte val="248". The surrounding pushstring "_y" and setmember must be preserved. In the reference archive the repair alters just one byte and no game.dat bytes.

## Test

Decompile after the change and confirm the hidden branch assigns _y = -8 rather than looking up a constant. Start a room with fewer than eight players, open Players and Distribution, switch tabs and hide/update rows repeatedly. Compare ordinary tribute functionality and unused rows.

## Implementation references

`work/testnewfitch_crash/repair.py`, inspect_memory.py and verify_opcode.py; original input upload/TestNEWFITCH.zip. This is a specific observed crash fix, not a claim that every crash in the game shares the same cause.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
