# Preserve Gondor fortress base income with Grand Harvest

**Reference release:** `Ennorath_Test_Build_Repairs.zip`

## Problem

A demonstration of the new upgrade-triggered AutoDepositUpdate accidentally replaced the fortress's standard income with a gated module, so it produced nothing until Grand Harvest.

## Fix

In `data/ini/object/goodfaction/structures/men/fortress.ini`, restore the original AutoDepositUpdate AutoDepositModuleTag from the known-good game data exactly. Keep its DepositTiming and DepositAmount unchanged.

If testing the new conditional income feature, add a second, uniquely named module:

```ini
Behavior = AutoDepositUpdate ModuleTag_EngineTestHarvestDeposit
    DepositTiming = 2000
    DepositAmount = 300
    StartsActive = No
    TriggeredBy = Upgrade_MarketplaceUpgradeGrandHarvest
End
```

The second module is a test bonus, not a proposed production balance. For a real balance release use the intended Grand Harvest parameters or omit the demonstration. See [Upgrade-triggered income](../modding/upgrade-triggered-auto-deposit.md).

## Test

Start a fresh game without Grand Harvest and watch income from the fortress alone. Buy the upgrade and verify the optional bonus appears without disabling normal income. Check normal and captured structures and a game without the experimental flag.

## Implementation references

`work/test_build_repairs/build.py` (fortress and normal_deposit). Original income restored from the stock archive used by that repair.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
