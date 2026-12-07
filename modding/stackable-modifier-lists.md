# Allow multiple instances of the same modifier

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 7.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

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

The test build links this list to Beregond through the [weapon toggle modifier fix](weapon-toggle-modifiers.md).

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/includes/attributemodifier.inc` | Adds `EnnorathTestStackableArmor` with typed damage and three stacks. |
| `data/ini/object/goodfaction/units/gondor/gondorberegond.ini` | Points the weapon toggle to the test modifier. |

## Engine implementation

The modifier list parser records `IsStackable` and `MaxStacks` for the list. The application hook at `0x00805BB3` counts unexpired instances of that list on the target and allows a separate instance below the cap.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Apply `EnnorathTestStackableArmor` to the same target four times within its 30-second duration. Use an ability or test script that can reapply the list.
2. Check that the first three instances are accepted and the fourth is ignored. The three instances should expire on their original schedules.
3. Let one instance expire, then apply the modifier again. The new instance should fill the open slot.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
