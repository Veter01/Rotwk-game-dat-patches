# Upgrade transfer on mounted/unmounted replacement

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

An object that switches into a different object template (mount, dismount, or other replacement) can retain its object upgrades. This is separate from changing a weapon set on the same object.

## INI configuration

Add this field inside your existing `ToggleMountedSpecialAbilityUpdate` module:

```ini
Behavior = ToggleMountedSpecialAbilityUpdate ModuleTag_Mount
    SpecialPowerTemplate = SpecialAbilityMount
    MountedTemplate = MyMountedHero
    TransferUpgrades = Yes
End
```

The identifiers here are illustrative; keep your actual special power, template and animation settings. Add the field to the reverse transformation as well if upgrades should survive the round trip. The optional boolean defaults to No.

## Engine implementation

Extend the module's five-field parser table with `TransferUpgrades` (data +0xD6). Initialize it as false. After the destination object has been created, enumerate registered upgrades, test the source object's upgrade mask, and grant missing upgrades to the destination through the normal upgrade grant routine. Already present upgrades are not granted again. Player-wide upgrades do not need to be copied individually.

Reference sites: table reference `0x64F36C`, mount flags at `0x8B1372`, replacement hook `0x8B14E6`. The separate horde-replacement logic runs after the object transfer.

## Test

Give a hero a visible object upgrade, mount, dismount and verify the upgrade remains applied once. Check an object without the flag still uses normal behavior. Set conflicting upgrades intentionally in a test scenario to check interaction with ForbiddenUpgrades.

## Implementation references

`work/engine_upgrade_three/hooks.s` (transfer_mount, transfer_object_upgrades), `test_data.py` (Radagast and his eagle template).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
