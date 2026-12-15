# Ennorath / ROTWK — feature documentation

English, feature-by-feature documentation for the Ennorath modification. These guides describe the native game.dat changes, INI extensions, APT/UI changes, localization and regression tests in the inspected project work. The original ENGINE_UPGRADE_THREE_Fatalist.docx is covered by nine dedicated guides (see below).

## How to use this documentation

Each guide records the reference release, configuration or user workflow, native/asset changes, validation checklist and implementation references. Paths beginning with work/ are the source locations in the original development workspace; those sources and release ZIP binaries are not included here. The exact snippets included in selected guides are excerpts; they are not a complete porting toolchain.

## Build compatibility and testing

- game.dat in the saved archives is a customized 32-bit PE. All hexadecimal hook addresses in these guides are virtual addresses for their stated reference build, not raw file offsets or universal ROTWK addresses. Confirm the input build and original machine bytes before changing anything. When porting, rediscover addresses and calling conventions, relocate code and data, and update section alignment and image size. Preserve unrelated patches.
- Native builders typically append aligned compiled x86 code into the existing .wikisor patch section and update PE metadata. The development toolchain used Python 3, 32-bit GCC, GNU assembler/linker/objcopy, a BIG archive reader/writer, and APT assembler/decompiler helpers. The verify scripts check byte anchors, table references, archive integrity and/or selected emulated engine paths. They are not a substitute for testing the full game.
- Restore a clean backup before using a different build branch. Install the matching game.dat and the relevant BIG/APT/localization resources as one revision. Do not mix earlier test archives with the final TestNEWFITCH branch just because filenames match. The gameplay and data demonstrations were built from separate inputs; the latest CrashLogs archive is not evidence that every earlier gameplay change is inside it.
- INI fragments are intended for existing definitions; illustrative object/upgrade identifiers must be replaced with actual definitions. Demonstration balance values are clearly identified. Never treat a temporary test preset (especially peasants, critical FX, or extra fortress income) as a production balance recommendation.
- Multiplayer clients should use the same compatible executable and data. Test synchronization, reconnect/save/replay behavior where applicable and ordinary non-modified commands. Live testing is not newly performed for these documentation files; earlier reported bugs and subsequent fixes are distinguished throughout.

## Engine Upgrade Three (original DOCX)

1. [Rank-based decommission rewards](decommission-reward-by-rank.md)
2. [Upgrade transfer on mounted/unmounted replacement](mounted-upgrade-transfer.md)
3. [Per-draw visual scaling with W3DScale](w3d-draw-scale.md)
4. [Horde replacement with ToggleMountedSpecialAbilityUpdate](horde-mounted-transformation.md)
5. [Upgrade-triggered automatic resource income](upgrade-triggered-auto-deposit.md)
6. [Mutually exclusive upgrades](forbidden-upgrades.md)
7. [Rank-based critical strikes and critical-only weapon nuggets](critical-strike-behaviour.md)
8. [Passive and area-based experience gain](passive-experience-effect.md)
9. [Forced enemy targeting with TauntEnemySpecialPower](taunt-enemy-special-power.md)

## Feature index

### Interface and Wikipedia

- [Configurable basic game hotkeys](../interface/basic-hotkeys.md)
- [Formation and alternate Palantir commands in the wiki](../interface/formation-and-palantir-switches.md)
- [Formations and Volley in the group Palantir](../interface/group-palantir-formations-and-volley.md)
- [Team colors on the minimap](../interface/team-minimap-colors.md)
- [Localized Options Help and Discord link](../interface/options-help-localization.md)
- [Cast allied-object abilities on hero portraits](../interface/hero-portrait-targeting.md)
- [Ennorath in-game Wikipedia](../interface/ennorath-wikipedia.md)
- [Builder/building selection shortcuts and attack-move filtering](../interface/selection-and-attack-move.md)
- [Faction catalog, artwork and command-card maintenance](../interface/wikipedia-catalog-and-art.md)
- [Costs, recruitment sources and command points in Wikipedia](../interface/wikipedia-costs-and-command-points.md)
- [Editable command hotkeys, tooltips and duplicate bindings](../interface/wikipedia-hotkeys.md)
- [Main-menu Wikipedia entry and repeatable navigation](../interface/wikipedia-main-menu.md)
- [Interactive spellbook trees and localized spell details](../interface/wikipedia-spell-trees.md)

### Multiplayer and lobby rules

- [Dynamic alliances and betrayals](../multiplayer/alliances-and-betrayals.md)
- [Alliance, betrayal and invitation notifications](../multiplayer/diplomacy-notifications.md)
- [Alliances and Invitations player-list tabs](../multiplayer/diplomacy-player-tabs.md)
- [Refresh shared vision when alliances change](../multiplayer/diplomacy-shared-vision.md)
- [Independent persistence of multiplayer lobby rules](../multiplayer/lobby-rule-persistence.md)
- [Random Handicap lobby rule and timer](../multiplayer/random-handicap.md)
- [Random Teams and grouped starting positions](../multiplayer/random-teams-placement.md)
- [Resource distribution to allies](../multiplayer/resource-distribution.md)
- [Shared control of allied units, structures and upgrades](../multiplayer/shared-army-control-extensions.md)
- [Control groups containing shared allied units](../multiplayer/shared-control-groups.md)
- [Unload shared allied mines and tunnel networks](../multiplayer/shared-tunnel-unloading.md)
- [Typed tactical beacons and minimap markers](../multiplayer/typed-ally-beacons.md)

### Engine extensions and INI configuration

- [Rank-based critical strikes and critical-only weapon nuggets](critical-strike-behaviour.md)
- [Rank-based decommission rewards](decommission-reward-by-rank.md)
- [Mutually exclusive upgrades](forbidden-upgrades.md)
- [Horde replacement with ToggleMountedSpecialAbilityUpdate](horde-mounted-transformation.md)
- [Upgrade transfer on mounted/unmounted replacement](mounted-upgrade-transfer.md)
- [Charge special-power money cost when cooldown begins](paid-special-power-on-cooldown.md)
- [Passive and area-based experience gain](passive-experience-effect.md)
- [Forced enemy targeting with TauntEnemySpecialPower](taunt-enemy-special-power.md)
- [Upgrade-triggered automatic resource income](upgrade-triggered-auto-deposit.md)
- [Per-draw visual scaling with W3DScale](w3d-draw-scale.md)
- [Weapon switch modifiers applied only to the active weapon mode](weapon-switch-state-modifiers.md)

### Gameplay data fixes and experimental configurations

- [Boromir Horn of Gondor animation repair](../gameplay/boromir-horn-animation.md)
- [Erestor’s Wisdom: farm production and targeted building upgrades](../gameplay/erestor-wisdom.md)
- [Faramir critical-hit visual effect correction](../gameplay/faramir-critical-hit-fx.md)
- [Preserve Gondor fortress base income with Grand Harvest](../gameplay/fortress-base-income.md)
- [Passive experience for Gondor swordsmen](../gameplay/gondor-swordsmen-passive-xp.md)
- [Respect individual building level during grouped recruitment](../gameplay/grouped-building-recruitment.md)
- [Gunbatar weapon-switch damage correction](../gameplay/gunbatar-damage-fix.md)
- [Testing level-gated peasant conversion](../gameplay/peasant-horde-transformation-test.md)
- [Radagast passive experience and mounted rank progression](../gameplay/radagast-passive-xp.md)
- [Restore normal regular-troop experience requirements](../gameplay/regular-troop-rank-threshold.md)
- [Restore combat power-point feed for regular troops](../gameplay/troop-power-point-feed.md)

### Crash fixes and diagnostics

- [Store native crash dumps in a CrashLogs folder](../diagnostics/crashlogs-folder.md)
- [Guard nearest-AI candidate lookup against missing interfaces](../diagnostics/nearest-ai-candidate-crash.md)
- [Fix crash when updating hidden player rows](../diagnostics/player-tribute-crash.md)

## Reference executable fingerprints

These are SHA-256 values of the game.dat member, calculated from the retained release archives. They identify selected checkpoints; they do not imply that different archives are interchangeable.

| Archive | SHA-256 of game.dat |
| --- | --- |
| `Ennorath_Command_Points_Complete.zip` | `196ebc4b60ef77408ed82ff697113c621d32101df47e9b19ed11be2e4daaa2c1` |
| `Ennorath_Engine_Upgrade_Three_Test.zip` | `77e2253cb88422ee83de5dc98c48f92add5cbd20806977ffad26aae2a72d3110` |
| `Ennorath_Weapon_Switch_and_Paid_Cooldown_Test.zip` | `af3a0164a5d0391198d6f747bd8b7fd1b0c2d5c28d6f22dc29103a47e9ee30d5` |
| `Ennorath_Test_Build_Repairs.zip` | `a7b511d732fb01a35a716b99d660da70ab3caa98ddfd1a7129cf9d6e33532921` |
| `Ennorath_Gondor_Swordsmen_Passive_XP.zip` | `563b5b2e8966f7672eb20451dbd91e72afbdbc7d121a56d93b6233e1acfa73cc` |
| `Ennorath_Erestor_Wisdom_Fix.zip` | `129b7b0b40b34bdcded62842f25c582f55f2abceb9cffc19b8724f7a63e4ad77` |
| `Ennorath_Diplomacy_and_Hook_Beacon.zip` | `187dec03e0cae133eb8c91cb0e1dec5db3c3467013975b1e6d55426be3e238ba` |
| `TestNEWFITCH.zip` | `9c46fdef6976311c8025278d5ae3e44763d2373d56aa09aafc8a94b324743b1b` |
| `TestNEWFITCH_Shared_Control.zip` | `5a272698897915dcddf6ab4e37f81192af7b4c7e5fa254157b57e6f37daac4cd` |
| `TestNEWFITCH_Tunnels_and_Wiki_Fix.zip` | `1ff338838eb99259830438e33f1d7ec7dadb8f21472cd1f52d3a0cb0001fe74f` |
| `TestNEWFITCH_Random_Handicap_and_Wiki.zip` | `e5480cd082a2ff07f8f232580a28aa26a698e93ff4f51c5489c34663f80c6dcf` |
| `TestNEWFITCH_CrashLogs.zip` | `81fb7f8a167b7002a13cd60ce186ce929773160d8d5b7093825c991996982551` |
