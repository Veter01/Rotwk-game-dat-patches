# DisableOnModelCondition — cancel a bonus when the unit moves

Use `DisableOnModelCondition` in `AttributeModifierNugget` to reject attacks made in a forbidden state and remove a tracked bonus if that state appears later.

## A stationary firing bonus

Add the following nugget to a working archer weapon and define the [ExampleBrace modifier](UseOnSelfOnly.md).

```ini
AttributeModifierNugget
    AttributeModifier       = ExampleBrace
    UseOnSelfOnly           = Yes
    DisableOnModelCondition = MOVING
End
```

| Event | Expected behavior |
|---|---|
| The archer stands still without attacking | No bonus is created |
| An eligible shot resolves while stationary | The archer receives the bonus |
| The archer starts moving before expiry | The next condition update removes the tracked bonus |
| An attack resolves while `MOVING` is active | The nugget cannot grant the bonus |
| The archer stops | Another eligible shot is needed |

For a mounted archer, check the rider’s own state. A carrier can be moving while the rider’s model reports a stationary pose. The condition source is the attacker passed to the nugget.

## Combine restrictions

```ini
EnableOnModelCondition  = USER_1
DisableOnModelCondition = MOVING UNPACKING
```

This example requires `USER_1`. Either `MOVING` or `UNPACKING` blocks the effect. The object has to supply these conditions through its existing behavior. Use the names that match your unit.

## Why a bonus can disappear early

For a conditional application, the engine records the source, recipient, modifier identity, expiry and both masks. The update checks the original source again while the tracked application is active. When the source no longer qualifies, the engine can remove the matching modifier before its normal expiration.

Use a distinct modifier list for this test. The tracking record is keyed by recipient and modifier identity. Overlapping sources or multiple stacks of one list need a separate playtest. In particular, do not assume there is a separate condition record for every stack.

If the effect disappears even when the unit stands still, check the list’s duration, category, [required conditions](EnableOnModelCondition.md) and other effects using the same list.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
