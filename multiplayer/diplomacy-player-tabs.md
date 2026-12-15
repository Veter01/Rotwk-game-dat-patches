# Alliances and Invitations player-list tabs

**Reference release:** `Ennorath_Diplomacy_Tabs_Style_Fix.zip`

## Purpose

Integrate the diplomacy panels into the existing Players dialog, using readable roster rows and working per-player actions.

## APT and engine integration

1. Extract the matching apt/playertribute.big. Extend the Players movie with AlliancesPage and InvitationsPage, and add tabs beside Data and Distribution. Keep the data and distribution paths unchanged.
2. Reuse the game's existing table styling: opaque dark background, thin grid lines, white headings, columns centered where appropriate. Display player names and factions in their chosen seat colors. Keep buttons' text and geometry proportional.
3. Populate the Allies page with the current active roster in the same order as the Data tab, including supported AI slots. No action button is needed for the local seat. The action state is offer, pending, reply, allied, or idle; invitations contain sender and faction, Accept/Decline controls.
4. Store the player index independently of the visible row. Update each Row clip by native UI callback (the reference calls DipRow with state, ID and color).
5. Initialize unused text fields to blank strings, supply localization keys for static labels, and clear unused row actions before rendering to avoid brief MISSING placeholders when entering a page.
6. Make each tab select a specific page. Do not use a generic “advance frame” operation for a repeat click; a second click on a selected tab must not jump to the next page or to Data.

The native callback routes dpT refresh events and dp1–dp5 actions through validated player indices; row coloring uses the engine's player color at offset 0x2A0. The movie's callback and native code must agree on clip paths, scope and accepted parameters.

## Test

Open Data, Distribution, Alliances and Invitations in any order, including repeated/double-clicks. Use an eight-seat room with bots, an incoming request, a pending outgoing request and an accepted alliance. Check all names/factions, action availability, empty rows and text contrast; verify no missing strings or stale buttons.

## Implementation references

`work/diplomacy/movies.py`, diplomacy.c (diplomacy_rows, render_row, diplomacy_ui), build.py. Earlier style/roster releases were iterative; use the complete final movie from the matching branch, not standalone old tabs.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
