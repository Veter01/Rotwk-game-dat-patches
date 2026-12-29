# 4. Add DeathTypeLikeNormal to DamageNugget

[Guide index](../README.md) · [Rule format](../Build.md#how-a-field-reaches-its-reader) · [Source](../src/build.py)

This optional Boolean is intended to keep a normal death animation when a weapon uses a special damage subtype. The editor change covers INI loading. Actual animation selection belongs to the game.

## Example

Insert the last line inside an existing `DamageNugget`. Preserve the weapon's normal damage and targeting settings.

```ini
DamageNugget
    Damage = 850
    Radius = 0
    DamageType = HERO
    DamageSubType = SELF
    DeathType = EXTRA_4
    DeathTypeLikeNormal = Yes
End
```

## Implement the editor change

1. Follow the weapon descriptor at `0x01E8C8A8` to the existing `DamageNugget` reader. Its binder at `0x010AF650` combines the common effect table with the damage-specific table at `0x01F1D690`.
2. Select `DamageTaperOff` at `0x01F1D6A0` as the marker. This scopes the flag to the damage-specific table. A common effect marker would also match unrelated nuggets.
3. Add `("DeathTypeLikeNormal", 0x01F1D6A0, 1)` to `RULES`. Mode 1 invokes the editor's Boolean reader at `0x006D3400` using temporary storage.

## Verify

Load the same weapon with `Yes`, `No` and the line omitted. Inspect a native field after it, such as `Radius`. The extension must leave damage values and other nugget types unchanged. In a game implementing the feature, compare a lethal attack with the flag enabled and disabled.
