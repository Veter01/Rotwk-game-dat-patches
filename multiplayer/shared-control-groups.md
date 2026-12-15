# Control groups containing shared allied units

**Reference release:** `Ennorath_Wikipedia_Ally_Control_Groups.zip`

## Purpose

Support saving and recalling shared allied units with Ctrl+1 through Ctrl+0 and the normal number-key selection commands.

## Engine implementation

Reuse the existing directional shared-control access predicate when saving and recalling group membership. The owner-only filter must accept the player to whom active allied control was granted, but not a neutral/enemy/unauthorized object.

Hook group creation at 0x6AD5AA, save at 0x6AD771, recall at 0x6AD65F and append-to-selection at 0x6AD6E9. The UI group lookup paths filter the returned membership against the current control grant, including when a key is pressed after control has been revoked. Keep the native selection behavior for ordinary owned units and use the actual authorized UI owner.

Do not transfer object ownership or persist authorization inside the group itself. The control group is only a selection shortcut.

## Test

Grant control, select mixed owned and allied units, save Ctrl+1, clear selection and recall 1. Issue an order to the group. Repeat with all ten slots and after a unit dies. Revoke shared control or break the alliance; recalling the old group must no longer select or order the unauthorized units. Check the original owner's groups are unaffected.

## Implementation references

`work/ally_groups/build.py`, group_hooks.s, group_view.c, verify.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
