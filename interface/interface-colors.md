# Add an in-game interface color dropdown

For the input archives and build commands, see the [build guide](interface-colors-and-animation.md#reproduce-the-reference-build).

The Interface page sits between Other and Help. It uses the same native combo-box gadget as the screen resolution setting. Selecting a row previews the color immediately. The palette applies to selected menu and lobby controls, including list and tab chrome.

## Add the Options page in APT

1. Extract `Options.apt` and `Options.const` from `apt/options.big` and decode the two members with pySAGE's `apt_bytes_to_xml`.
2. In frame 0 of the `Navigation` sprite (347), move the Help hit area, selected state, and caption down by 60 APT units. Their depths are 20, 21, and 22 in the reference movie. Clone the existing button and caption templates for page 7. Place `Tab7`, `Selected7`, and the `$ETInterface` caption at depths 23–25 in the vacant row.
3. Add a new `InterfacePage` sprite with the page title, `$ETMenuThemeColor` label, and a copy of the resolution combo border. Keep that panel in the `Main` timeline and remove it from the timeline's exit frame.
4. Clone `Options::Resolution` in the native gadget sprite (353). Give the new placement the name `Options::MenuThemeColor` and depth 36. Cloning the in-game gadget preserves list scrolling, focus, and the existing arrow art.
5. In `ETSelectPage`, make `InterfacePage` and `Selected7` visible only for page 7. Dispatch `AptOptions::ETPage7` through the root `GameCode` callback when that page is selected.

[patch_options](patches/interface/build.py) implements the layout, bytecode, and BIG repacking. It encodes the two APT members again, reloads the movie to check the round trip, and keeps the original geometry members and character references.

## Wire up the native dropdown

The executable patch puts the C and assembly payload into `.iface`. It copies the 12 existing entries of the Options command table at `0xF52264`, appends `AptOptions::ETPage7`, and updates the table references at `0xF237D8` and `0xF237F2` and the count at `0xF23823`.

| Event | Reference `game.dat` hook | Action |
| --- | --- | --- |
| Load preferences | `0xF4C73A` | Parse `LobbyButtonColor` as `#RRGGBB` or use the original palette. |
| Register gadget | `0xF23007` | Let the existing handler run, then register and populate `Options::MenuThemeColor`. |
| Sync or clear gadgets | `0xF350C6`, `0xF3D002` | Hide and close the list outside page 7. Clear the saved gadget pointer on teardown. |
| Select a row | `0xF4CF9E` | Verify the page, owner, and gadget before changing the live color. |
| Apply, Cancel, Defaults | `0xF2302E`, `0xF4CFB6`, `0xF3D015` | Save the preference, restore the saved theme, or select Original. Call the existing display handlers as well. |
| Missing localization | `0x6E7AC2` | Supply the English or Russian fallback for the new keys and the Other and Help labels. |

Set the preset names in the language pack using the `APT:ETTheme*` keys listed in [interface.c](patches/interface/interface.c). The build uses installed translations when available. `APT:ETInterface` and `APT:ETMenuThemeColor` label the page and setting. If a new key is missing, the hook chooses Russian when the existing graphics label contains Cyrillic and English in the other cases.

| Dropdown order | Entry | RGB |
| ---: | --- | --- |
| 0 | Original | Native colors |
| 1 | Green | `#8EBC54` |
| 2 | Blue | `#5AADF0` |
| 3 | Red | `#DA6657` |
| 4 | Gold | `#E8BB55` |
| 5 | Violet | `#B186DF` |
| 6 | Teal | `#56C6B3` |
| 7 | Pink | `#E18BC4` |
| 8 | Silver | `#C1CBD7` |

An existing valid custom RGB value appears as an extra Previously saved color row. To add or reorder presets, edit `PRESETS` in the builder and keep `row_keys` and the translations in the same order. Apply writes `Default` or the selected `#RRGGBB` to the game's preferences map.

## Limit tinting to interface art

The shape, text, and native gadget hooks at `0xAF5EB8`, `0xAF5BA0`, and `0xAF5AB5` derive a temporary tint scope from the clip name and its ancestors. The custom-control path captures the active clip at `0xAF5A79`. Tag unnamed chrome placements with `ThemeChrome…` and scope the two rules panels with `LobbyTintRulesLegacy` and `LobbyTintRulesStrategic`. The placement tags travel with each instance, so reused art can still serve another role elsewhere.

The builder tags match setup, LAN and online lobbies, shared menu art, Save/Load, Pause, Timeline, and Players/Transfer. It also recognizes existing named controls such as the main-menu buttons. Consult `mark_chrome` and the per-movie functions for the exact placements.

The color conversion hook at `0x4A8AD5` starts with the native output color. It keeps the original alpha and any color whose three RGB channels are all at most 16. For other colors it computes an intensity using the original RGB, then scales that intensity by the normalized preset channels. Caption tints blend toward the brightest preset channel for legibility. The code restores the previous tint scope after drawing. Combo-box and list value images and gadget text are excluded through their own draw hooks, so map previews, player colors, player names, and chat data keep their native colors.

The [C implementation](patches/interface/interface.c), [assembly wrappers](patches/interface/interface.s), and [builder](patches/interface/build.py) contain the classifier, register and stack handling, and original-byte signatures.

## Windows checks

- Open Options → Interface. Verify the list opens and scrolls the same way as the resolution list. Change the theme, cancel, then apply another color and restart to check persistence.
- Test Original and Defaults. Compare button, tab, checkbox, and scrollbar colors in Skirmish, LAN, Save/Load, Pause, Timeline, and Players/Transfer.
- Check dark panel backgrounds, map previews, player-color swatches, and chat text while a preset is active. Test labels with the target language pack.
