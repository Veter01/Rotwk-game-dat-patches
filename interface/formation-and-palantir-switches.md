# Formation and alternate Palantir commands in the wiki

**Reference release:** `Ennorath_Wikipedia_Formations_Palantir.zip`

## Purpose

Expose actual tactical formation and alternate command-panel switches in the wiki, preserving the same effective key in both directions. This is different from adding a generic “Combat Tactics” dummy ability.

## Implementation

Read a unit's primary CommandSet and its alternate sets from behavior definitions. Add an actual formation/switch action only if it exists in the source object. Reuse its CommandButton image and description. Where two Palantir commands open/close the alternate panel, alias the hidden reverse command's saved key to the same visible catalog action; changing the key must affect both directions.

Concrete reference IDs:

| Object | Command |
| --- | --- |
| GundabadBolg_Summoned | Command_ToggleBolgWeapon |
| NumenorKingsGuardianHorde | Command_ToggleFormationNumenorShildWall |
| ArnorPalantirwatcherModHorde_Summoned | Command_TowerGuardPorcupineFormation |
| WildGroBork | Command_TogglePalantir1_Groork / Command_TogglePalantir2_Groork |
| MordorWitchKingPferdSpell | Command_TogglePalantir1WK / Command_TogglePalantir2WK |

Do not add the Citadel Guards' hedgehog stance after the subsequent removal request, and do not reinsert the generic Combat Tactics row.

## Test

On a supported hero, assign the Palantir key, switch twice and test alternate forms. For a formation button, verify the in-game formation changes. Use the [group Palantir guide](group-palantir-formations-and-volley.md) to check formation and Volley buttons when selecting multiple units.

## Implementation references

`work/formations_palantir/build_patch.py` (add_palantir_action), later wiki errata. The user supplied a separate group-Palantir baseline; this guide documents the catalog and key alias changes inspected here rather than asserting its independent engine patch was rebuilt.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
