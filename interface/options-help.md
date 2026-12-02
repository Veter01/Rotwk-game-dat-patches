# Add a Help tab with a clickable link

The Help tab appears in Options. Its title and explanatory text are localized, and its Discord button opens a configurable address. The combined layout is **Interface → Other → Help**. The standalone Help layout groups **Other → Help**.

## Build Help on the earlier reference inputs

Set up the [build tools](interface-colors-and-animation.md#build-tools) first. Use the companion archive's `source/` directory for these steps. The [earlier Help workflow](https://github.com/Veter01/Rotwk-game-dat-patches/blob/4049981e1803cf8867a7ae16e9d8bdee76f4e504/interface/options-help.md#build-and-install) uses the builders under `modding/src/help/`. Use the engine from the earlier Shared Army Control build and Options from before Help was added. Place them under `source/` as shown.

| Path under `source/` | SHA-256 |
| --- | --- |
| `build/shared-army/game.dat` | `600afcae2ff784d09d758e05f5db65d89620b1bf05b8d9d1d5535b919ec7e19f` |
| `inputs/options.big` | `a099295aef0ae307b29f4356900456535a3d44c63dbd5c716ac531e9e58f8acc` |

From `source/`, run the page, icon and executable builders, then move Other above Help.

```sh
mkdir -p build/help
python patches/help/build_game.py
python patches/help/build_page.py
python patches/help/build_atlas.py
python patches/help/verify.py
python patches/help/swap_tabs.py build/help/options.big build/help/options-other-before-help.big
cp build/help/game.dat build/help/game.exe
```

Install `options-other-before-help.big` as `apt/options.big` with the engine from `build/help/`. If your mod stores the Options BIG inside a parent archive, replace the nested member at the path the mod loads. The [Interface builder](interface-colors.md#build-and-install) uses the later display baseline to add Interface above Other.

## Translate Help and set the link

Merge the records below into the active language's `lotr.str`. The companion archive has both English and Russian fragments. Edit the values and preserve the original language file's encoding. Use one entry per key.

```text
APT:ETHelp
"Help"
END

APT:ETHelpText
"Find the mod documentation and community below."
END

APT:ETHelpLink
"Discord"
END

APT:ETHelpURL
"https://discord.com/"
END
```

| Key | Purpose |
| --- | --- |
| `APT:ETHelp` | Caption in the sidebar and heading on the page |
| `APT:ETHelpText` | Wrapped text on the page |
| `APT:ETHelpLink` | Text printed on the link button |
| `APT:ETHelpURL` | Destination loaded when the button is clicked |

Replace the sample URL with your invite or web link. An HTTPS address opens in the default browser. A supported application URI needs a registered Windows protocol handler. A missing or invalid URL leaves the button without a destination. Visible labels with missing translations display the game's `MISSING: 'APT:…'` text.

In the combined build, `InterfaceColors.big` can supply `APT:ETHelp` when the main language file lacks it. Put `APT:ETHelpText`, `APT:ETHelpLink` and `APT:ETHelpURL` in the active `lotr.str`. When neither source defines `APT:ETHelp`, both the sidebar and heading display `MISSING: 'APT:ETHelp'`.

## Wire the APT movie and native commands

1. Extract `Options.apt` and `Options.const` from `apt/options.big` and decode them together. Clone the existing tab button and caption. Use page ID `6` for Help and keep Other at page ID `5`.
2. Add sprite `376` as `HelpPage` at depth `1700` in frame 0 of sprite `175`. Use `$ETHelp` for the heading, `$ETHelpText` for the wrapped text, and `$ETHelpLink` for the button caption. Remove the panel in frame 19 when Advanced Graphics takes over.
3. In `ETSelectPage`, set the visibility of `HelpPage` and `Navigation.Selected6` from `page == 6`. Call `GameCode("ETPage6")` for that page so the native Options handler hides the gadgets from the other panels.
4. Bind the link button, character `375`, to `GameCode("ETOpenHelp", "1")`. The fixed argument belongs to the callback. The handler gets the destination from GameText.
5. Link `help.s` into `.opthelp`. Copy the existing 10 Options entries from `0xF3D3A8` and append `AptOptions::ETPage6` and `AptOptions::ETOpenHelp`. Update the two references at `0xF237D8` and `0xF237F2` and the count at `0xF23823`.
6. Have the click handler check the active Options screen and page ID, fetch `APT:ETHelpURL` with GameText, and validate the UTF-16 URI. Pass it to `ShellExecuteW` with the `open` verb, then release the strings.

[Earlier APT builder](../modding/src/help/build_page.py) · [Earlier native builder](../modding/src/help/build_game.py) · [Earlier link handler](../modding/src/help/help.s)

### Put Other above Help

The layout-only script edits the vertical translation for the button, highlight and caption as a group. The reference placements are in sprite `347`, frame `0`.

| Placement | Depths | Other above Help | With Interface added |
| --- | --- | --- | --- |
| Other | `17–19` | `332 / 332 / 344` | `392 / 392 / 404` |
| Interface | `23–25` | — | `332 / 332 / 344` |
| Help | `20–22` | `392 / 392 / 404` | `452 / 452 / 464` |

The atlas builder renders a 64 × 64 Discord icon into `art/Textures/apt_Options_1.tga` at `X=952`, `Y=64`. It verifies that existing shapes leave the rectangle and its padding free. It maps APT image `377` to atlas `1` in `Options.dat` and adds `Options_geometry/378.ru` for the 26 × 32 menu shape. Keep `Options.apt`, `Options.const`, the geometry, the image map and the atlas in the same Options BIG. Tab placement script (`source/patches/help/swap_tabs.py`) · [Earlier atlas builder](../modding/src/help/build_atlas.py) · [Discord symbol source](https://simpleicons.org/)

## Verify on Windows

- Open Interface, Other and Help in sidebar order. Check that the caption, highlight and clickable area line up, and that Help hides the controls from other pages.
- Click the Discord button with a known HTTPS destination. Check the URL with at least two active languages.
- Remove the Help title from both translation sources in a test install and restart. Confirm the full missing-key text on the tab and page heading. Remove the URL separately and check that clicking produces no launch.
