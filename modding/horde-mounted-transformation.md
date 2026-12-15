# Horde replacement with ToggleMountedSpecialAbilityUpdate

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Allow a whole battalion to use a mounted-template transformation, such as a peasant horde becoming a trained soldier horde. The source and destination may have different member templates.

## Configuration

Place the existing transformation module on the horde, not on every soldier. Set MountedTemplate to the destination horde and use a command button referencing the same SpecialPowerTemplate. If an upgrade should survive, set `TransferUpgrades = Yes` as described in [Upgrade transfer](mounted-upgrade-transfer.md).

```ini
Behavior = ToggleMountedSpecialAbilityUpdate ModuleTag_TransformHorde
    SpecialPowerTemplate = SpecialAbilityTransformHorde
    MountedTemplate = MyReplacementHorde
    TransferUpgrades = Yes
End
```

Use defined object and special-power IDs. Keep the starter SpecialPowerModule, CommandSet, prerequisites, and required animation conditions aligned.

## Engine implementation

The replacement hook at `0x8B14E6` calls the horde-copy routine after optional object-upgrade transfer. Reuse the horde replacement helper rather than treating a Horde as a single soldier; preserve the native replacement lifecycle. Handle damaged battalions and different member counts during testing.

The Ennorath demo used Rohan horde transformations (Verräter, swordsmen, axemen and spearmen). A later test exposed peasants through the `RohanBauernHordeCommandSet` with a level-2 gate. Temporary passive-XP test grants on those hordes were subsequently removed; they should not be assumed to be permanent gameplay defaults.

## Test

Transform a full battalion, then a depleted battalion. Check ownership, rank, surviving members, command set, upgrades, creation/destruction and command-point accounting. Repeat in both directions if the transformation is reversible.

## Implementation references

`sage_patch.patches.upgrades.replacement_transfer._horde`; `work/engine_upgrade_three/build.py` and `test_data.py`; later demo corrections in `work/test_build_repairs/build.py`.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
