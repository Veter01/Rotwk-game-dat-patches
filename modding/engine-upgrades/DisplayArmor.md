# DisplayArmor — show the armor multiplier

Add the following Boolean inside the unit’s `Object` block. It starts off on a new template.

```ini
DisplayArmor = Yes
```

The tooltip reads the current `ARMOR` factor and displays it relative to the unit’s baseline. **100% means the baseline armor factor is unchanged.** It does not mean the unit blocks all damage. An armor type’s damage table and the attacking weapon still matter.

## Test a temporary armor bonus

Define this list once in the mod’s modifier definitions. The [self-only weapon example](UseOnSelfOnly.md) uses the same name.

```ini
ModifierList ExampleBrace
    Category = WEAPON
    Modifier = ARMOR 125%
    Duration = 5000
End
```

Use a normal attack to apply `ExampleBrace` to the attacker. With no other modifiers, the expected display is `125%`. Stop attacking and wait for expiration. It should return to `100%`. For an early cancellation test, add [DisableOnModelCondition](DisableOnModelCondition.md) with `MOVING` and issue a move order while the bonus is active.

| Final armor factor | Hover value | Interpretation |
|---|---|---|
| 0.8 | 80% | Below baseline |
| 1.0 | 100% | Baseline |
| 1.25 | 125% | Above baseline |

The tooltip multiplies the factor by 100 and rounds it. The language key is `ENUI:Armor`. To measure health lost per hit, use a separate test with the same attacker, weapon, damage type, stance and target level.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
