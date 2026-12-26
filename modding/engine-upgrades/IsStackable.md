# IsStackable — allow a modifier to accumulate

Each qualifying weapon event can apply the same modifier again. To allow several active copies in this build, put `IsStackable = Yes` and a [MaxStacks](MaxStacks.md) value above 1 **inside the modifier list**.

## Give an archer a growing attack-rate bonus

```ini
ModifierList ExampleVolleyStacks
    Category    = WEAPON
    Modifier    = RATE_OF_FIRE_ADD 5
    Duration    = 6000
    IsStackable = Yes
    MaxStacks   = 3
End
```

Reference that list from one nugget inside the attacking weapon.

```ini
AttributeModifierNugget
    AttributeModifier = ExampleVolleyStacks
    UseOnSelfOnly     = Yes
End
```

Enable [DisplayAttackSpeed](DisplayAttackSpeed.md) on the attacker. Use a target that survives several hits. Resolve at least four attacks before the first bonus expires.

| Active copies | Extra points | Expected attack rate from a 100% baseline |
|---:|---:|---:|
| 0 | 0 | 100% |
| 1 | 5 | 105% |
| 2 | 10 | 110% |
| 3 | 15 | 115% |
| Fourth application while full | Still 15 | 115% |

The example uses [RATE_OF_FIRE_ADD](RATE_OF_FIRE_ADD.md) so each copy contributes five points. Multiplicative attributes can give a different progression.

## Separate application from stacking

- [UseOnSelfOnly](UseOnSelfOnly.md) chooses the recipient of the weapon effect.
- `IsStackable` enables the additional-copy path. The default is `No`.
- `MaxStacks` sets the simultaneous copy limit. The default is `1`.
- `Duration` determines how long an application can remain active.

Test the cap with no model-condition restrictions first. Then add [DisableOnModelCondition](DisableOnModelCondition.md) if needed and check what happens to all active copies when the attacker moves. A single conditional tracking entry can represent several applications of the same modifier.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
