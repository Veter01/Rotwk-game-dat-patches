# EnableOnModelCondition — require a state on the attacker

Place `EnableOnModelCondition` inside a weapon’s `AttributeModifierNugget`. It checks the source unit’s **active model conditions** when the weapon effect runs. The field is optional. Leaving it out imposes no positive condition requirement.

## Give a swordsman a bonus during an ability

Suppose an existing ability sets the `USER_1` condition on the swordsman while it is active. Put this nugget in the weapon used during that ability. Define [ExampleBrace](UseOnSelfOnly.md) once, or substitute your own modifier list.

```ini
AttributeModifierNugget
    AttributeModifier      = ExampleBrace
    UseOnSelfOnly          = Yes
    EnableOnModelCondition = USER_1
End
```

The condition is a prerequisite. Activating the ability makes the next eligible attack capable of applying the bonus. The ability must actually set `USER_1`, and a qualifying weapon event must occur.

## Require more than one condition

For a hero that must also have the ability active, use a space-separated list on one line.

```ini
EnableOnModelCondition  = HERO USER_1
DisableOnModelCondition = MOVING
```

| Active source conditions | Eligible? | Reason |
|---|---|---|
| `HERO` | No | `USER_1` is missing |
| `USER_1` | No | `HERO` is missing |
| `HERO USER_1` | Yes | Both requirements are present |
| `HERO USER_1 MOVING` | No | A forbidden condition is present |

The enable check requires **all** listed bits. The [disable check](DisableOnModelCondition.md) fails if **any** listed bit is active. A flag present in both lists prevents a match.

## Verify the source

1. Test the same weapon without the enable line to confirm the modifier and recipient.
2. Restore the line, attack before activating the power and check that the bonus stays absent.
3. Activate the power and attack again. End the power before the bonus expires. A tracked application should be removed when its required condition is lost.
4. Check the actual model condition if the bonus never appears. `KindOf = HERO` and the model-condition bit `HERO` belong to separate tables. A matching name alone cannot establish that the bit is active.

The new registration is scoped to the weapon nugget. Other modules can already use a field with the same spelling.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
