# Formations and Volley in the group Palantir

The command panel keeps a supported formation or **Volley** when the selection contains one unit type. The unit type is the selectable template, such as a particular archer horde. The panel hides these commands when the selected groups have different templates.

| Selection | Expected Palantir behavior |
| --- | --- |
| One cavalry horde with Wedge | Wedge appears |
| Several cavalry hordes of the same type with Wedge | Wedge appears |
| Several pike hordes of the same type with Porcupine | Porcupine appears |
| Several archer hordes of the same type with Volley | Volley appears |
| Cavalry and pikes | The shared panel hides their formation buttons |
| Two different archer types, or archers and another troop type | The shared panel hides Volley |

## Command panel logic

Apply this rule when building the shared command panel. Compare the selected unit templates before exposing a formation or Volley in a group slot. The usual command checks still determine whether the ability is present and available for the selected type. A match between localized button captions or hotkeys does not establish that the troops are the same type.

This guide covers the in-match command panel. See [Formation and alternate Palantir commands in the wiki](formation-and-palantir-switches.md) for command catalog entries and key aliases.

## Verify the behavior

Select each group in the table, then add a different unit type and remove it again. The affected buttons should disappear as soon as the selection becomes mixed and return when all units are the same type. Check a single unit, a same-type group with different current formation states, and a group containing different archer types that both have Volley. Activate a visible formation or Volley to verify that the normal command still runs.

The earlier logic check covered identical and mixed selections. A live ROTWK match remains the check for panel refresh and command activation.
