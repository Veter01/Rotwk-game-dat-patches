# Rank-based critical strikes and critical-only weapon nuggets

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Add a deterministic chance for an attacker to trigger additional weapon effects based on its experience rank. The engine spelling is `CriticalStrikeBehaviour` (British spelling).

## INI configuration

Place a behavior on the attacking object:

```ini
Behavior = CriticalStrikeBehaviour ModuleTag_Critical
    StartsActive = Yes
    Level:1 = Chance:10%
    Level:2 = Chance:20%
    Level:3 = Chance:30%
    Level:4 = Chance:40%
    Level:5 = Chance:50%
End
```

Configure every rank that should have a chance. The parser registers Level:1 through Level:255; an omitted rank has no chance. Use a percentage between 0 and 100.

Optional activation fields:

| Field | Purpose |
| --- | --- |
| StartsActive | Active without a trigger when Yes |
| TriggeredBy | Upgrade list required for activation |
| RequiresAllTriggers | Use all rather than any trigger |
| ConflictsWith | Upgrades that suppress activation |
| RequiresAllConflictingTriggers | Require all conflicts to suppress |
| TriggerFX | FX played by the attacker on a critical roll |
| SetModelCondition | Optional temporary model condition |
| SetModelConditionTime | Time in seconds for the temporary condition |

For a configured model condition, the document syntax is `SetModelCondition = ModelConditionState: SPECIAL_POWER_1`, for example with `SetModelConditionTime = 2.1`. Only use conditions and FX appropriate to the attacker.

Mark a supplemental nugget in the weapon as critical-only:

```ini
DamageNugget
    Damage = 100
    Radius = 0
    DelayTime = 0
    DamageType = HERO
    DamageFXType = SWORD_SLASH
    DeathType = NORMAL
    CriticalStrikeOnly = Yes
End
```

Keep a normal DamageNugget for ordinary hits. This adds an extra effect; it does not multiply all damage automatically. CriticalStrikeOnly is a common nugget field rather than a Weapon-level field. The design includes damage, attribute modifier, weapon OCL, DOT, meta-impact, money-steal, emotion, paralyze, Lua event and projectile nuggets. Verify each specific weapon type in-game.

## Engine implementation

Register the behavior and rank fields. Resolve the attacking object's behavior, or its horde parent's behavior, and use the owning rank and upgrade state. Roll once per weapon-fire event using the synchronized game RNG. Store the result in that shot's stack frame so all critical-only nuggets share one result. Preserve ordinary nuggets and normal native dispatch. Common nugget table reference: `0x90D6F0`; fire hooks at `0x6CCDAB`, `0x6CCECC`, `0x6CCDCA`. The common nugget flag is initialized to zero at `0x90D97B`.

## Test

Use a zero-percent rank, a 100-percent rank and two critical-only nuggets on one weapon. Check that normal damage happens in both cases and supplemental effects occur together only on a critical attack. Verify at rank 12, in a horde and after transforming. Ensure a visual FX does not unintentionally tint the hero.

## Implementation references

`work/engine_upgrade_three/hooks.s` (roll_critical_attack, critical loops); `verify.py` checks rank 12 and both nugget loops. A later test repair removes FX_BlackRiderMorgulBlade from Faramir (the reported red tint).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
