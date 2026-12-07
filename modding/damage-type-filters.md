# Filter damage multipliers by damage type

[ROTWK Ennorath Engine Upgrade Two](ennorath-engine-upgrade-two.md), item 4.

## Test build setup

Back up the installed `game.dat` and `____enrth_data.big`. Install both files from `ROTWK_Ennorath_Engine_Test.zip` in their corresponding locations, then start a fresh skirmish. If merging the configuration into another Ennorath data build, edit the existing definitions and preserve the internal paths in the BIG archive.

## INI configuration

List the damage types after the percentage, using the same space-separated syntax as a typed `ARMOR` modifier.

```ini
Modifier = DAMAGE_MULT 50% FLAME POISON FROST
```

The damage path passes the hit's actual type to the modifier lookup. With the line above, `FLAME`, `POISON`, and `FROST` hits deal half damage. A `MAGIC` hit is outside this filter. Append `MAGIC` when you want the same multiplier to affect it. Use `150%` for a 50% increase. Omit the list of types for a modifier that affects all types supported by this damage path.

The test modifier `EnnorathTestStackableArmor` adds `HERO` to the filter alongside `FLAME POISON FROST`. Use the unfiltered example in [Magic damage multiplier](magic-damage-multiplier.md) to test the general magic fix.

## Relevant BIG members

| Archive member | Role in the test build |
| --- | --- |
| `data/ini/includes/attributemodifier.inc` | Adds `EnnorathTestStackableArmor` with typed damage and three stacks. |

## Engine implementation

The hook at `0x0090E48E` supplies the current damage type to the modifier lookup. The hook at `0x0080528A` matches that type against the modifier list filter. An unfiltered modifier is eligible for any type passed through this damage path.

Addresses are virtual addresses for the executable identified below. The added code and data start at VA `0x01270000` and file offset `0x00D27000` in the extended `.wikisor` PE section.

## Verify in a skirmish

1. Record the health lost to a `FLAME` hit and a `SLASH` hit before applying the modifier.
2. Repeat both hits with the example modifier and compare each hit with its own baseline. The flame hit gets a factor of 0.50. The slash hit stays at its baseline.
3. Repeat with a `MAGIC` hit, then add `MAGIC` to the filter. The factor of 0.50 applies to the magic hit only once its type is included.

The patch was checked against the original executable and test data. These skirmish steps are supplied for full in-game verification.

## Build identification

| Archive or executable | SHA-256 |
| --- | --- |
| Original Ennorath `game.dat` | `d5684841e53de43c549da83e8f731c748c22a14894d49042185df2c625865290` |
| Test `game.dat` | `a7a341b8800a8c7ba4ef52eeab0de0001525ece824511ab74829ef68782871a9` |
| `ROTWK_Ennorath_Engine_Test.zip` | `a65385abf120cfe4b3c76f4abfe3437c759d74797a678757a443f67cf2896789` |

For SAGE engine background and address references, see [ClementJ18/pySAGE](https://github.com/ClementJ18/pySAGE).
