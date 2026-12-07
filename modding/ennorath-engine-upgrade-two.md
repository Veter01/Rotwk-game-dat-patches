# ROTWK Ennorath Engine Upgrade Two

This guide documents the seven changes from `ENGINE_UPGRADE_TWO_Fatalist(1).docx` in the Ennorath engine test build. It explains the changes in `game.dat`, shows how to configure them in INI, and provides a skirmish test checklist.

## Set up the test build

1. Back up `game.dat` and `____enrth_data.big` in your Ennorath installation.
2. Extract those two files from `ROTWK_Ennorath_Engine_Test.zip` and install them together in the locations used by that installation. The executable contains the new parsers and game logic. The BIG archive contains the test configurations.
3. If you are adapting the changes to another Ennorath data build, merge the relevant INI edits into its existing definitions. Keep the internal BIG paths and the existing object, experience level, and module names.
4. Start a fresh skirmish for the tests below. Record the base damage, resources, or experience before applying a modifier so you can compare the same setup across runs.

## 1. Group units on the hero bar

Append one token from `STACKABLE_1` through `STACKABLE_10` to a unit's existing `KindOf` line. Units with the same group number share a hero-bar slot with a count. Give different groups different numbers to get separate slots.

| Group | Object definitions in the test build |
| --- | --- |
| `STACKABLE_1` | `LothlorienSngerinnen` and `LothlorienSngerinnen1`. `LothlorienSngerinnen2` inherits the group from `LothlorienSngerinnen1`. |
| `STACKABLE_2` | `AngmarThrallMaster` and `RhudaurWarlord`. |

The patched `KindOf` parser stores the group number on the object template. The hero-bar code uses it when admitting units and grouping and counting portraits. Use one group per object because the template stores a single group number.

## 2. Apply the general damage multiplier to magic

Use an unfiltered `DAMAGE_MULT` in the caster's stance or another active `ModifierList`.

```ini
Modifier = DAMAGE_MULT 125%
```

In the original damage path, a hit with type `MAGIC` looked up the magic-specific damage multiplier and skipped the general multiplier. The patched path queries `DAMAGE_MULT` with the hit's damage type and also applies the existing magic-specific multiplier to `MAGIC` hits. The factors multiply. For example, 100 damage with a general factor of 1.25 and a magic-specific factor of 1.20 becomes 150 before any other damage adjustments.

To check a hero stance, use a spell with a `DamageNugget` set to `DamageType = MAGIC`. Cast on the same target with and without the stance and compare the health lost.

## 3. Set a separate fortress decommission value

Add `DecommissionValue` to the object sold or disbanded through the fortress. The test data sets these fields on `GondorFighter`.

```ini
BountyValue = 10
DecommissionValue = 40
```

The test also sets `DecommissionValue = 40` on `GondorFighterHorde`. Set the override on the horde template if the command sells the horde.

The fortress decommission routine checks the new field for a nonnegative value and falls back to the original `BountyValue` lookup when the field is omitted. An explicit `0` gives a zero value. The kill path uses `BountyValue`, with the optional experience-level multiplier described below.

## 4. Filter damage multipliers by damage type

List the damage types after the percentage, using the same space-separated syntax as a typed `ARMOR` modifier.

```ini
Modifier = DAMAGE_MULT 50% FLAME POISON FROST
```

The damage path passes the hit's actual type to the modifier lookup. With the line above, `FLAME`, `POISON`, and `FROST` hits deal half damage. A `MAGIC` hit is outside this filter. Append `MAGIC` when you want the same multiplier to affect it. Use `150%` for a 50% increase. Omit the list of types for a modifier that affects all types supported by this damage path.

The test modifier `EnnorathTestStackableArmor` adds `HERO` to the filter alongside `FLAME POISON FROST`. Use the unfiltered example from section 2 to test the general magic fix.

## 5. Configure fractional XP, Palantir rewards, and kill bounty

Edit `data/ini/includes/experiencelevels.inc`. The test build uses these values in the existing `MenTroopsLevel2` definition.

```ini
RequiredExperience = 14.5
ExperienceAward = 4.5
SkillPointsAward = 0.75
BountyAwardMul = 1.1
```

| Field | Effect |
| --- | --- |
| `RequiredExperience` | The XP threshold for reaching the level. It accepts a fraction. |
| `ExperienceAward` | Unit XP awarded when a unit at this level is killed. It accepts a fraction. |
| `SkillPointsAward` | Optional player SkillPoints reward for Palantir progression. Omit it to use `ExperienceAward` for the Palantir reward as well. |
| `BountyAwardMul` | Optional multiplier on the killed unit's `BountyValue`, using its current experience level. `1.1` is a 10% increase. Omit it for the original bounty calculation. |

Use a decimal point in INI examples. The patched parser also normalizes a comma in a plain decimal token such as `14,5`. The engine keeps fractional values for the threshold and XP award, and reads the Palantir reward and bounty multiplier separately from the level definition. Whole-resource bounty payouts are rounded. For a base bounty of 10 and a multiplier of 1.1, the scaled bounty is 11.

The test build also sets `ExperienceAward = 3.5`, `SkillPointsAward = 0.5`, and `BountyAwardMul = 1.1` on `MenTroopsLevel1`. It keeps that level's existing `RequiredExperience` macro.

## 6. Apply a modifier when a weapon toggle activates

Set `ToggleOnAttributeModifier` in the existing `WeaponChangeSpecialPowerModule`. This is the Beregond configuration in the test archive.

```ini
Behavior = WeaponChangeSpecialPowerModule THING
    SpecialPowerTemplate = SpecialAbilityBerserkerLightTorch
    FlagsUsedForToggle = WEAPONSET_TOGGLE_1
    ToggleOnAttributeModifier = EnnorathTestStackableArmor
End
```

The patch lets a configured modifier apply even when the toggle has no positive sleep value. In that case the modifier uses the `Duration` from its `ModifierList`. A positive duration override is passed through to the engine. The same timing fix applies to a configured `ToggleOffAttributeModifier`.

## 7. Allow multiple instances of the same modifier

Set `IsStackable = Yes` and `MaxStacks` in `data/ini/includes/attributemodifier.inc`. This is the full modifier referenced by Beregond in the test archive.

```ini
ModifierList EnnorathTestStackableArmor
    Category = BUFF
    Modifier = ARMOR 25%
    Modifier = DAMAGE_MULT 50% HERO FLAME POISON FROST
    FX = FX_GenericBuffPersistent20
    Duration = 30000
    IsStackable = Yes
    MaxStacks = 3
End
```

The defaults are `IsStackable = No` and `MaxStacks = 1`. When stacking is enabled and the cap is above one, the patch counts active instances of that same `ModifierList` on the target. An application below the cap adds a separate instance. An application at the cap is ignored without refreshing the existing instances. When an instance expires, another application can take its place. The normal engine rules for combining each attribute still apply.

## INI files changed in the test BIG

| Archive member | Test change |
| --- | --- |
| `data/ini/includes/attributemodifier.inc` | Adds `EnnorathTestStackableArmor` with typed damage and three stacks. |
| `data/ini/includes/experiencelevels.inc` | Sets distinct fractional XP and Palantir rewards on `MenTroopsLevel1` and `MenTroopsLevel2`. |
| `data/ini/object/goodfaction/units/lothlorien/lothloriensngerinnen.ini` | Configures hero-bar group 1. |
| `data/ini/object/evilfaction/units/angmar/angmarthrallmaster.ini` | Adds the Angmar Thrall Master to hero-bar group 2. |
| `data/ini/object/evilfaction/units/angmar/new/rhudaurwarlord.ini` | Adds the Rhudaur Warlord to hero-bar group 2. |
| `data/ini/object/goodfaction/units/men/gondorfighter.ini` | Sets the unit's kill bounty and decommission override. |
| `data/ini/object/goodfaction/hordes/men/menhordes.ini` | Sets the horde's decommission override. |
| `data/ini/object/goodfaction/units/gondor/gondorberegond.ini` | Points the weapon toggle to the test modifier. |

## Engine changes for maintainers

These are virtual addresses in the Ennorath build identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section. The image size went from `0x00E70000` to `0x00E73000`. Locate the corresponding routines before porting the changes to another executable build.

| Change | Entry point or call site | Patched handling |
| --- | --- | --- |
| Hero-bar groups | `0x00656289`, `0x006562D5`, `0x0092D36F`, `0x0092D662` | Parses and stores the group and uses it in the hero-bar slot and count paths. |
| Magic and typed damage | `0x0090E48E`, `0x0080528A` | Passes the damage type to `DAMAGE_MULT` and retains the separate magic-specific lookup. |
| Decommission and kill bounty | `0x00883B95`, `0x006AC0AA` | Reads the sell override on the fortress path and the optional rank multiplier on the kill path. |
| Unit XP and Palantir rewards | `0x006954B5`, `0x006AB07A` | Reads the fractional XP award and supplies the separate Palantir award to the player reward routine. |
| Weapon toggles | `0x008C85E5`, `0x008C8620`, `0x008C8715`, `0x008C8750` | Applies the configured modifier and lets the list supply its own duration where appropriate. |
| Repeated modifiers | `0x00805BB3` | Checks active instances of the same list before allowing another one. |

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).

## In-game test checklist

The executable hooks and the eight changed BIG members were checked against the original Ennorath build. Isolated x86 emulation covered damage routing and type filters, group parsing, decommission fallback, bounty scaling, decimal parsing, reward routing, toggle duration, and stack-cap handling. The full in-game checks below remain to be run.

| Test | Expected result |
| --- | --- |
| Spawn two units with the same `STACKABLE_*` group and one with a different group for the same player. Remove one of the first two. | One portrait shows a count of two for the first group, then drops to one. The second group has a separate slot. |
| Cast a `MAGIC` spell on identical targets with and without unfiltered `DAMAGE_MULT 125%`. | The modified cast gets a 1.25 multiplier. An existing magic-specific bonus also applies. |
| Use `DAMAGE_MULT 50% FLAME POISON FROST` and compare a `FLAME` hit with a `SLASH` hit against the same target. | The modifier halves the flame hit and leaves the slash hit at its baseline. |
| Sell a configured unit through the fortress and kill another copy under controlled conditions. Repeat the sale with the override removed. | The sale uses the override when present and falls back to the base bounty when omitted. The kill bounty follows the unit's bounty and experience-level multiplier. |
| Use a 14.5 XP threshold and kill a level-two test unit with a known reward. Repeat with `SkillPointsAward` omitted. | The unit crosses the level threshold at 14.5 XP. The kill provides 4.5 unit XP and passes 0.75 to the Palantir reward routine before existing player modifiers. With the field omitted, the routine receives 4.5. |
| Activate Beregond's weapon toggle with the test modifier and no positive sleep value. | The modifier applies and uses its configured 30-second duration. |
| Apply the same stackable list four times to one target before any instance expires. Apply it again after one expires. | The first three instances are accepted. The fourth adds no instance. After expiry, the next application can fill the free slot. |
