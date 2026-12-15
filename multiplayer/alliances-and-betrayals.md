# Dynamic alliances and betrayals

**Reference release:** `Ennorath_Diplomacy_Tabs_Style_Fix.zip; later TestNEWFITCH releases`

## Purpose

Add an optional free-for-all diplomacy mode in which players can negotiate, accept, decline and break alliances during a match rather than using fixed pre-match teams.

## Players and host

- In the room's Rules panel, enable Alliances and Betrayals (off by default). The room clears previously chosen teams and prevents team selection while this mode is on.
- During the match, open Players -> Alliances to find another player and send an invitation or break an existing alliance.
- Open Invitations to accept or decline incoming requests. The roster includes AI seats for visual/testing purposes; the reference test supports a synthetic bot invitation (not an autonomous negotiation AI).
- Accepted alliances change relations in both directions. Breaking one restores hostility. The mode also supports announcement banners and vision updates; see the linked guides.
- Leave the rule disabled to retain ordinary team-game behavior.

## Engine integration

Use dedicated boolean rule 6 (GameInfo +0x78). Only activate it in supported RTS games. Normalize the room's occupied player slots to team -1 via the host's normal team-setting path. Do not use the team selector as a second way to change alliances.

Maintain two per-player bitsets (requests and active alliances), indexed by the engine's player index; the reference uses a capacity of 20 engine players and eight lobby seats. Reset these tables at match initialization. Validate sender, target, state, duplicates, active status, and game mode on the synchronized simulation path.

The native implementation transports a tagged control payload through the existing donation message (0x466), disambiguated by 0x44490000. Its three integer arguments are sender index, tag plus action and target, and zero; intercept only the tagged form and preserve normal resource donations. Actions are invite=1, accept=2, decline=3, break=4, bot-test invitation=5. Only accept can establish a mutually recognized alliance; decline only clears a request. Breaking requires an actual existing negotiated alliance and clears shared-control grants between the pair.

Call the native player and team relationship functions in both directions (0x6AEA95 / 0x6AEAC0). Do not implement diplomacy as a local-only UI effect.

## UI, assets and localization

Install the matching game.dat, apt/mpgamesetup.big, apt/playertribute.big, localization and beacon/notification addon from the same reference branch. The lobby checkbox belongs beside the existing room rules (right of Created Heroes in the final layout). Player list pages use two new APT tabs; see [Diplomacy pages](diplomacy-player-tabs.md).

## Test

Use three clients: invite, decline, accept, break, repeat. Check against enemy and allied attack targeting, minimap vision, shared control, announcements, and unchanged donation handling. Test observer/defeated players, duplicate requests and room reset. All clients should run the same engine and assets.

## Implementation references

`work/diplomacy/diplomacy.c`, hooks.s, movies.py, build.py, verify.py. See [vision](diplomacy-shared-vision.md) and [notifications](diplomacy-notifications.md). Runtime save/load and replay reconstruction need separate testing.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
