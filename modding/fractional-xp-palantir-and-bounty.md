# Configure fractional XP, Palantir rewards, and kill bounty

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 5.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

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

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/includes/experiencelevels.inc` | Sets distinct fractional XP and Palantir rewards on `MenTroopsLevel1` and `MenTroopsLevel2`. |

## Engine implementation

The extended experience-level parser reads XP thresholds and awards as floats and associates optional Palantir rewards and bounty multipliers with the level definition. The unit award hook is at `0x006954B5` and the player reward hook is at `0x006AB07A`. The kill bounty hook at `0x006AC0AA` reads the level multiplier from the victim.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Check that a unit using the `14.5` threshold stays at its current rank below 14.5 XP and advances when it reaches the threshold.
2. Kill a unit at the configured second level. The kill provides 4.5 unit XP and passes 0.75 to the Palantir reward routine before existing player modifiers.
3. Omit `SkillPointsAward` and repeat. The Palantir reward routine should receive 4.5. With a base bounty of 10 and `BountyAwardMul = 1.1`, the kill bounty should be 11.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
