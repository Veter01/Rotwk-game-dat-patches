# 5. Check experience transfer from transported hordes

[Guide index](../README.md) · [Existing extensions](Existing-Extensions.md)

**Editor status** · The supplied editor already recognizes `HordeTransportContain` and `PASS_EXPERIENCE_TO_CONTAINER`. This item describes a gameplay bug. The editor patch leaves its working syntax intact.

## Verify the editor definition

1. Use a copy of a working transport with `HordeTransportContain`. Keep its capacity, accepted types, slots and existing passenger definition.
2. On the transported horde, append `PASS_EXPERIENCE_TO_CONTAINER` to the existing `KindOf` line. Keep the other flags. Replacing the complete line can change what the object is allowed to do.
3. Confirm the editor's flag list contains this exact spelling. In this input the string is at `0x01E94ADC`. The host must recognize the horde as a valid passenger before an XP test is meaningful.
4. Load the mod and place the transport and horde on a test map. Save a copy and reopen it.

## Test the game-side behavior

Use one carrier with an individual passenger and a second with a transported horde. Record starting XP and have the passengers defeat equivalent targets. Keep the carriers from attacking so their own kills cannot affect the result.

| Case | What to verify in the game |
| --- | --- |
| Individual passenger with the flag | Establish the existing transfer behavior. |
| Transported horde with the flag | The intended carrier receives the eligible XP once. |
| Same horde without the flag | The flag-dependent transfer is absent. |
| Horde after unloading | The old carrier stops receiving its XP. |

If only the horde fails, inspect the game's experience award path. Determine whether the immediate recipient is a member, the horde or a transport. Resolve the owning horde and its current transport before crediting the carrier. Avoid awarding the same kill through both the member and the horde. This is a diagnostic plan for the runtime developer. No XP-award code in `game.dat` was changed by the editor patch.
