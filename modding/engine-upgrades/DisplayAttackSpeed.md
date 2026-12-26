# DisplayAttackSpeed — show the attack rate

Place the following field directly inside the attacking unit’s `Object` block. It defaults to `No` on a new template.

```ini
DisplayAttackSpeed = Yes
```

The hover line shows the **rate-of-fire multiplier**. The baseline is `100%`. A value of `150%` represents a rate factor of 1.5. Wind-up, reload and animation timing can affect the number of attacks you actually see.

## Try a short burst

Define a temporary modifier and apply it through a working ability or [self-targeted weapon nugget](UseOnSelfOnly.md).

```ini
ModifierList ExampleRapidVolley
    Category = SPELL
    Modifier = RATE_OF_FIRE 150%
    Duration = 5000
End
```

1. Use a unit that starts at `100%` and trigger the effect once.
2. Hover over the attacker while the modifier is active. Expect `150%`.
3. Let it expire, then repeat with `RATE_OF_FIRE 80%`. Expect `80%` during the second test.
4. To test a separate additive bonus, activate [RATE_OF_FIRE_ADD](RATE_OF_FIRE_ADD.md) with a value of `10` alongside the 150% effect. If both are active, expect `160%`.

## How the row is built

The engine reads the final `RATE_OF_FIRE` factor, including any eligible additive points, multiplies by 100 and rounds to the nearest whole percentage. The label is `ENUI:AttackSpeed`.

If the number changes but the attack animation looks identical, test sustained fire against one durable target. For a power’s cooldown, use [DisplayRechargeTime](DisplayRechargeTime.md).

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
