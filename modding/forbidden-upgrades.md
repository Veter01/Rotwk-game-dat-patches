# Mutually exclusive upgrades

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Prevent a player or object from acquiring incompatible upgrades, for example choosing only one faction specialization or economic strategy.

## INI configuration

Add fields to an existing Upgrade definition:

```ini
Upgrade Upgrade_MySpecialization
    Type = PLAYER
    ForbiddenUpgrades = Upgrade_HobbitFriends Upgrade_RohanAllies
    ForbiddenUpgradeAny = Yes
End
```

Use the actual defined upgrade names. Yes blocks acquisition when **any** listed upgrade is present. No blocks acquisition only when **all** listed upgrades are present. Set the boolean explicitly to make intent clear. For two mutually exclusive upgrades, configure each to forbid the other; one-sided rules are directional.

## Engine implementation

Extend the upgrade field table with the list parser and boolean. Resolve upgrade name keys via the upgrade registry. Check eligibility on purchase (including queued conflicting PLAYER upgrades), object acceptance, object grant and player grant paths rather than only graying out the UI.

Parser references: `0x66F108`, `0x66FD7C` and `0x66FD94`. Eligibility hooks: `0x66F492`, `0x694937`, `0x69388B`, `0x6AEE22`. Retain native checks for affordability and other requirements. This feature blocks acquisition; it is not a general removal or refund system for already acquired upgrades.

## Test

Queue A and immediately attempt B, then reverse the order. Test one and both entries in an all-conflicts list. Test both a player upgrade and an object upgrade; unrelated upgrades must remain purchasable.

## Implementation references

`work/engine_upgrade_three/hooks.s` (parse_forbidden_upgrades, upgrade_is_forbidden), `test_data.py` (Grand Harvest, Iron Ore and Defiance).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
