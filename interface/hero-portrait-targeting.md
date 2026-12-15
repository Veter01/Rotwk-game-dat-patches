# Cast allied-object abilities on hero portraits

**Reference release:** `Ennorath_Hero_Portrait_Star_Cursor.zip`

## Purpose

Target eligible heroes via the small lower-panel hero portraits, without locating them on the battlefield. Hover previews the target; only a deliberate left click executes the ability.

## Player workflow

Select a caster, activate an ability that requires an allied object target, hover an eligible hero's small portrait and observe the targeting-star cursor. Left-click to cast. An invalid target must not consume the ability or replace the caster selection. Good-faction targeting uses the native Defector/prophecy-style star, evil factions use the native EvilAbilityObj cursor.

## Native integration

Resolve the hovered portrait slot from the current hero-bar tooltip object, find its live object by ID and validate its drawable. Accept only actual hero objects, not arbitrary panel entries. Check the selected command is an allied-object special power (including spellbook and command-center variants). Use the native command translator in evaluate-only mode; the accepted result must be SPECIAL_POWER_AT_OBJECT (0x412), not a ground-target fallback. On click, execute through the native translator only after successful validation. Preserve the normal portrait click path when no targeting mode is active.

Hook portrait click at `0x92DBD1`, post-APT hit testing at `0x624F8B`, and invalid-command hint handling at `0x81EBE9`. Restore the prior cursor when hovering ends.

## Test

Hover without clicking (no resources/cooldown spent), click a valid ally, click an invalid/dead hero, cancel, then select a hero normally. Test both faction cursor styles, scrolling or updated bar slots, and targeting on the map.

## Implementation references

`work/hero_portrait_cast/portrait_cast.c`, hook.s, build_patch.py and verify_patch.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
