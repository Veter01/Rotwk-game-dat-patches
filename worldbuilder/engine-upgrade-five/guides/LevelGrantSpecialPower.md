# 1. Extend LevelGrantSpecialPower

[Guide index](../README.md) · [Rule format](../Build.md#how-a-field-reaches-its-reader) · [Source](../src/build.py)

The Upgrade Five design adds modifier targets, an optional modifier filter and an effect at the target. The input editor already parses `Experience`, `RadiusEffect`, `LevelFX` and `AcceptanceFilter` in this module.

## Edit an existing power

Place these fields directly in the existing `LevelGrantSpecialPower` behavior. Retain the power template and replace the sample modifier and FX names with working definitions.

```ini
AttributeModifierTargets = WormtongueVenomousWordsDebuff
AttributeModifierFilter = ANY +INFANTRY +CAVALRY ENEMIES
TargetFX = FX_KhamulOblivionBlast
RadiusEffect = 100
```

Use one equals sign before the filter. To use the intended fallback to `AcceptanceFilter`, omit `AttributeModifierFilter`. The game's target selection and effect playback require a compatible runtime.

## Implement the editor change

1. Locate the native table at `0x01F5B8C0`. Its third descriptor at `0x01F5B8E0` is `LevelFX`. Use this address to scope each new key.
2. Append three rows to `RULES` in the builder. Mode 4 consumes a modifier list or a multi-token filter. Mode 3 reads a single named effect.

   ```python
   ("AttributeModifierTargets", 0x01F5B8E0, 4),
   ("AttributeModifierFilter",  0x01F5B8E0, 4),
   ("TargetFX",                 0x01F5B8E0, 3),
   ```

3. Keep the existing field readers unchanged. The new rules consume values only while the matching module table is active. The original effect and filter fields retain their original data.

## Verify

Load a copy with all three lines immediately above `RadiusEffect`. The automated test reads a distinctive radius of 121.5 at offset `+0xD4` after the new lines. A misspelled field or one of these keys inside an unrelated draw definition should follow the existing unknown-field path.
