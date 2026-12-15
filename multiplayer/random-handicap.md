# Random Handicap lobby rule and timer

**Reference release:** `TestNEWFITCH_Random_Handicap_and_Wiki.zip`

## Purpose

Random Handicap is a standard RTS room rule. Enabling it locks manual handicaps and lets the host configure the timer. The reference patch corrects the lobby controls and the manual handicap passed into the match.

## Lobby behavior

Open **Rules** in a standard RTS room. A new room starts with **Random Handicap** off and the timer set to **5 minutes** (300 seconds), including when it loads an older profile.

| Rule state | Manual handicap controls | Timer control | Manual value passed to the match |
| --- | --- | --- | --- |
| Off | Normal editing permissions apply | Disabled | Value from the player slot |
| On | Disabled for every player slot | Available to the host | Neutral value (`0` in the reference code) |

Set a manual handicap while the rule is off, then enable it. The room can retain that choice for when the host turns the rule off again. The active match receives the neutral manual value through both player initialization paths. The room's rule state drives the controls after an edit, Reset, or an update from the host. A drop-down already open when it loses availability closes, and the input handler rejects late edits to disabled controls.

The input TestNEWFITCH build supplies the timed random effect. The documented hooks establish the default and control availability. The effect's selection algorithm, possible handicap values, and timing of in-match changes require the original effect code or a live match trace.

## Engine implementation

Rule 7 (GameInfo +0x7C) is the independent Random Handicap boolean. Rule 5 is the timer in seconds (300 by default). Keep it independent of other checkboxes, including Shared Control, Random Teams and Alliances and Betrayals.

| Native site | Change |
| --- | --- |
| 0x156F140 | Initialize timer to 300 and the relevant new rule flags to zero on room preference load |
| 0x842B44 / 0x840495 | Disable the manual-handicap control and reject its input while the mode is active |
| 0x986A3C / 0x9867C6 | Enable timer row only with Random Handicap and reject stale edits when off |
| 0x8423DD | Refresh room and timer controls after rule edits, Reset, or host updates |
| 0x627A33 / 0x627F8F | Substitute neutral (zero) manual handicap in both match/player initialization paths |

The room and Rules hooks check their standard RTS layout before changing control state. The match helper zeroes the manual value for GameInfo type `0` with the flag enabled. It also accepts type `-1` when the GameInfo pointer matches the native Skirmish object at `0xDE8930`. Other GameInfo instances keep their manual value. Use the existing lobby synchronization path for the flag and timer.

See [lobby rule persistence](lobby-rule-persistence.md) for the separate Shared Control and Random Teams preferences. The Random Handicap timer belongs to rule 5, while the Random Handicap checkbox belongs to rule 7.

## Test

1. Create a room from a fresh profile and again from a legacy profile. Check the off default, the 5-minute value, and the disabled timer field.
2. Pick a nonzero manual handicap, turn Random Handicap on, and attempt a late edit from an open manual drop-down. Start a match and verify the manual value passed to the player is zero. Repeat through the second player initialization path.
3. Toggle the rule off and verify that the manual selector is available and the timer field is disabled. Start a match with the rule off and check that it uses the slot's manual value.
4. In a two-client lobby, change the timer while the rule is on, toggle the rule, and use Reset. Compare both clients' fields after each transition. Toggle Shared Control and Random Teams independently.
5. Repeat with the native Skirmish GameInfo and check the normal rules and manual values in War of the Ring. Run a live match to verify the timed effect independently of the lobby controls.

## Implementation references

`work/testnewfitch_shared/build.py` (reset default); `work/testnewfitch_handicap/build.py`, hooks.s and verify.py. The release preserves the existing random-handicap engine implementation in the input TestNEWFITCH build.

## Reference implementation excerpt

The assembly below is the actual rule/UI correction for the reference executable. Link it into the target patch section and install the eight jumps listed above only after checking their original instructions. Addresses are executable virtual addresses, not raw offsets.

```asm
.intel_syntax noprefix
.text

.equ RANDOM_HANDICAP, 0x7c
.equ RULES_RANDOM_HANDICAP, 0xa8
.equ RULES_KIND, 0x60
.equ LOBBY_KIND, 0x7c

.global room_defaults
room_defaults:
    mov dword ptr [edx+0x14], 300
    mov dword ptr [edx+0x18], 0
    mov dword ptr [edx+0x1c], 0
    jmp 0x156d364

.global manual_handicap_availability
manual_handicap_availability:
    cmp dword ptr [esi+LOBBY_KIND], 0
    jne .Lshow_manual
    mov edx, [ebp-0x18]
    cmp dword ptr [edx+RANDOM_HANDICAP], 1
    jne .Lshow_manual
    # Close an open list before disabling its parent window.
    push ecx
    call 0x7241a9
    pop ecx
    xor eax, eax
.Lshow_manual:
    push eax
    call 0x7154b3
    jmp 0x842b4a

.global manual_handicap_input
manual_handicap_input:
    mov [ebp-8], eax
    test eax, eax
    jz 0x84049c
    cmp dword ptr [esi+LOBBY_KIND], 0
    jne 0x8404a0
    cmp dword ptr [eax+RANDOM_HANDICAP], 1
    je 0x84049c
    jmp 0x8404a0

.global handicap_timer_availability
handicap_timer_availability:
    cmp ebp, 5*4
    jne .Lshow_timer
    cmp dword ptr [esi+RULES_KIND], 0
    jne .Lshow_timer
    cmp dword ptr [esi+RULES_RANDOM_HANDICAP], 1
    je .Lshow_timer
    test al, al
    jz .Lshow_timer
    push ecx
    call 0x7241a9
    pop ecx
    xor eax, eax
.Lshow_timer:
    push eax
    call 0x7154b3
    jmp 0x986a42

.global handicap_timer_input
handicap_timer_input:
    cmp edi, 5
    jne .Lread_rule
    cmp dword ptr [esi+RULES_KIND], 0
    jne .Lread_rule
    cmp dword ptr [esi+RULES_RANDOM_HANDICAP], 1
    jne 0x9867df
.Lread_rule:
    push edi
    mov ecx, esi
    call 0x9866d9
    jmp 0x9867ce

.global rules_changed
rules_changed:
    # This callback is shared by edits, Reset, and rules received from the host.
    push esi
    mov esi, ecx
    push dword ptr [esp+12]
    push dword ptr [esp+12]
    call 0x8421e0
    cmp dword ptr [esi+LOBBY_KIND], 0
    jne .Lrules_done
    cmp dword ptr [esp+8], 7
    je .Lrefresh_handicap
    cmp dword ptr [esp+8], 10
    jne .Lrules_done
.Lrefresh_handicap:
    mov byte ptr [esi+0x2b9], 1
    lea ecx, [esi+0xd0]
    push eax
    movzx eax, byte ptr [ecx+0x88]
    push eax
    call 0x9869e9
    pop eax
    mov [esi+0x158], al
    pop eax
.Lrules_done:
    pop esi
    ret 8

# These are the two native paths that transfer a GameSlot's handicap to the
# in-game player. Keep the saved manual choice in the room when it is locked.
.global match_start_handicap
match_start_handicap:
    mov ecx, [ebp-0x14]
    call starting_handicap
    push eax
    mov ecx, 0xda2f7c
    jmp 0x627a3b

.global match_rebuild_handicap
match_rebuild_handicap:
    mov ecx, [ebp-0x20]
    call starting_handicap
    push eax
    mov ecx, 0xda2f7c
    jmp 0x627f97

starting_handicap:
    mov eax, [esi+0x20]
    cmp dword ptr [ecx+RANDOM_HANDICAP], 1
    jne .Lhandicap_done
    cmp dword ptr [ecx+0x5c], 0
    je .Lneutral_handicap
    cmp dword ptr [ecx+0x5c], -1
    jne .Lhandicap_done
    cmp ecx, dword ptr [0xde8930]
    jne .Lhandicap_done
.Lneutral_handicap:
    xor eax, eax
.Lhandicap_done:
    ret
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
