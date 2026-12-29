# 8. Add AbilityLockNugget to Weapon

[Guide index](../README.md) · [Builder](../src/build.py) · [Assembly](../src/editor.s)

`AbilityLockNugget` is a nested weapon effect. It has its own fields and its own `End`. Reading just the name as an ordinary flag would leave the next line in the outer weapon parser.

## Example weapon fragment

Place the complete block directly inside a working `Weapon` definition. The last line below belongs to the outer weapon. Replace the existing `AttackRange` line during this test so it occurs only once.

```ini
AbilityLockNugget
    Radius = 0.0
    Duration = 60000
    LockNonSpecialPowerAbilites = Yes
    SpecialObjectFilter = ALL -MordorBalrog ENEMIES
    LockFX = FX_CorpseRainExplosionMod
End
AttackRange = 305
```

Use `Duration` in this block and `LockDuration` in the [special power behavior](AbilityLockSpecialPower.md). The editor accepts both `LockNonSpecialPowerAbilites` and `LockNonSpecialPowerAbilities`. Check the target game's spelling before shipping an INI.

## Implement nested parsing

1. The input editor passes the weapon object and the original table at `0x01E8C228` to a single-table parser. At `0x00BB6BCC` redirect that call to `weapon_block` at `0x025580BF`. Preserve the INI object in `ECX` and the two stack arguments.
2. Allocate a temporary `0x84`-byte field chain. Initialize it through `0x006CCD60`, bind the original table first, then append the single `AbilityLockNugget` descriptor at `0x025589B0`. Invoke the native dispatcher at `0x006D1310`.
3. On a match, `parse_nugget` at `0x02558104` reserves 16 zeroed bytes on its own stack. It calls `0x006D1FF0` with the nine-entry table at `0x025589D0` and that private destination.
4. The nested parser stops at the inner `End`. Release the temporary values, return to the original weapon dispatcher and continue with the following line. The editor never appends a fake damage effect to the weapon.

| Keys | Reader | Temporary offset |
| --- | --- | --- |
| `Radius` | Float | `+0x00` |
| `Duration` | Time | `+0x04` |
| Both spellings of the lock flag | Boolean | `+0x08` |
| `SpecialObjectFilter` | Tokens | — |
| `LockFX` | Optional tokens | — |
| `RequiredUpgradeNames`, `ForbiddenUpgradeNames` | Tokens | — |
| `CriticalStrikeOnly` | Boolean | `+0x0C` |

The last three names are accepted for compatibility with the editor's common effect settings. The five design fields are shown in the example. Runtime support for extra keys depends on the game.

## Verify

Read the weapon's `AttackRange` at `+0x14` after loading the example. It should contain 305. The automated test fills the surrounding storage with a known byte pattern, reads two consecutive nuggets and rejects a deliberately misspelled `Duraton`. Movement, ability use and restoration of controls must be tested separately in a game implementing the nugget.
