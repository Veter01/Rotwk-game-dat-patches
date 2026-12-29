# Preserve the updated editor's existing features

[Guide index](../README.md) · [Build](../Build.md) · [Verification](../Verification.md)

The input editor dated 26 December already carries several extensions beyond the earlier search build. Applying the new patch to that exact input keeps those changes. The following checks help identify the correct base before porting the new work.

## Trace the additional INI rules

The active table in the input starts at `0x0255717C` and ends immediately before `0x02557368`. The 41 entries include ten additions at the end. [build.py](../src/build.py) verifies their names against the reference game, then copies every original rule before adding the six new entries.

| Name | Game descriptor | Input editor rule | Parser context |
| --- | --- | --- | --- |
| `DisplayMovementSpeed` | `0x01272250` | `0x025572F0` | Object |
| `DisplayAttackSpeed` | `0x01272260` | `0x025572FC` | Object |
| `DisplayArmor` | `0x01272270` | `0x02557308` | Object |
| `DisplayRechageTime` | `0x01272280` | `0x02557314` | Object |
| `DisplayRechargeTime` | `0x01272290` | `0x02557320` | Object |
| `ModelOffset` | `0x025A7278` | `0x0255732C` | W3D draw |
| `UseOnSelfOnly` | `0x025A7348` | `0x02557338` | AttributeModifierNugget |
| `EnableOnModelCondition` | `0x025A7358` | `0x02557344` | AttributeModifierNugget |
| `DisableOnModelCondition` | `0x025A7368` | `0x02557350` | AttributeModifierNugget |
| `AttachToObject` | `0x025A74A8` | `0x0255735C` | SpawnBehavior |

For the first five entries, use the `BountyValue` marker at `0x02230530` and Boolean mode 1. Both spellings of the recharge field appear in the game and use the same game destination. Prefer `DisplayRechargeTime` for new definitions. The flag affects the game tooltip. The editor accepts the field during loading.

The three modifier fields use the `AttributeModifier` marker at `0x01F1DA50`. `UseOnSelfOnly` uses Boolean mode 1. The two conditions use mode 7. The updated draw module's native table now takes precedence over the earlier temporary `ModelOffset` reader.

## Preserve rider settings

- `SpawnPointBoneName` in `SpawnPointProductionExitUpdate` already uses an extended reader at `0x0255740C`. The editor descriptor is at `0x01EAB690`. Check that the pointer at `0x01EAB694` still addresses the extended reader after any rebuild.
- `SpawnTemplateName` stays in the normal `SpawnBehavior` block. The input editor accepts `AttachToObject` through marker `SpawnNumber` at `0x01EA77F0`.
- `SPAWNS_ARE_THE_WEAPONS` is an existing `KindOf` flag. Keep the original flags required by the carrier. The behavior of passengers and attack orders is controlled by the game.

A three-seat example uses `SpawnPointBoneName = PASS01 PASS02 PASS03` on one line. Each name must refer to a real bone on the carrier model. Test the actual seat positions in a game session.

## Preserve flag handling and unit search

The additional name list at `0x02557130` has 19 entries. The final ten are `STACKABLE_1` through `STACKABLE_10`. The offline checks exercise the inherited comparison function at `0x0250AEEB` with these names and verify that `STACKABLE_11` is outside this list.

The original object-panel call at `0x005805C2` and the search code in `.wbfind` remain unchanged. The earlier 64-slot command array and 5,120-ID upgrade extension also remain in the editor. The build compares these regions with the input. On Windows, check that **Ctrl+F**, selection and placement still work before saving a test map.
