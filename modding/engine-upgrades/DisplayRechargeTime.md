# DisplayRechargeTime — show ability recharge rate

Add one of the accepted spellings at object level. Use the correctly spelled form for new content.

```ini
DisplayRechargeTime = Yes
```

The original feature notes use `DisplayRechageTime`. Ennorath registers this spelling as an alias. Both names write to the same Boolean, which starts off on a new template. Keep only one definition to avoid conflicting values.

## Read the percentage

The line displays **recharge rate**, calculated from the reciprocal of the `RECHARGE_TIME` multiplier. A shorter wait gives a larger percentage. The tooltip does not count down remaining seconds.

| Active modifier | Time factor | Rate shown | Illustrative wait for a 60-second base |
|---|---:|---:|---:|
| `RECHARGE_TIME 200%` | 2.00 | 50% | 120 s |
| `RECHARGE_TIME 100%` | 1.00 | 100% | 60 s |
| `RECHARGE_TIME 80%` | 0.80 | 125% | 48 s |
| `RECHARGE_TIME 75%` | 0.75 | 133% | 45 s |
| `RECHARGE_TIME 50%` | 0.50 | 200% | 30 s |

The time examples assume a constant multiplier for the full recharge and no other effects. For a positive factor `f`, the display rounds `100 / f` to a whole number. An exact zero factor uses the infinity symbol `∞` without a percent sign. This rule controls the label. Test the behavior of each ability separately.

## Check the result

```ini
ModifierList ExampleQuickRecovery
    Category = SPELL
    Modifier = RECHARGE_TIME 80%
    Duration = 90000
End
```

Apply the list through an existing effect before using a rechargeable power. Hover over the unit and look for `125%`. Check that the row returns to its original value after the effect expires. If the power has its own cooldown rules, test those separately.

The label is `ENUI:Cooldown`. For ordinary weapon attacks, use [DisplayAttackSpeed](DisplayAttackSpeed.md).

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
