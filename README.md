# ROTWK game.dat patch guides

These guides document the differences between two Windows x86 builds of *The Rise of the Witch-king*. Each feature has its own guide with engine addresses, installation steps and a test to run in the game.

Browse the [feature index](#feature-index) to find the guides by topic. For prebuilt files, see [Releases](https://github.com/Veter01/Rotwk-game-dat-patches/releases). For `lotr.str` entries, see [Languages](Languages/README.md).

## Credits

I'm very grateful to the Edain team for their work, and I'd be glad to see others help them improve ROTWK.

The following changes were adapted from the Edain team's work in [pySAGE](https://github.com/ClementJ18/pySAGE).

- Expanded `CommandSet` capacity from 33 to 64 entries.
- Added support for 60 FPS rendering.
- Added chat shortcuts to copy (`Ctrl+C`), paste (`Ctrl+V`), cut (`Ctrl+X`), and select all text (`Ctrl+A`).
- Raised the faction limit from 14 to 127.
- Enabled opening fortress tabs in replays.
- Fixed a bug that caused the command point cap to disappear during long matches.

| Input | Embedded engine build | SHA-256 |
|---|---|---|
| `Original.zip` → `game.dat` | `2.1.2614.37001` | `b70c58fd522efc81c3e25fed406f8b6d1c7a4158688e6fa501115b4236d81ed0` |
| `GameDataNew.rar` → `game.dat` | `2.1.2614.37001` | `8853bde32ff0be8941b0d53fb6e4845df96df643142451abd3e995c218e0fbee` |

Both inputs are compiled PE32 executables. The version string is shared across the two files and the reference baseline already contains mod patches. The SHA-256 identifies the required baseline for the copy-and-apply commands. File offsets are zero-based. Preferred virtual addresses (VAs) use the PE image base `0x00400000`. Some table rows show only changed bytes inside a larger instruction. Disassemble the full instruction before editing a different build.

## Build a patched game file

1. Extract the matching baseline as `original/game.dat`. Keep a backup of the installed game file. Use Python 3.8 or newer. In PowerShell, run `Get-FileHash original/game.dat -Algorithm SHA256` and compare the result with the first row above.
2. Keep [build_patch.py](build_patch.py) and [patch-data.b64](patch-data.b64) in the same directory.
3. Pass the bundle name listed in the feature guide. The output path must be new. For example

   ```console
   python build_patch.py original/game.dat game.patched.dat replay-pause
   ```

4. To combine features, list their bundles in the same run. Use `all` to install the documented bundles together. Build each combination from the checked baseline. Shared input hooks are applied together for key bindings, camera behavior, frame rate and the delay toggle. The input and structure bundles also install the expanded CommandSet layout from the reference build.
5. Put the generated file in the game installation under the name `game.dat`. Use the original launcher and its matching game assets. For multiplayer checks, use matching builds and relevant game data on participating clients.

The builder checks the baseline hash, checks each old byte range and retains the section RVAs from the reference while assigning raw offsets. A selection of bundles has its own output hash. External APT, localization, map and INI data come from the target mod, where the individual guide calls for them. The two input archives contained only `game.dat`.

**Verification scope.** The byte ranges, section layouts and section contents were checked against the supplied binaries for each bundle, a multi-bundle selection and the full documented set. Gameplay and compatibility tests in the guides are procedures to run in ROTWK. A build with a different SHA-256 needs a port. Match the surrounding routine in a disassembler, recheck its calling convention, object offsets and parser tables, then recalculate hook targets for that build.

## Feature index

For guides with their own build commands, use the input files and SHA-256 checksums specified in each guide.

### Replays

- [Open Heroes and Upgrades tabs in replays](replays/replay-heroes-and-upgrades-tabs.md)
- [Show recorded match chat in replays](replays/record-match-chat-in-replays.md)
- [Pause and resume replays with Ctrl + \]](replays/replay-pause-hotkey.md)

### Interface, hotkeys, and display

- [Restore the builder selection click](interface/builder-selection-click-sound.md)
- [Cycle through all hired builders](interface/cycle-through-all-builders.md)
- [Add Planning Mode and Select All Heroes hotkeys](interface/planning-mode-and-select-all-heroes.md)
- [Keep the camera in place for on-screen builders](interface/builder-camera-visibility.md)
- [Add a Select All Units on Map hotkey](interface/select-all-units-on-map-hotkey.md)
- [Keep resource workers out of the builder hotkey](interface/builder-worker-hotkey-filter.md)
- [Add map search to the lobby](interface/lobby-map-search.md)
- [Add and repair the basic configurable hotkeys](interface/configurable-base-hotkeys.md)
- [Restore camera reset on a middle mouse click](interface/middle-mouse-camera-reset.md)
- [Select and group buildings](interface/select-buildings.md)
- [Expand engine display-mode support](interface/display-mode-support.md)
- [Add missing entries to the resolution settings](interface/resolution-options-list.md)
- [Offer 30 FPS and 60 FPS in Options](interface/frame-rate-options.md)
- [Set Planning Mode to Z and fix the Select All Heroes sound](interface/hotkey-defaults-and-hero-selection-sound.md)
- [Show allied players in one color on the minimap](interface/allied-minimap-colors.md)
- [Switch display modes live and toggle cursor clipping](interface/display-mode-and-cursor-clipping.md)
- [Skip unfinished buildings when selecting matching buildings](interface/finished-building-selection.md)
- [Add a Help tab with a clickable link](interface/options-help.md)
- [Build the in-game Wikipedia and hotkey editor](interface/in-game-wikipedia.md)
- [Display and command bar updates](interface/display-and-command-bar.md)
- [Restore mouse-edge scrolling in windowed mode](interface/windowed-camera-and-cursor-clipping.md)
- [Fit the window and keep display controls valid](interface/window-fit-and-display-crash.md)
- [Restore exclusive fullscreen and lock display mode during a match](interface/fullscreen-and-match-lock.md)
- [Build the Help, interface color, and animated backdrop patches](interface/interface-colors-and-animation.md)
- [Add an Interface color picker](interface/interface-colors.md)
- [Add GIF and MP4 menu backdrops](interface/animated-backdrops.md)
- [Group units on the hero bar](interface/hero-bar-unit-groups.md)
- [Ennorath interface and Wikipedia guides](modding/ennorath-feature-index.md#interface-and-wikipedia)

### Editable APT menus

- [Edit and rebuild the lobby, options, and player-list movies](apt/README.md)
- [Add and localize the Block column in the player list](apt/player-tribute-block-column.md)
- [Match player-list and rule label sizes](apt/player-list-and-rule-labels.md)
- [ROTWK Ennorath Resource Distribution](apt/resource-distribution.md)

### Mod development

- [Add filtering to horde member respawn](modding/filtered-horde-respawn.md)
- [Change a portrait and button image without transforming the unit](modding/portrait-and-button-image-upgrade.md)
- [Block spellbook power-point earnings on selected units](modding/cant-earn-powerpoints.md)
- [Allow mounted special abilities at zero locomotor speed](modding/mounted-special-ability-at-zero-speed.md)
- [Extend lobby faction IDs to 127](modding/faction-limit.md)
- [Raise the upgrade ID limit from 1,152 to 5,120](modding/upgrade-limit.md)
- [Add upgrade triggers to PillageModule](modding/pillage-upgrade-trigger.md)
- [Apply RATE_OF_FIRE to ranged and melee weapon timing](modding/rate-of-fire-for-ranged-and-melee.md)
- [Enable stone auto-harvest for Arnor Stoneworkers](modding/arnor-stone-auto-harvest.md)
- [Replenish hordes with FilteredHordeRespawnBehavior and upgrade requirements](modding/filtered-horde-respawn-behavior.md)
- [Set the CLOUDY color for a special power](modding/cloudy-darkening-factor.md)
- [Check for construction sites when targeting special powers](modding/phantom-structure-check.md)
- [Filter targets for PlayerHealSpecialPower](modding/player-heal-acceptance-filter.md)
- [Prevent duplicate experience and power points during delayed death](modding/delayed-death-experience.md)
- [Set separate production modifiers for resources and units](modding/production-split.md)
- [Enable wall climbing for Corsairs, Goblins, and spiders](modding/wall-climbing.md)
- [Set resource costs for special powers](modding/special-power-money-cost.md)
- [Filter worker harvest sources and drop-off buildings](modding/worker-harvest-filters.md)
- [Remove experience, ranks, and banner carriers](modding/negative-experience.md)
- [ROTWK and Ennorath patch guides](modding/ennorath-build-guide.md)
- [Arnor Stone Auto-Harvest for ROTWK](modding/arnor-stoneworker-gathering.md)
- [Weather effect colors](modding/weather-effect-colors.md)
- [Apply discounts and display mixed upgrade prices](modding/commandbutton-discounts-and-upgrade-prices.md)
- [Package game.dat and game.exe](modding/package-game-dat-and-exe.md)
- [Apply the general damage multiplier to magic](modding/magic-damage-multiplier.md)
- [Set a separate fortress decommission value](modding/fortress-decommission-value.md)
- [Filter damage multipliers by damage type](modding/damage-type-filters.md)
- [Configure fractional XP, Palantir rewards, and kill bounty](modding/fractional-xp-palantir-and-bounty.md)
- [Apply a modifier when a weapon toggle activates](modding/weapon-toggle-modifiers.md)
- [Allow multiple instances of the same modifier](modding/stackable-modifier-lists.md)
- [ROTWK Ennorath Engine Upgrade Two](modding/ennorath-engine-upgrade-two.md)
- [Ennorath feature documentation and Engine Upgrade Three](modding/ennorath-feature-index.md)
- [Ennorath engine upgrades and INI examples](modding/engine-upgrades/README.md)

### WorldBuilder

- [WorldBuilder documentation](worldbuilder/README.md)

### War of the Ring

- [Extend War of the Ring from six to eight players](war-of-the-ring/wotr-eight-player-support.md)
- [Allow War of the Ring multiplayer with more than two participants](war-of-the-ring/wotr-multiplayer-beyond-two-players.md)
- [Allow War of the Ring territory transfers from a non-host player](war-of-the-ring/wotr-territory-transfers-without-host.md)

### Multiplayer

- [Expose the network delay fix in Options](multiplayer/network-delay-toggle.md)
- [Mute a player's messages from the multiplayer player list](multiplayer/mute-player-messages.md)
- [Randomize teams in Skirmish and LAN](multiplayer/random-teams.md)
- [Shared Army Control](multiplayer/shared-army-control.md)
- [Ennorath multiplayer and lobby rule guides](modding/ennorath-feature-index.md#multiplayer-and-lobby-rules)

### Gameplay

- [Support the common unload command for Battlewagons](gameplay/general-unload-for-battlewagons.md)
- [Keep units moving when switching to Defensive Stance](gameplay/defensive-stance-keeps-units-moving.md)
- [Enforce the construction limit](gameplay/enforce-building-limit.md)
- [Restore pikeman retaliation when cavalry tramples them](gameplay/pike-trample-retaliation.md)
- [Toggle autocast for matching selected units](gameplay/group-autocast.md)
- [Fix the tooltip crash seen while training troops](gameplay/training-crash-tooltip-pointer.md)
- [Ennorath gameplay data fixes](modding/ennorath-feature-index.md#gameplay-data-fixes-and-experimental-configurations)

### Diagnostics

- [Ennorath crash fixes and diagnostics](modding/ennorath-feature-index.md#crash-fixes-and-diagnostics)

## Patch builder

Run [build_patch.py](build_patch.py) using the [build steps above](#build-a-patched-game-file).

## Patch data

The builder loads the compressed patch manifest from [patch-data.b64](patch-data.b64).
