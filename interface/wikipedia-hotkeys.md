# Editable command hotkeys, tooltips and duplicate bindings

**Reference release:** `TestNEWFITCH_Tunnels_and_Wiki_Fix.zip`

## Purpose

Let players configure command hotkeys through encyclopedia cards while keeping gameplay and visible tooltip shortcuts consistent. Allow duplicate keys on hero, unit and building cards by design.

## Player workflow

Open a Hero, Unit or Building card, click the key field of a supported active action and press the desired Latin-letter key. Press Esc to cancel, Backspace to restore its default where supported, or use Defaults to reset the page. Accept saves the selection. Passive/non-command abilities display a dash instead of an editable shortcut.

The same key may now be assigned to different commands on these cards, even when the previous card-level conflict check would have rejected it. This does not make two simultaneous conflicting commands independently distinguishable; actual gameplay follows the active selection and native command resolution. Global control-key validation is still separate.

## Implementation

- Load the legacy default shortcut from the actual command mapping before stripping bracketed (&W) or similar display markers from translated labels. Persist stable action-ID mappings, not translations.
- Apply the effective key to native command dispatch and the tooltip shortcut field. The shortcut path at `0x01072739` is hooked in the Rhûn build. Avoid reintroducing literal parenthetical markers to the visible descriptions.
- Treat passive abilities, hidden commands and other non-editable rows as non-interactive; preserve use of actual toggle commands.
- For alternate command sets, alias both directions of the same panel toggle to one saved binding (for example the Goblin King and Witch-king Palantir switches).
- Bypass only the card-level duplicate check when the current tab is 2–4 (Heroes, Units, Buildings in the latest native page numbering). The follow-up hook at `0x1074282` branches to `0x10742AD` for these tabs and retains the global key check for other cases.
- Update the registry-backed settings using the existing Wikipedia preference mechanism; refresh gameplay lookup and tooltip formatting on acceptance.

## Test

Assign the same key to two heroes' active commands, two unit commands and two building upgrades. Reopen, restart and inspect their tooltips. Check that the key works for each individually selected object, that passive rows cannot enter capture and that base controls still behave correctly.

## Implementation references

restore_hotkeys.py, hotkey_defaults.s, tooltip_shortcut.s, wiki_passive_hotkeys.s, build_rhun_update.py, work/formations_palantir/build_patch.py, work/testnewfitch_followup/hooks.s. The latest follow-up explicitly covers all three card tabs.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
