# Forced enemy targeting with TauntEnemySpecialPower

**Reference release:** `Ennorath_Test_Build_Repairs.zip`

## Purpose

Provoke enemy troops into attacking the ability caster for a configured duration. May temporarily prevent the affected player's overriding orders.

## INI configuration

Pair the behavior with a valid SpecialPowerModule, SpecialPower and CommandButton. For example, the Boromir test uses:

```ini
Behavior = TauntEnemySpecialPower ModuleTag_HornUpdate
    SpecialPowerTemplate = SpecialAbilityHornOfGondor02
    TauntRadius = 150
    TauntDuration = 5000
    TauntAffects = ALL -DOZER -HERO -STRUCTURE
    TargetsUncontrollable = Yes
    UnpackTime = 1700
    PreparationTime = 1
    WhichSpecialPower = 1
    PersistentPrepTime = 1600
    PackTime = 1666
    AwardXPForTriggering = 0
End
```

This is the corrected test behavior, not a required balance setting for every taunt.

| Field | Meaning |
| --- | --- |
| SpecialPowerTemplate | Existing special-power definition |
| StartAbilityRange | Optional casting range; omit for caster-centered area |
| TauntRadius | Search radius; 1 selects the explicit object target |
| TauntAffects | Object filter; the native hostility check also applies |
| TauntDuration | Duration in milliseconds |
| TargetsUncontrollable | Prevent overriding locked taunt orders |
| TriggerFX / TauntFX | FX on caster / affected target |
| AttributeModifierSelf / AttributeModifierTargets | Optional modifier lists |
| AttributeModifierSelfRequiredTargets | Only apply self modifier if a target was affected |
| UnpackingVariation / UnpackTime / PreparationTime / FreezeAfterTriggerDuration | Native ability timing/animation fields |

Preserve any required model conditions and animation parameters from the replaced ability. If the action is purely self-centered, do not set StartAbilityRange; match the button's target options to the intended ability.

## Engine implementation

Register a special-power update derived from native LevelGrantSpecialPower machinery, extending its field table, constructors and vtables. Resolve enemy units and normalize battalion members to the horde. Store unit/caster IDs, expiration frame and player-lock state; renew the forced attack when necessary, reject overriding player orders when locked, and drop dead/expired targets. Deduplicate recipients per cast and clear runtime state on a new match. Relevant sites: registration `0x65B447`, target dispatch `0x8C70A3`, tick `0x62E4E8`, reset `0x62D232`, order gate `0x66A7EC`.

## Test

Try single-target and area taunts on enemies, allies, heroes excluded by the filter, and hordes. Attempt to issue a move order while locked; check release at expiration or caster death. Test modifiers, horn animation, repeated/overlapping casts and multiplayer synchronization. Save/load behavior needs separate live validation.

## Implementation references

`work/engine_upgrade_three/taunt.c`, `hooks.s`, `test_data.py`; `work/test_build_repairs/build.py` repairs the test horn animation/fields. The runtime has a bounded target table (8192 entries).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
