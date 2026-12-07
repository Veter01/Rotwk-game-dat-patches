# Set a separate fortress decommission value

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 3.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

Add `DecommissionValue` to the object sold or disbanded through the fortress. The test data sets these fields on `GondorFighter`.

```ini
BountyValue = 10
DecommissionValue = 40
```

The test also sets `DecommissionValue = 40` on `GondorFighterHorde`. Set the override on the horde template if the command sells the horde.

The fortress decommission routine checks the new field for a nonnegative value and falls back to the original `BountyValue` lookup when the field is omitted. An explicit `0` gives a zero value. The kill path uses `BountyValue`, with the optional experience-level multiplier described in [Fractional XP, Palantir rewards, and kill bounty](fractional-xp-palantir-and-bounty.md).

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/object/goodfaction/units/men/gondorfighter.ini` | Sets the unit's kill bounty and decommission override. |
| `data/ini/object/goodfaction/hordes/men/menhordes.ini` | Sets the horde's decommission override. |

## Engine implementation

The object parser stores the optional integer at template offset `+0x654` and initializes it to `-1`. The fortress decommission hook at `0x00883B95` checks for an explicit value and otherwise reads the base bounty. The kill bounty path at `0x006AC0AA` reads the bounty and any experience-level multiplier.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Use the fortress command to sell a Gondor Soldier or its horde with the test override set to 40. Confirm that the decommission routine uses 40 as its value.
2. Kill another copy in combat and check that the kill reward uses the base bounty and any configured level multiplier.
3. Remove the override and repeat the fortress sale. The decommission value should fall back to the base bounty. Repeat with an explicit override of `0` to check the zero-value case.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
