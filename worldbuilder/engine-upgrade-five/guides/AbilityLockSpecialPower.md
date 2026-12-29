# 7. Register AbilityLockSpecialPower

[Guide index](../README.md) · [Builder](../src/build.py) · [Assembly](../src/editor.s)

This is the object behavior from the Engine Upgrade Five specification. WorldBuilder can read the module, retain its scalar settings during parsing and continue loading the object. The supplied reference `game.dat` does not contain this module name. Actual locking and morphing require a compatible game runtime.

## Example behavior

Use a real special power, template, FX and modifier. Omit optional references if your mod has no matching resource.

```ini
Behavior = AbilityLockSpecialPower ModuleTag_TestLock
    SpecialPowerTemplate = MyLockPower
    UnpackingVariation = 2
    StartAbilityRange = 300
    PreparationTime = 1
    UnpackTime = 2000
    FreezeAfterTriggerDuration = 1000
    RadiusEffect = 100
    LockDuration = 6000
    LockNonSpecialPowerAbilites = Yes
    TargetIsInvulnerable = No
    TargetFX = MyLockFX
    AcceptanceFilter = ANY +INFANTRY ENEMIES
    AttributeModifierOnTargets = MyLockModifier
    MorphTarget = Yes
    MorphTemplate = FarmPig
    DamageBreakMorph = Yes
    MorphTargetControllable = No
    MorphTargetWandering = Yes
    WanderingRadius = 50
End
```

`LockNonSpecialPowerAbilites` follows the spelling in the design. WorldBuilder also accepts `LockNonSpecialPowerAbilities`. Both write to the same byte. Use the spelling supported by your game build and include it once.

## Construct the editor module

1. Compare the first 60 names at `0x014BA4F0` in the game with the existing editor power descriptors at `0x0253EA70`. Copy the editor rows through `TriggerModelConditionDuration`. Stop before `TauntRadius`, which belongs to the source behavior alone.
2. Append the 14 names below and a zero terminator. The resulting 74-entry table starts at `0x02558500`. Every reader address belongs to the editor.
3. In `construct_ability` at `0x02558052`, allocate `0xFC` bytes. Call `0x011D0050` to initialize the `0x38`-byte base object. Clear the optional pointer at `+0x08` and zero the extra storage. The new scalar fields occupy `+0xD8` through `+0xFB`.
4. Bind the table through `0x006CD090` and parse the block through `0x006D2050`. References and filters consume tokens. They never become pointers into game memory.
5. Redirect the call at `0x00C75E1D` to `register_ability` at `0x02558000`. Forward all six original arguments to `0x0253EF50` first. Then call `0x00C93CC0` with the new name and constructor, the editor's generic activation callback at `0x00C7D770` and registration flag 1.

| Key | Reader | Destination |
| --- | --- | --- |
| `RadiusEffect` | Float | `+0xD8` |
| `LockDuration` | Time | `+0xDC` |
| `LockNonSpecialPowerAbilites` | Boolean | `+0xE0` |
| `LockNonSpecialPowerAbilities` | Boolean alias | `+0xE0` |
| `TargetIsInvulnerable` | Boolean | `+0xE4` |
| `TargetFX` | Optional tokens | Consumed |
| `AcceptanceFilter` | Required token list | Consumed |
| `AttributeModifierOnTargets` | Optional tokens | Consumed |
| `MorphTarget` | Boolean | `+0xE8` |
| `MorphTemplate` | Optional tokens | Consumed |
| `DamageBreakMorph` | Boolean | `+0xEC` |
| `MorphTargetControllable` | Boolean | `+0xF0` |
| `MorphTargetWandering` | Boolean | `+0xF4` |
| `WanderingRadius` | Float | `+0xF8` |

## Verify

Load a minimal definition, then the full example. The offline checks verify both flag spellings, the final float, zero initialization, the allocation boundary and rejection of `TauntRadius`. Test optional morphing, the duration, target immunity and damage-based cancellation separately in a compatible game. Confirm that ending the effect restores the original unit's control and appearance.
