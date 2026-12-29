# Verify the editor update

[Guide index](README.md) · [Build instructions](Build.md) · [Test source](src/test_editor.py)

## Automated checks

After building, run this command from the directory containing `src/`.

```bash
python src/test_editor.py input/worldbuilder.exe input/game.dat out/worldbuilder.exe
```

The test rebuilds the exact output from the inputs, validates the PE checksum and relocation directory, then runs the editor's x86 instructions in Unicorn. The checks below passed on the reference pair.

| Area | Checked behavior |
| --- | --- |
| Existing features | All 41 inherited compatibility rows match the original bytes. The original search and extension sections remain intact. |
| Field scope | The six new fields load in the intended parser and all six reach the unknown-key path in an unrelated draw block. A subsequent `RadiusEffect` field still reads 121.5. |
| Model conditions | The editor's own condition lookup resolves `USER_20` at index 472 and `MOVING` at index 61. |
| Prior extensions | Object display flags, both recharge spellings, modifier conditions, `AttachToObject` and `STACKABLE_1` through `STACKABLE_10` pass their tests. |
| Ability module | Registration forwards the original six arguments. The constructor writes within its allocation. Both spellings of the lock flag work. A taunt-only key is rejected. |
| Weapon block | `AttackRange` is read after the inner `End`. Two consecutive nuggets have separate temporary values. `Duraton` reaches the unknown-key path. |
| Model preview | Identity and rotated matrices, combined scale and offset, repeated updates, copied settings, invalid indices and adjacent fields are checked. |

The tests run the native field dispatcher, table lookup, new assembly, model-condition mask handling and matrix arithmetic. The harness supplies token and input services, selected C library functions, allocation and registration callbacks, time and integer conversion and a base draw matrix. It checks control flow, field boundaries and calculated values. It cannot verify the final Windows UI, Direct3D output, actual time conversion or gameplay.

## Windows checks

Use a copy of the mod and a new test map. Keep gameplay-only Upgrade Five edits separate from the data used with the older reference game.

1. Launch the updated editor using the same mod arguments as before. Open the object tool, press **Ctrl+F**, find a unit by internal name and place it. Check the preview and original tree selection.
2. Give a test unit one new field at a time. Restart WorldBuilder between INI changes. If loading fails, keep the first failing file, exact line, enclosing block and error text.
3. Test the ability and weapon examples with real template names. Place a known field after the inner `End` and verify that the enclosing definition still loads.
4. Place two copies of a model using the [offset test](guides/ModelOffset.md). Rotate one by 90 degrees. Compare the result at two scales and after switching the model state. Look for drift, clipping or a change to the object's map coordinates.
5. Use **Save As**, exit WorldBuilder, reopen the new file and check object identities, positions and facing. Repeat with a map created by the previous editor.
6. Run the ability, XP and animation checks only in a game build that implements those features. Keep the game version and the test mod revision in the report.

A full Windows session, final rendering and the save/reopen cycle remain unverified. If a failure occurs, retain both file hashes, the smallest reproducing INI block and any crash dump.
