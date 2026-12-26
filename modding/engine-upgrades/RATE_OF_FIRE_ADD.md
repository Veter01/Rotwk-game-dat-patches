# RATE_OF_FIRE_ADD — add attack-rate percentage points

Use `RATE_OF_FIRE_ADD` in a `ModifierList` to raise or lower the rate-of-fire factor by a fixed number of points.

```ini
ModifierList ExampleVolleyPoints
    Category = BUFF
    Modifier = RATE_OF_FIRE_ADD 15
    Duration = 5000
End
```

Apply the list to the attacker through an existing ability or weapon effect. Enable [DisplayAttackSpeed](DisplayAttackSpeed.md) on that unit to inspect the result.

| Active rate before the bonus | Added points | Expected reading |
|---:|---:|---:|
| 80% | +15 | 95% |
| 100% | +15 | 115% |
| 150% | +15 | 165% |
| 150% | −20 | 130% |

## How to choose the value

For a fixed 15-point bonus, write `RATE_OF_FIRE_ADD 15`. To multiply the active factor by 1.15, use `RATE_OF_FIRE 115%`. The difference is visible when the unit already has a speed bonus or penalty.

The engine adds the active point total divided by 100 to the positive finite rate product. The additive path applies a minimum factor of `0.01`, equivalent to 1%. A zero or negative starting product skips this path. This limit differs from [SPEED_ADD](SPEED_ADD.md), whose lower bound is zero.

To check the calculation, apply `RATE_OF_FIRE 150%` and the sample bonus with overlapping durations. Expect `165%` while both are active. A result of `115%` suggests only the additive effect is active. A result of `150%` suggests only the multiplier is active.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
