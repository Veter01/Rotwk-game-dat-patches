# Configurable basic game hotkeys

**Reference release:** `Ennorath_Wikipedia_Rhun_Editable_Stances.zip; Ennorath_Wikipedia_Hotkeys_and_Catalog_Fix.zip`
The [base hotkey guide](configurable-base-hotkeys.md) documents the separate ROTWK input bundle.

## Purpose

Allow global gameplay and camera shortcuts to be customized from the wiki's Basic Hotkeys page rather than scattering controls across Options.

## Usage and defaults

Open Wikipedia -> Basic Hotkeys. Click a key field, enter the new key and Accept. Back leaves the page; Defaults restores the default map. Esc cancels an active key capture. The default Planning Mode key is **O** and Select All Heroes is **Z**. Camera Up, Down, Left and Right support editable keys (including arrows). The Select Buildings control displays E in the reference default map. Its all-buildings path is used only when the selection is empty; with an existing selection it follows native Match Type behavior. See [Selection shortcuts](selection-and-attack-move.md). The page exposes supported game controls and stance shortcuts, not passive abilities.

## Implementation

Define the page as a native UI mode with its own focused input and hit-test region. Use the same footer controls as the other wiki pages. Store key fields in the settings/preferences layer, validate key capture, and use the configured key in both input-event dispatch and held-key camera polling.

Reference hooks in build_rhun_update.py: page open `0x132A37E`, draw `0x1073563`, mouse `0x1073C48`, keyboard `0x1074245`, settings restore `0xF23052`, gameplay route `0xF31086`, camera key comparison `0x83B32F`, camera per-frame poll `0x83B4EB`. Update all camera polling sites, including the alternate path at `0x9C0F85` and neighboring direction checks. Preserve display of real stance shortcuts.

Remove obsolete duplicate camera-rotation settings from Options where present. Keep mouse sensitivity and camera scroll speed. Localization uses explicit labels and key-capture feedback.

## Test

Change all four camera keys independently and hold them, test O and Z, change a stance key, then restore defaults and restart. Check that a key is not processed simultaneously by the game while the editor captures it.

## Implementation references

rhun_controls.c, rhun_hooks.s, build_rhun_update.py, work/rhun_stances, work/builder_settings/build.py. The added generic “Combat Tactics” card row was later removed; that does not remove actual in-game stance controls.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
