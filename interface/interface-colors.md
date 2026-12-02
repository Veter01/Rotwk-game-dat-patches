# Add an Interface color picker

The Interface page sits immediately above Other in Options. It previews a preset as soon as the player selects it. Apply saves it, Cancel restores the saved selection, and Defaults selects Original. Themes tint buttons, frames, tabs and controls. Menu text retains its original colors, including white labels and the colors used for disabled or selected items.

## Build and install

Use the [reference inputs and build commands](interface-colors-and-animation.md#reproduce-the-reference-build). The Interface build produces `build/themed.zip`. Install its `game.dat` and `apt/` together, or use the later combined engine and the same APT assets. If your launcher starts `game.exe`, deploy the corresponding byte-for-byte copy. Copy one language BIG beside the executable or merge the palette records into the active `lotr.str`.

## Add the Options page in APT

1. Extract `Options.apt` and `Options.const` from `apt/options.big`. Decode them as a pair.
2. In frame 0 of Navigation sprite `347`, move the Other button, highlight and caption at depths `17–19` down by 60 APT units. Move the Help group at depths `20–22` down by the same amount. Add Interface at depths `23–25` with `Tab7`, `Selected7` and the `$ETInterface` caption. Set their Y positions to `332 / 332 / 344`.
3. Place `InterfacePage` as a child of the main Options timeline. Give it a heading, the `$ETMenuThemeColor` caption, and a copy of the resolution combo border. Remove it in the frame that opens Advanced Graphics.
4. Clone `Options::Resolution` in native gadget sprite `353`. Use the name `Options::MenuThemeColor` and depth `36` for the clone. The existing combo-box type supplies open, scroll, select and close behavior.
5. Set the visibility of the new panel and marker in `ETSelectPage` using `page == 7`. Call `GameCode("ETPage7")` when this page is selected.

Options and APT builder (`source/patches/interface/build.py`)

To update an Options movie that already has Interface between Other and Help, swap the Y positions of the existing Other and Interface groups. Each group contains the clickable button, selected highlight and caption. Use the final coordinates below and keep each group's page ID and instance names.

| Tab | APT depths | Page ID | Y for button / highlight / caption |
| --- | --- | ---: | --- |
| Interface | `23–25` | 7 | `332 / 332 / 344` |
| Other | `17–19` | 5 | `392 / 392 / 404` |
| Help | `20–22` | 6 | `452 / 452 / 464` |

## Populate and persist the native dropdown

The builder links the C and assembly into the PE section `.iface`. Copy the existing 12 Options commands from `0xF52264`, append `AptOptions::ETPage7`, and update the table references at `0xF237D8` and `0xF237F2` and the count at `0xF23823`.

| Event | Reference virtual addresses | Behavior |
| --- | --- | --- |
| Load the choice | `0xF4C73A` | Read `LobbyButtonColor` from the game's preferences map. Accept `#RRGGBB` or use Original. |
| Register and sync the combo | `0xF23007`, `0xF350C6`, `0xF3D002` | Populate the combo once per Options screen, show it only on page 7 and clear the stored gadget on teardown. |
| Preview a selection | `0xF4CF9E` | Validate the page, owner and gadget, then apply the selected palette. |
| Apply, Cancel and Defaults | `0xF2302E`, `0xF4CFB6`, `0xF3D015` | Save, restore or reset the color and forward to the existing Options handlers. |
| Resolve missing translations | `0x6E7AC2` | On a normal GameText miss, look for the specific palette string in the optional language BIG and use the native missing string if absent. |

| Order | Preset | RGB |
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

An existing saved custom RGB value appears as an extra Previously saved color row. If you add presets, keep the builder's `PRESETS`, the native list order, and the translation keys in sync. Native implementation (`source/patches/interface/interface.c`)

## Tint artwork while keeping text colors

The shape and native gadget hooks at `0xAF5EB8` and `0xAF5AB5` select which draws get tinted. The custom gadget path captures the active APT instance at `0xAF5A79`. Identify a draw by its placement name and ancestors. The APT builder adds `ThemeChrome…` instance names to unnamed artwork in match setup, LAN and online lobbies, shared menu art, Save/Load, Pause, Timeline, and Players/Transfer. This lets a shared symbol keep different behavior at different placements.

At `0x4A8AD5`, start with the game's own converted color. Preserve alpha and near-black RGB values where all three channels are at most 16. For tinted artwork, compute intensity from the original RGB using weights `54 / 183 / 19` over 256 and scale it by the preset RGB normalized to its brightest channel. Keep map previews, team swatches and graphs outside the tint scope.

At the APT text call `0xAF5BA0`, save the current tint scope, suspend it for the original draw call, then restore it. Use the same approach on native gadget text at `0x505D9E`, `0x505DE2` and `0x505E3D`. The conversion at the native display-string path returning to `0x505CD6` also uses the original color. This lets both white text and existing per-player text colors survive a theme change. C draw handlers (`source/patches/interface/interface.c`) · Assembly wrappers (`source/patches/interface/interface.s`)

## Translate the Interface and palette

Merge the following English records into the active `lotr.str` or copy them from the English or Russian `lotr.str.fragment.txt` in the companion archive. Change the quoted values for your language and preserve the original file encoding.

```text
APT:ETInterface
"Interface"
END

APT:ETMenuThemeColor
"Interface color"
END

APT:ETThemeOriginal
"Original"
END

APT:ETThemeGreen
"Green"
END

APT:ETThemeBlue
"Blue"
END

APT:ETThemeRed
"Red"
END

APT:ETThemeGold
"Gold"
END

APT:ETThemeViolet
"Violet"
END

APT:ETThemeTeal
"Teal"
END

APT:ETThemePink
"Pink"
END

APT:ETThemeSilver
"Silver"
END

APT:ETThemeLegacy
"Previously saved color"
END
```

You can also distribute the labels in an `InterfaceColors.big`. The main language table has priority. The engine reads the optional BIG through its normal filesystem when a palette key or `APT:ETHelp` is missing. The BIG has one member, `data\interfacecolors\strings.txt`, with UTF-8 `key=value` lines. Each dropdown option gets its text from GameText. A key absent from both sources yields the native `MISSING: 'APT:…'` text.

To create a separate palette pack, copy one of the per-language folders in the companion archive. Edit only the values in `strings.txt` and run the included packer from the companion archive's root.

```sh
python pack_interface_colors.py languages/YourLanguage/strings.txt
```

Place the resulting `InterfaceColors.big` beside the executable and restart the game. Install one palette BIG at a time. The `lotr.str` example and the packer's `key=value` template are the two supported authoring formats for this release. For the Help description, Discord label and link address, see the [Help records](options-help.md#translate-help-and-set-the-link).

## Verify on Windows

- Preview several colors and check Apply, Cancel, Defaults and persistence after restarting.
- Open Interface, Other and Help in order and check that each selected highlight follows its caption.
- Compare buttons, tabs, checkboxes and scrollbars in Skirmish, LAN, Save/Load, Pause, Timeline and Players. Check that the selected theme tints the artwork and that labels, names and chat retain their original colors.
- Remove one label from both language sources in a test installation. Confirm that its row shows the missing key and still selects the correct preset.
