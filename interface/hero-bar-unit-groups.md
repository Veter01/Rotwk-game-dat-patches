# Group units on the hero bar

[ROTWK Ennorath Engine Upgrade Two](../modding/ennorath-engine-upgrade-two.md), item 1.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

Append one token from `STACKABLE_1` through `STACKABLE_10` to a unit's existing `KindOf` line. Units with the same group number share a hero-bar slot with a count. Give different groups different numbers to get separate slots.

| Group | Object definitions in the test build |
| --- | --- |
| `STACKABLE_1` | `LothlorienSngerinnen` and `LothlorienSngerinnen1`. `LothlorienSngerinnen2` inherits the group from `LothlorienSngerinnen1`. |
| `STACKABLE_2` | `AngmarThrallMaster` and `RhudaurWarlord`. |

The patched `KindOf` parser stores the group number on the object template. The hero-bar code uses it when admitting units and grouping and counting portraits. Use one group per object because the template stores a single group number.

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/object/goodfaction/units/lothlorien/lothloriensngerinnen.ini` | Configures hero-bar group 1. |
| `data/ini/object/evilfaction/units/angmar/angmarthrallmaster.ini` | Adds the Angmar Thrall Master to hero-bar group 2. |
| `data/ini/object/evilfaction/units/angmar/new/rhudaurwarlord.ini` | Adds the Rhudaur Warlord to hero-bar group 2. |

## Engine implementation

The parser hooks at `0x00656289` and `0x006562D5` recognize the group tokens and store the group at object template offset `+0x658`. The hero-bar patches at `0x0092D36F` and `0x0092D662` use the group in the slot and count paths.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Give one player two units with the same `STACKABLE_*` group and a third unit in a different group.
2. Check that the hero bar shows one portrait with a count of two for the first group and a separate portrait for the second group.
3. Remove one unit from the first group and check that its count drops to one.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
