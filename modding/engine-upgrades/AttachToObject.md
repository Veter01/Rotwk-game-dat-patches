# AttachToObject — keep spawned units on a moving carrier

Set `AttachToObject = Yes` inside the **carrier’s `SpawnBehavior`**. The carrier periodically refreshes the world positions of its spawn bones and moves eligible spawned objects to those positions. The default is `No`.

## Build a wagon with three archers

Take a working mobile wagon. Confirm that its model has `PASS01`, `PASS02` and `PASS03`. Merge the following modules into the wagon’s object definition. If it already has a production exit or spawn behavior, edit those modules first.

```ini
Behavior = SpawnPointProductionExitUpdate ModuleTag_ProductionExit
    SpawnPointBoneName = PASS01 PASS02 PASS03
End

Behavior = SpawnBehavior ModuleTag_Spawn
    SpawnNumber                            = 3
    InitialBurst                           = 3
    SpawnTemplateName                      = MordorArcherBarricade_Slaved
    KillSpawnsBasedOnModelConditionState    = No
    SpawnReplaceDelay                      = 999999
    CanReclaimOrphans                      = No
    SpawnedRequireSpawner                  = Yes
    ShareUpgrades                          = Yes
    AttachToObject                         = Yes
End
```

`MordorArcherBarricade_Slaved` comes from the example design. Substitute a working slaved archer template in your mod if needed. The rider needs a functional weapon and suitable AI. The carrier needs its normal locomotor and movement settings.

| Setting | Role in this example |
|---|---|
| `SpawnPointBoneName` | Supplies three passenger positions on the carrier model |
| `SpawnNumber` and `InitialBurst` | Request three independent spawns and an initial group of three |
| `SpawnReplaceDelay` | Uses the long replacement delay from the design. The value is finite |
| `SpawnedRequireSpawner` | Keeps the riders dependent on the carrier |
| `ShareUpgrades` | Requests upgrade sharing through the existing spawn behavior |
| `AttachToObject` | Enables ongoing position updates |

For a wagon whose archers supply its firepower, follow [SPAWNS_ARE_THE_WEAPONS](SPAWNS_ARE_THE_WEAPONS.md) as a separate step. This makes positioning and command routing easier to diagnose.

## What the update does

After the normal spawn update, the attachment routine refreshes the production exit, checks the live spawn IDs against the carrier’s spawn list and obtains their seat positions. It skips invalid objects and avoids writing the same X, Y and Z values again. A [spawned horde](SpawnTemplateName-Hordes.md) takes a further member-placement path.

This implementation updates positions. Treat facing, movement animations, weapon arcs, passenger selection and damage behavior as separate checks. The module supplies no general passenger loading or unloading interface.

## Test in order

1. Spawn the wagon on level ground. Count the archers and check that each occupies a distinct bone.
2. Move straight, turn sharply, stop, then cross a slope. Watch for drift or a sudden return to the original spawn location.
3. Compare the same wagon with `AttachToObject = No` to isolate the position update.
4. Re-enable the setting. Destroy one rider, then the carrier. Check replacement and spawner-dependent cleanup using your mod’s actual behavior.

If every rider appears at the origin, start with [bone resolution](SpawnPointBoneName.md). If positions work but the wagon cannot attack, test [order forwarding](SPAWNS_ARE_THE_WEAPONS.md).

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
