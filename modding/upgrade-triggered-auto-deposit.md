# Upgrade-triggered automatic resource income

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Make an AutoDepositUpdate produce resources only after a specified upgrade has been obtained.

## INI configuration

```ini
Behavior = AutoDepositUpdate ModuleTag_BonusIncome
    DepositTiming = 2000
    DepositAmount = 300
    StartsActive = No
    TriggeredBy = Upgrade_MarketplaceUpgradeGrandHarvest
End
```

DepositTiming is in milliseconds. Use a valid PLAYER or OBJECT upgrade. An optional InitialCaptureBonus is also subject to the gate. StartsActive defaults to Yes, preserving ordinary deposits when no new fields are used. With StartsActive = No and no trigger, the module remains inactive. The trigger is one upgrade, not a list.

For a fortress with normal income plus an upgrade bonus, retain the original AutoDepositUpdate unchanged and add a separate bonus module with a unique tag. Do not replace the ordinary income module by the gated one.

## Engine implementation

Extend the module's data allocation to 0x28 bytes and append the boolean and upgrade pointer at offsets 0x22 and 0x24. Check activation on both regular deposits and capture bonuses. Use the owner's upgrade state for PLAYER upgrades and the structure's own mask for OBJECT upgrades; on capture use the new owner.

Reference sites: field table `0x653F15`, initialization `0x653EFB`, payout gate `0x89DBA1`, capture gate `0x89DA59`.

## Test

Build without the upgrade, wait several intervals, then purchase it. Check the bonus begins while normal income continues. Capture a structure with and without the trigger and verify the receiving player.

## Implementation references

`work/engine_upgrade_three/hooks.s` (deposit_is_active), `test_data.py`, and the default-income correction in `work/test_build_repairs/build.py`. The 300-resource deposit every two seconds is a test value.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
