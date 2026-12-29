# 2. Add ModelConditionTrigger to FireWeaponUpdate

[Guide index](../README.md) · [Rule format](../Build.md#how-a-field-reaches-its-reader) · [Source](../src/build.py)

The trigger describes the model condition required for an automatic weapon update. It belongs to the outer behavior, after the inner weapon definition closes.

## Example

```ini
Behavior = FireWeaponUpdate ModuleTag_TestWeapon
    FireWeaponNugget
        WeaponName = MyExistingWeapon
        Offset = X:0 Y:0 Z:0
        FireDelay = 0
        OneShot = No
    End
    ModelConditionTrigger = USER_20
End
```

Replace `MyExistingWeapon` with a working weapon. Keep the module tag unique.

## Implement the editor change

1. Locate `FireWeaponNugget` at `0x01F3E3A0` and `HeroModeTrigger` at `0x01F3E3B0`. The latter identifies the outer `FireWeaponUpdate` table.
2. Add `("ModelConditionTrigger", 0x01F3E3B0, 7)` to `RULES`.
3. Mode 7 enters the inherited adapter at `0x0255737A`. It passes temporary storage to the editor's model-condition reader at `0x00952AC0`. The reader uses the existing condition names at `0x02231078` and builds a 76-byte mask.

This preserves the editor's normal model-condition lookup. The editor discards the temporary mask after loading. It does not fire the weapon or test the condition every frame.

## Verify

The supplied test resolves `USER_20` to bit 472. For a scope check, move the field into a disposable copy of the inner nugget and confirm that the outer rule cannot match there. In a compatible game, set and clear the condition and check when the weapon fires.
