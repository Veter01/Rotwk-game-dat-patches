# Independent persistence of multiplayer lobby rules

**Reference release:** `Ennorath_Lobby_Rules_Persistence.zip`

## Problem

The legacy RTS preferences format shares field positions with stock battle-choice/auto-resolve values. Treating those old values as new booleans can enable Shared Control or Random Teams unexpectedly, or make unrelated switches appear coupled.

## Implementation

Preserve the native ten-integer prefix of the Rules preference string. For standard RTS (rule type zero), append two explicit booleans for Shared Control and Random Teams. In memory, those options use slots 8 and 9; on disk, keep the old values in legacy positions 8 and 9 and store the flags as the extension.

```text
<10 existing integer fields> <shared-control 0|1> <random-teams 0|1>
```

This is a serialized layout description, not a complete preference value. Do not copy fabricated legacy numbers into a user's Options file.

When loading, first call the native parser, then initialize the two flags to zero. Accept the extension only if all ten prefix numbers and both boolean values parse successfully. A legacy-only profile does not implicitly opt into the new rules. When writing, preserve the previous legacy battle-choice and auto-resolve values, append the explicit flags and use native serialization unchanged for non-RTS lobby modes.

Later additions use their own rule IDs. Diplomacy uses 6, [Random Handicap](random-handicap.md) uses 7, and its timer uses 5. The preferences extension described here stores rules 8 and 9. See [Random Teams placement](random-teams-placement.md) for what happens at match launch.

## Test

Load a legacy profile, then toggle each flag independently and restart. Try invalid/missing extension values. Compare host/client rule state, Reset, Random Teams selection, and War of the Ring settings. Toggling one rule must not toggle another.

## Implementation references

`work/lobby_rules/preferences.c`, hooks.s, build.py, verify.py. Earlier docs: patches/multiplayer/random-teams.md and shared-army-control.md.

## Reference implementation excerpt

The load/write routines below use the original preference and native serialization helpers; they require the accompanying integer parser and preference lookup helpers.

```c
void read_lobby_rules(const char *text, int *rules, const char *preferences)
{
    native_parse_rules(text, rules);
    if (*(const int *)(preferences + 0x14) != RTS_RULES)
        return;

    // The tenth-field format is ambiguous: old mods and stock use the same positions.
    // Only the explicit extension can enable either option on a new lobby.
    rules[SHARED_CONTROL] = 0;
    rules[RANDOM_TEAMS] = 0;

    int legacy[LEGACY_RULE_COUNT], share, random;
    const char *tail = read_legacy_prefix(text, legacy);
    if (tail && read_number(&tail, &share) && read_number(&tail, &random) &&
        (unsigned)share <= 1 && (unsigned)random <= 1) {
        rules[SHARED_CONTROL] = share;
        rules[RANDOM_TEAMS] = random;
    }
}

void write_lobby_rules(const int *rules, AsciiString *output, char *preferences)
{
    if (*(const int *)(preferences + 0x14) != RTS_RULES) {
        native_serialize_rules(rules, output);
        return;
    }

    int legacy[LEGACY_RULE_COUNT];
    const char *tail = read_legacy_prefix(previous_rules(preferences), legacy);
    if (!tail) {
        legacy[8] = -1;
        legacy[9] = -1;
    }
    // RTS uses these two slots in memory for the mod flags. On disk they retain
    // BattleChoice and AutoResolveType from the original ten-field prefix.
    for (unsigned index = 0; index < 8; ++index)
        legacy[index] = rules[index];
    native_serialize_rules(legacy, output);

    // The engine serializer emits a space after the last original value.
    const char suffix[] = { '0' + (rules[SHARED_CONTROL] == 1), ' ',
                            '0' + (rules[RANDOM_TEAMS] == 1) };
    append_string_bytes(output, suffix, sizeof(suffix));
}
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
