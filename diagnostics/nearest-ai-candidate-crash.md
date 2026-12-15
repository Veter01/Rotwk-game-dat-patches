# Guard nearest-AI candidate lookup against missing interfaces

**Reference release:** `TestNEWFITCH_Tunnels_and_Wiki_Fix.zip`

## Problem

A nearest-candidate scan may encounter scenery, buildings or other objects without an AIUpdate or the AI interface expected by the native loop. Dereferencing either without testing it can cause an access violation.

## Engine repair

At the reference site 0x9A1D65, the original code reads object +0x260 and calls a virtual function at vtable +0x174. Route this through the following guarded sequence (32-bit x86; adapt the native addresses to the target build):

```asm
mov ecx, [edi+0x260]
test ecx, ecx
jz skip_candidate
mov eax, [ecx]
call DWORD PTR [eax+0x174]
test eax, eax
jz skip_candidate
jmp continue_candidate
```

In this branch, skip_candidate is 0x9A1DD7 and continue_candidate is 0x9A1D73. Reproduce the correct original register/stack contract and disassemble the result. The fix skips only unsuitable candidates, not the entire AI scan.

## Test

Run the AI scan around a mixed group of non-AI structures, mobile troops and objects with missing interfaces. Check that null candidates are skipped, valid units are still discovered, and the original dump path no longer crashes. A separate live replay or match reproducing the crash is recommended.

## Implementation references

`work/testnewfitch_followup/hooks.s` (nearest_ai_candidate), build.py and verify.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
