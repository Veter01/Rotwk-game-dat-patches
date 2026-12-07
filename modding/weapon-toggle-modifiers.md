# Apply a modifier when a weapon toggle activates

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 6.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

Set `ToggleOnAttributeModifier` in the existing `WeaponChangeSpecialPowerModule`. This is the Beregond configuration in the test archive.

```ini
Behavior = WeaponChangeSpecialPowerModule THING
    SpecialPowerTemplate = SpecialAbilityBerserkerLightTorch
    FlagsUsedForToggle = WEAPONSET_TOGGLE_1
    ToggleOnAttributeModifier = EnnorathTestStackableArmor
End
```

The patch lets a configured modifier apply even when the toggle has no positive sleep value. In that case the modifier uses the `Duration` from its `ModifierList`. A positive duration override is passed through to the engine. The same timing fix applies to a configured `ToggleOffAttributeModifier`.

The `ToggleOnAttributeModifier` value must match a defined list. For the test list, see [Stackable modifier lists](stackable-modifier-lists.md). When adapting the fix to your own mod, you can reference any existing list with the desired `Duration`.

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/object/goodfaction/units/gondor/gondorberegond.ini` | Points the weapon toggle to the test modifier. |
| `data/ini/includes/attributemodifier.inc` | Adds `EnnorathTestStackableArmor` with typed damage and three stacks. |

## Engine implementation

The patch makes the apply paths reachable without positive sleep timing. It routes the apply calls at `0x008C85E5`, `0x008C8620`, `0x008C8715`, and `0x008C8750` through a duration wrapper. The wrapper supplies the engine default-duration argument for nonpositive overrides and passes positive overrides through.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Start a skirmish with Beregond configured to use `EnnorathTestStackableArmor`.
2. Activate the weapon toggle with no positive sleep value. Confirm that the modifier applies and uses its configured 30-second duration.
3. If the module also has an off modifier, switch the weapon back to verify that the off modifier applies.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
