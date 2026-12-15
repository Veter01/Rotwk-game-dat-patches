# Boromir Horn of Gondor animation repair

**Reference release:** `Ennorath_Test_Build_Repairs.zip`

## Repair

The initial TauntEnemySpecialPower Horn demonstration had incomplete native special-power animation timing. In data/ini/object/goodfaction/units/gondor/gondorboromir.ini, preserve the horn SpecialPowerTemplate and add the corrected original-style values:

```ini
WhichSpecialPower = 1
PersistentPrepTime = 1600
PackTime = 1666
AwardXPForTriggering = 0
```

Use these with the demonstrated UnpackTime = 1700 and PreparationTime = 1. The accompanying native taunt repair restores the relevant inherited handlers and parser fields; do not expect an INI-only addition to repair an incompatible engine build.

## Test

Cast Boromir's Horn while stationary and after moving; inspect the horn animation, action duration, cooldown and resulting taunt.

## Implementation references

`work/test_build_repairs/build.py` and hooks.s. The test uses the new TauntEnemySpecialPower module; preserve the intended final gameplay settings in your production build.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
