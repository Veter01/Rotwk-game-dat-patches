# Apply the general damage multiplier to magic

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 2.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

Use an unfiltered `DAMAGE_MULT` in the caster's stance or another active `ModifierList`.

```ini
Modifier = DAMAGE_MULT 125%
```

In the original damage path, a hit with type `MAGIC` looked up the magic-specific damage multiplier and skipped the general multiplier. The patched path queries `DAMAGE_MULT` with the hit's damage type and also applies the existing magic-specific multiplier to `MAGIC` hits. The factors multiply. For example, 100 damage with a general factor of 1.25 and a magic-specific factor of 1.20 becomes 150 before any other damage adjustments.

To check a hero stance, use a spell with a `DamageNugget` set to `DamageType = MAGIC`. Cast on the same target with and without the stance and compare the health lost.

For modifiers scoped to specific types, see [Damage type filters](damage-type-filters.md).

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/includes/attributemodifier.inc` | Adds `EnnorathTestStackableArmor` with typed damage and three stacks. |

## Engine implementation

The damage hook at `0x0090E48E` routes hits through the general multiplier lookup. For `MAGIC`, it also queries the existing magic-specific multiplier. The lookup hook at `0x0080528A` accepts an unfiltered `DAMAGE_MULT` for the supplied hit type.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Choose a spell that deals `MAGIC` damage. Use identical targets and measure health lost without the stance or modifier.
2. Repeat with an active unfiltered `DAMAGE_MULT 125%` modifier. With the other conditions held constant, the multiplier adds 25% to the damage processed by this path.
3. If you can configure a separate magic-specific multiplier, enable both modifiers and check that their factors multiply.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
