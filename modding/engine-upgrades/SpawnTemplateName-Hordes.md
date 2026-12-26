# SpawnTemplateName — seat a horde on a carrier

A carrier can spawn **one horde** and distribute its members across named positions. The feature extends the attached-spawn update. The existing `SpawnTemplateName` field still selects the template.

## Switch from individual archers to a horde

Start with a working carrier such as the design used for `HaradMumakilForOliphant`. The placement goal is similar to `HordeTransportContain`. The example below uses `SpawnBehavior` with a production exit. Avoid seating the same group through two independent systems.

```ini
Behavior = SpawnPointProductionExitUpdate ModuleTag_ProductionExit
    SpawnPointBoneName = PASS01 PASS02 PASS03 PASS04 PASS05 PASS06
End

Behavior = SpawnBehavior ModuleTag_Spawn
    SpawnNumber                            = 1
    InitialBurst                           = 1
    SpawnTemplateName                      = HaradrimArcherHordeNewOnMumakil
    KillSpawnsBasedOnModelConditionState    = No
    SpawnReplaceDelay                      = 999999
    CanReclaimOrphans                      = No
    SpawnedRequireSpawner                  = Yes
    ShareUpgrades                          = Yes
    AttachToObject                         = Yes
End
```

The six bones illustrate a six-member test. Replace them with real names and provide enough valid positions for your horde. `HaradrimArcherHordeNewOnMumakil` is the example horde identifier. It must exist in the mod, resolve as a horde and supply actual members.

| Design | `SpawnNumber` | `InitialBurst` | Template | Seat plan |
|---|---:|---:|---|---|
| Three independent archers | 3 | 3 | Single archer | Three positions |
| One six-member group | 1 | 1 | Horde | Six member positions |
| One twelve-member group | 1 | 1 | Horde | Twelve explicit names on a compatible model |

The count refers to **top-level templates**. Setting both values to 6 for a six-member horde would request six hordes.

## How members receive seats

1. The carrier resolves its ordinary production-exit positions and matches the spawned horde to its assigned slot.
2. The attachment code identifies a horde and obtains its member list. It skips invalid entries, the parent itself and members marked for removal.
3. The first eligible member uses the horde’s assigned position. The next members use available positions in order, skipping occupied slots. For a first test, keep one horde on the carrier.
4. When the initial lookup fills all ten positions and the explicit list contains more names, the attachment code can resolve extra bone positions up to a total of 64. If it runs out of usable positions, the pass stops assigning further members.

For a twelve-seat test, replace the bone line with the following line if the model has all twelve bones.

```ini
SpawnPointBoneName = PASS01 PASS02 PASS03 PASS04 PASS05 PASS06 PASS07 PASS08 PASS09 PASS10 PASS11 PASS12
```

Use an explicit list for positions beyond ten. If fewer than ten positions resolve, the extended lookup cannot start. A missing bone can also change the seat order. The [bone guide](SpawnPointBoneName.md) explains the parser limits.

## Check a moving group

- Start with one horde, count living members and compare the count with the model’s valid seats.
- Move and turn the carrier. Check each member, including the last two on a twelve-seat test.
- Remove one member and observe reassignment. Verify any intended replacement behavior.
- For a rider-controlled attack, also test [SPAWNS_ARE_THE_WEAPONS](SPAWNS_ARE_THE_WEAPONS.md). Seating alone does not determine the horde’s attack behavior.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
