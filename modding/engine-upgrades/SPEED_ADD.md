# SPEED_ADD — add movement percentage points

Use `SPEED_ADD` inside a `ModifierList` when a bonus should add a fixed number of percentage points to the unit’s current movement multiplier. The value `10` adds ten points. A negative value subtracts points.

```ini
ModifierList ExampleMarchPoints
    Category = BUFF
    Modifier = SPEED_ADD 10
    Duration = 5000
End
```

## Combine a factor and an additive value

1. Enable [DisplayMovementSpeed](DisplayMovementSpeed.md) on the recipient.
2. Apply `ExampleMarchPoints` by itself. A unit at 100% should show 110%.
3. Activate the `ExampleMarch` effect from the tooltip guide, which supplies `SPEED 125%`. While both effects are active, expect 135%.
4. Repeat with `SPEED_ADD -10`. A unit starting at 125% should show 115%.

| Starting percentage | `SPEED_ADD 10` | Another active multiplier of `SPEED 110%` instead |
|---|---:|---:|
| 80% | 90% | 88% |
| 100% | 110% | 110% |
| 150% | 160% | 165% |

The modified resolver collects eligible `SPEED` factors and `SPEED_ADD` points separately. With a positive finite factor product, it adds the sum of points divided by 100, then floors the result at zero. The additive branch skips a nonpositive starting product.

Use `10` for ten points. The parser also preserves `10%` as ten additive points in this build. A value of `0.10` adds just one tenth of a point and can disappear in the rounded tooltip.

If the numbers differ, inspect category replacement, duration and stacking. Only simultaneously active effects contribute to the example.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
