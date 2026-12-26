# MaxStacks — limit active modifier copies

Place `MaxStacks` in the same `ModifierList` as [IsStackable](IsStackable.md). The limit counts active copies of the same modifier identity on the recipient. The modified parser reads an integer and raises any value below 1 to 1.

## Cap a movement bonus at two copies

```ini
ModifierList ExampleMomentum
    Category    = WEAPON
    Modifier    = SPEED_ADD 10
    Duration    = 8000
    IsStackable = Yes
    MaxStacks   = 2
End
```

Apply `ExampleMomentum` with a [self-only weapon nugget](UseOnSelfOnly.md). With [DisplayMovementSpeed](DisplayMovementSpeed.md) enabled, the first two overlapping applications should produce `110%` and `120%` from an unmodified baseline. A third application at the cap cannot add another ten points.

| `IsStackable` | `MaxStacks` | Path taken |
|---|---|---|
| Omitted or `No` | Any | Ordinary same-modifier handling |
| `Yes` | Omitted, 0 or 1 | Ordinary handling with no additional stack slots |
| `Yes` | 2 or more | Count unexpired matching records and add another only below the limit |

## Check expiry and reapplication

1. Apply twice in quick succession, then make one more attack while both are active.
2. Stop attacking. Let the copies expire and confirm the reading returns to the initial value.
3. Apply again. The first new copy should add ten points.

The cap check runs after other eligibility checks. A conflicting category, a short duration or an ability that changes the active weapon can keep the live count below the limit. The count applies to modifier records, independent of how many attack animations you see.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
