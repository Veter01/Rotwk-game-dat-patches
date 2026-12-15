# Main-menu Wikipedia entry and repeatable navigation

**Reference release:** `Ennorath_Wikipedia_Reopen_Fix.zip; Ennorath_Wikipedia_Return_To_Menu.zip`

## Purpose

Restore the four standard main-menu buttons to the earlier layout and place Wikipedia in the former My Heroes position. Remove the duplicate Wikipedia entry from Options.

## APT changes

1. Extract MainMenu.apt and its companion .const, .dat and geometry resources from the target apt/mainmenu.big.
2. Use the earlier menu archive as the layout reference for the four standard buttons. Keep their callbacks and transition behavior; copy the relevant positions rather than moving all menu elements.
3. Replace the former My Heroes entry with the Wikipedia label and route its instance callback to the native Wikipedia-open handler.
4. Restore the original Options timeline without the encyclopedia entry. Reassemble the movie with matching constants/geometry.
5. On Wikipedia close, explicitly restore the main-menu button state using the same timeline state as RevealAllButtons. Do not leave an invisible disabled menu button or a stale Options resume callback.

## Native navigation

The first open worked, but closing with Back or Accept could leave the button inactive until another menu was visited. Route the close/discard paths to the main-menu rearm code, clear the wiki active state and resume the proper APT context. The reference hooks are around `0x1072829`, `0x1073A70`, `0x10743F6` and the callback at `0x1074A6A`.

Accepting changes on a detail tab should return to the Wikipedia hub. Accept at the hub closes the overlay. The later navigation hook replaces the call at `0x1073D2F`: if the current tab at `0x010B14E4` is nonzero, go to the hub routine `0x107209C`; otherwise call the normal close routine `0x10716B5`.

## Test

Open and close using Back and Accept at least ten times without visiting another menu. From a detail tab, Accept must return to the wiki hub. From the hub, close and immediately reopen. Verify Single Player, Multiplayer, Options and Exit still work and the menu animation is unchanged.

## Implementation references

`work/main_menu/wiki_move/build.py`, `work/main_menu/reopen/build.py` / hooks.s, `work/wiki_return/build.py`. Use the latest corrected archive rather than installing older intermediate menu fixes together.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
