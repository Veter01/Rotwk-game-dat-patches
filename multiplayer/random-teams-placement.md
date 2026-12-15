# Random Teams and grouped starting positions

**Reference:** ROTWK 2.02 with the Random Teams implementation from Veter01's RotwkFix202. Addresses are from the build described in the original `Случайные команды Исправление.txt` notes.
See the [Random Teams build guide](random-teams.md) for the earlier team assignment patch.

## Lobby behavior

Enable **Random Teams** in **Rules** before the host starts the match. The existing draw creates two teams. Players with a manually selected starting position keep their spot. The host fills slots set to **Random** using the map's starting-point coordinates and keeps teammates on the same side when the selected positions allow a split.

| Lobby or map | Placement |
| --- | --- |
| Two start points | One point per team |
| Six start points in a full 3v3 | Three points on each side |
| Unequal teams | The larger team gets the larger side |
| 2v2 on an eight-point map | Place the teams on separate sides of the map |
| Manually selected points | Use them as constraints when choosing the split |
| Rule off | Use the stock placement path |

The rule caption uses `RULE:RandomTeams` in the active `lotr.str`.

```text
RULE:RandomTeams
  "Random Teams"
END
```

See [lobby rule persistence](lobby-rule-persistence.md) for how the rule is stored and how older profiles start with it off.

## Host-side placement

The original team draw assigns team IDs. The later `populateRandomStartPosition` routine at `0x62D7EA` can scatter teammates because it allocates points in slot order and never revisits earlier choices. The reference patch wraps the call at `0xF4E296`.

1. Call the existing team draw and check the existing enable flag.
2. Read the map's start points using the game's map data. Use their coordinates to find the straight-line split that best separates the points and fits the teams and their fixed slots.
3. Assign the sides at random when both assignments fit. Use the side with greater capacity for the larger team when sizes differ.
4. Pick a random open point for the first unplaced player on each side and place subsequent teammates close to their team.
5. Commit the resolved slots before the host sends match settings. The positions travel in the same fields as manually picked points. If map data or slot assignments are invalid, leave the original placement path available.

## Verification

The original report records an offline harness run of 41,409 lobbies on 303 ROTWK 2.02 maps. For the reported full-map cases, it found a side for each team. It also found 502 cases where fixed slots made a clean split impossible and verified that manual picks were preserved. LAN, online, and Skirmish still need live checks for this patch.

Check full 2v2, 3v3 and 4v4 lobbies, uneven teams, and a 2v2 on a larger map. Include mixed manual and Random slots. Compare assigned starts on the host and client. Run with the rule off, and cancel or fail a launch to check whether the resolved positions remain visible in the lobby.
