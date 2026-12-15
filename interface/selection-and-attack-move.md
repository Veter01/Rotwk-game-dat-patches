# Builder/building selection shortcuts and attack-move filtering

**Reference release:** `Ennorath_Gameplay_Order_Fixes.zip`

## Purpose

Avoid treating a selection of builders or structures as a normal combat formation, and keep the select-same-type command scoped to the currently selected building type.

## Behavior

- A (attack-move in the referenced defaults) is not dispatched as an attack order when the selection contains only builder or structure objects. Their appropriate command shortcuts are not preempted by attack-move.
- A selection of combat units, including a mixed selection that contains combat units, retains normal command handling.
- The E select-type action for a selected building follows the native Match Type path rather than selecting all unrelated structures. With an empty selection, the dedicated all-buildings shortcut can still select all eligible local buildings.

## Implementation

Use the native selection list and inspect each selected object's ThingTemplate KindOf bits (STRUCTURE and PORTER). Return true only if the list is nonempty and all items pass the filter. Do not skip attack-move for every selection merely because it includes one builder. The gameplay-order hooks use `0x136146B` for the builder/structure selection predicate and `0x132BAEF` for type-routing. Preserve the configurable key lookup introduced by the wiki.

## Test

Select one builder, multiple builders, buildings only, combat units, and a mixed builder/infantry selection. Press the active attack-move key and watch the command behavior. Select one Barracks, press the same-type selection key and confirm only eligible Barracks are selected.

## Implementation references

`work/builder_settings/gameplay.c`, work/gameplay_orders/gameplay.c and hooks.s. Earlier base-game docs: patches/interface/builder-worker-hotkey-filter.md and select-buildings.md.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
