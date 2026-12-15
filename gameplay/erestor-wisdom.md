# Erestor’s Wisdom: farm production and targeted building upgrades

**Reference release:** `Ennorath_Erestor_Wisdom_Fix.zip`

## Purpose

Make Erestor's Wisdom reliably improve the selected Imladris building. Reduce the farm resource bonus from 50% to 30%, and repair automatic Additional Armament on a Lindon Tower and upgrading the Imladris Forge to level 3.

## INI changes

In `data/ini/includes/attributemodifier.inc`, edit ModifierList ErestorWisdomFarmModifier:

```ini
Modifier = RESOURCE_PRODUCTION 130%
Duration = 0
```

Use RESOURCE_PRODUCTION rather than PRODUCTION, which is not the correct resource-income modifier. The dual fields above replace the existing 150% and timed values; retain other modifier configuration.

In `data/ini/object/goodfaction/structures/imladris/imladrisfarm.ini`, change the relevant AttributeModifierUpgrade (ModuleTag_ErestorWisdomFarmBonus) to trigger on Upgrade_ErestorWisdomFarmDone with Permanent = Yes, removing the former conflicting marker. The farm's effect persists on that building.

In the spellbook behavior `PlayerHealSpecialPower ModuleTag_ErestorWisdom` (data/ini/object/system/includes/systemgood.inc), remove the old radius/filter/heal fields that attempted to treat a specific building as an area heal. The dedicated object-target handler now performs the upgrade.

## Native handler

Hook 0x8CC594 to intercept the Erestor target path. Verify the special power and selected building's native template/owner, then grant the appropriate permanent token or building upgrade / next native rank. Retain the stock path for unrelated special powers. The farm receives its permanent done upgrade (or refreshes its existing modifier); LindonTower receives Upgrade_LindonReinforcement. ImladrisBarracks, ElvenGreenPasture and EregionForge advance one valid rank per application (rank 1 to 2 or 2 to 3), using their own experience-level IDs. A rank-2 forge therefore advances to rank 3. The handler also validates ownership and the active special-power definition SpellBookErestorWisdom.

Update both CONTROLBAR:ToolTipErestorWisdom and WIKI:Ennorath.Spells.Imladris.Erestor.Body in Russian and English localization from 50% to 30%.

## Test

Measure farm income over several production intervals before and after the spell. Expect +30%, not +50%; repeated casts must not stack unwanted copies. Cast on Lindon Tower and Forge at different starting levels and verify the real upgrade and appearance. Check an ineligible target and another PlayerHealSpecialPower.

## Implementation references

`work/erestor_wisdom_repair/wisdom.c`, target.s, build.py and verify.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
