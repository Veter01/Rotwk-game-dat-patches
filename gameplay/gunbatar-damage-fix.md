# Gunbatar weapon-switch damage correction

**Reference release:** `Ennorath_Gunbatar_Damage_Fix.zip`

## Problem

The hero Gunbatar reused WeaponSwitchLorganModifier for his bow mode. That modifier included DAMAGE_MULT 1500%, unintentionally inflating both damage calculations.

## Data fix

Open `data/ini/attributemodifier.ini`. Duplicate the existing WeaponSwitchLorganModifier block as GunbatarBowDefense, omitting only the line `Modifier = DAMAGE_MULT 1500%`. Preserve the other fields; the resulting stat modifier is `Modifier = ARMOR 20%`. Leave the original modifier untouched for its intended user.

In `data/ini/object/evilfaction/units/harad/Ganbatar.ini`, replace:

```ini
ToggleOnAttributeModifier = WeaponSwitchLorganModifier
```

with:

```ini
ToggleOnAttributeModifier = GunbatarBowDefense
```

Do not alter GanbatarSword (250 base damage) or GanbatarBowWarhead (230 base damage) to compensate for the erroneous multiplier.

## Test

Check default and bow damage, switch repeatedly, compare target damage with display values and check that original users of WeaponSwitchLorganModifier remain unchanged. The static audit calculated 4125/3795 with the erroneous 15x modifier and aggressive stance, versus 275/253 after its removal; actual hits still depend on armor and other game modifiers.

## Implementation references

`work/gunbatar_damage/build.py`; a later general weapon-switch state patch is documented in [Weapon switch modifiers](../modding/weapon-switch-state-modifiers.md).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
