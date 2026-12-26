# SpawnPointBoneName — list passenger bones in order

The extended `SpawnPointProductionExitUpdate` module accepts a space-separated list of named bones. Use it when the positions on a wagon or creature have specific names, or when the seats do not follow a convenient numbering pattern.

## Set up three positions

Use the carrier’s existing module if present. The names must exist on the active carrier model.

```ini
Behavior = SpawnPointProductionExitUpdate ModuleTag_ProductionExit
    SpawnPointBoneName = PASS01 PASS02 PASS03
End
```

| List position | Example bone | Intended seat |
|---:|---|---|
| 1 | `PASS01` | First archer |
| 2 | `PASS02` | Second archer |
| 3 | `PASS03` | Third archer |

A different order such as `PASS03 PASS01 PASS02` changes the requested seat order. Use whitespace between names. Keep the entire list on one INI line.

## Keep a working numbered prefix

The single-token path still delegates to the original bone lookup. If the asset already uses a working underscore prefix, preserve it. For example, an existing model with a suitable numbered family might use the following line.

```ini
SpawnPointBoneName = PASS_
```

Use the prefix appropriate to the asset. A prefix such as `PASS_` does not automatically describe a different naming scheme such as `PASS01`. The explicit list avoids that ambiguity.

## How many positions can the engine use?

The parser accepts up to **64 tokens**. Keep individual names at 63 bytes or fewer. Its combined working string has room for 1,023 bytes including the internal separators. The input parser stops at an INI comment. The engine converts the names to an internal list and resolves them against the drawable.

The ordinary production exit requests up to **10 positions**. The [attached horde path](SpawnTemplateName-Hordes.md) can resolve additional explicit names for members after the first ten positions resolve. A longer list does not create 64 independent spawn slots.

## Check for missing seats

1. Confirm all bone names in the model used by the current condition state.
2. Start with one passenger, then add a second and third. Use [AttachToObject](AttachToObject.md) to keep them in place during movement.
3. Turn the carrier and play its moving and damaged animations. Check that the same bones remain available.
4. If one seat disappears, check that name first. The list resolver advances the output index only when a lookup succeeds. A missing bone can move later passengers into earlier slots.

The field describes positions. The number of spawned templates is set separately by `SpawnNumber` and `InitialBurst`.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
