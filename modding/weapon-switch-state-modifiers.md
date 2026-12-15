# Weapon switch modifiers applied only to the active weapon mode

**Reference release:** `Ennorath_Weapon_Switch_and_Paid_Cooldown_Test.zip`

## Purpose

A weapon-toggle bonus must reflect the current selected weapon mode, not apply by default or stack every time a toggle occurs. The model is similar to a stance or formation change.

## Configuration

Use the existing weapon-switch behavior and its ToggleOnAttributeModifier / corresponding off-mode configuration. Give each mode an appropriate modifier and ensure its duration and category have the intended semantics. Do not apply the same bonus separately via a permanent creation upgrade.

A concrete example used by Gunbatar is `ToggleOnAttributeModifier = GunbatarBowDefense`. Keep his weapon damage definitions independent of the stance modifier. See [Gunbatar damage](../gameplay/gunbatar-damage-fix.md).

## Engine implementation

Repair the state-change branch at `0x8C85BC` in the weapon-toggle modifier path. Interpret the actual new toggle state, remove/reset the inappropriate mode modifier and apply the correct one with the native modifier machinery rather than granting an unconditional stat bonus at initialization. The outgoing/incoming fields are exchanged between mode-on and mode-off (module data +0x94 / +0x98); duration zero uses the native indefinite modifier lifetime, as for a stance.

Do not confuse this with ToggleMountedSpecialAbilityUpdate, which creates a replacement object. On a replacement, test fresh modifier state and preserved upgrades independently.

## Test

Recruit a unit in its default mode and record actual damage and armor. Switch to the alternate weapon, attack, switch back twice, and compare the stats. Look for accumulated bonuses and stale FX. Test heroes and battalions, grouped commands, tooltips versus damage inflicted, and form changes.

## Implementation references

`work/weapon_switch_paid_cooldown/hooks.s` (switch_weapon_modifier), `build.py`, `verify.py`. The first test was hero-oriented; verify individual unit command sets and modes before claiming every horde is covered.

## Reference implementation excerpt

The actual mode-switch hook and its modifier replacement helper. The native remove_modifier, apply_modifier and string_empty symbols must be resolved from the target engine before linking.

```asm
switch_weapon_modifier:
    mov eax, [ebp-0x34]
    or eax, [ebp-0x30]
    or eax, [ebp-0x2c]
    or eax, [ebp-0x28]
    jz 0x8c87c5
    cmp byte ptr [ebp-2], 0
    je .Lweapon_off
    lea eax, [ebx+0x98]
    lea esi, [ebx+0x94]
    call replace_modifier
    jmp 0x8c862e
.Lweapon_off:
    lea eax, [ebx+0x94]
    lea esi, [ebx+0x98]
    call replace_modifier
    jmp 0x8c875e

# EAX and ESI are the outgoing and incoming INI fields. The zero duration
# uses the engine's indefinite modifier lifetime, as for a stance.
replace_modifier:
    push eax
    mov ecx, eax
    call string_empty
    pop edx
    test al, al
    jnz .Lapply_incoming
    push edx
    mov ecx, edi
    call remove_modifier
.Lapply_incoming:
    mov ecx, esi
    call string_empty
    test al, al
    jnz .Lweapon_done
    push 0
    push esi
    mov ecx, edi
    call apply_modifier
.Lweapon_done:
    ret
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
