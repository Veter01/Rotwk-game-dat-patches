# DisplayMovementSpeed — show movement speed on hover

Add this Boolean to the existing unit’s `Object` block, alongside `DisplayMeleeDamage` if present. A newly initialized object template starts with the flag off. Inherited templates can already have it enabled.

```ini
DisplayMovementSpeed = Yes
```

The line shows the unit’s movement **multiplier** as a percentage. A stationary unit can still display `100%`. The number describes the active speed factors, independent of how far the unit moved this frame.

## Try a movement bonus

Add this test definition to the mod’s loaded modifier lists. Reference it from a working effect that applies a modifier to the selected unit, such as a weapon using [UseOnSelfOnly](UseOnSelfOnly.md). Defining the list alone has no effect.

```ini
ModifierList ExampleMarch
    Category = SPELL
    Modifier = SPEED 125%
    Duration = 5000
End
```

Test on a unit with no other speed effects. Hover before, during and after the effect. The expected sequence is **100% → 125% → 100%**. To test a slow, change `125%` to `75%`.

| Active inputs | Calculation | Display |
|---|---|---|
| No modifier | `1.00 × 100` | 100% |
| `SPEED 75%` | `0.75 × 100` | 75% |
| `SPEED 125%` and `SPEED_ADD 10` | `(1.25 + 0.10) × 100` | 135% |

The engine queries attribute `SPEED` and includes the [SPEED_ADD](SPEED_ADD.md) total in the returned factor. The tooltip rounds the final percentage to a whole number. Its language key is `ENUI:MoveSpeed`.

If you see the line but no change, check which object receives the modifier. For a horde, compare the selected horde with an individual member. If the entire row is missing, verify the loaded object definition, then the active language table and engine build.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
