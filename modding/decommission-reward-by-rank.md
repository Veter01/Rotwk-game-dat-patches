# Rank-based decommission rewards

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Set the resource refund when a unit is sold/decommissioned according to its experience rank, without changing its purchase price, health, kill experience, or power-point award.

## INI configuration

In the effective experience-level file (Ennorath uses `data/ini/includes/experiencelevels.inc`), add the following field to an existing `ExperienceLevel` block:

```ini
DecommissionAwardMul = 1.1
```

A factor of 1.1 means 110% of the normal decommission refund, not 110% of the full recruitment cost. The default is 1.0; 0 makes the refund zero. Negative values are clamped to zero. The result is truncated to whole resources.

For example, set the factor to 1.0 on rank 1, 1.1 on rank 2, and 1.2 on rank 3. Preserve the level's TargetNames, RequiredExperience, ExperienceAward, Rank, and other fields. This does not require changing any CommandButton.

## Engine implementation

Extend the experience-level parser's rank sidecar from 0x14 to 0x18 bytes, initializing the added float at offset 0x14 to 1.0. Parse the new field into that sidecar. Wrap the native payout calculation with a lookup of the sold object's current level and multiply the original payout by the factor. Saturate at the maximum signed 32-bit value. Do not apply it to unrelated money awards.

Reference native sites: field table references at `0x68A9FA` and `0x68AA52`; sidecar initialization at `0x1270A09`; payout call at `0x883B95`.

## Test

Sell identical units at ranks 1 and 2, with a known base refund of 100 resources. Expect 100 and 110 respectively. Remove the new field and check stock behavior. Check zero refunds and units without a rank sidecar.

## Implementation references

`work/engine_upgrade_three/build.py`, `hooks.s` (decommission_payout), and `verify.py`. The test archive sets factors 1 through 5 for MenTroopsLevel1–5; these are demonstration values, not recommended balance defaults.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
