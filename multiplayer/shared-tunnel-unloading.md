# Unload shared allied mines and tunnel networks

**Reference release:** `TestNEWFITCH_Tunnels_and_Wiki_Fix.zip`

## Purpose

Allow authorized shared-control players to unload passengers from an ally's mine or tunnel, including armed mines whose AIUpdate is used to fire arrows.

## Engine implementation

Use the native sender-based grant resolver for explicit exit-container commands at 0x77ACE0 (call to 0xF513DB). On the “first passenger” fallback (EXIT_CONTAINER with no explicit passenger ID), authenticate the selected TunnelContain's owner against the requesting sender/grant before selecting a passenger. Use the actual chosen tunnel for the authorization, not a loose local player pointer. The fallback hook is at 0x77AD3F.

For evacuation, prioritize a valid TunnelContain when the object also has an AIUpdate. Native logic previously routed armed mines through the AI evacuation branch, preventing the tunnel's normal unload-all logic. Hook 0x7725FA to check the contain vtable (0xC5DCE0 in this reference build) before choosing the path.

This does not grant the player control over hostile/unauthorized tunnels. Retain the normal command behavior for other kinds of containers.

## Test

Have an ally put troop battalions in a tunnel and grant shared control. Unload a particular passenger, use the generic first-passenger command, then unload all. Test armed and unarmed mines. Revoke the grant and repeat (commands must be rejected). Check the owner can still unload normally.

## Implementation references

`work/testnewfitch_followup/hooks.s` (allowed_tunnel_fallback, evacuate_tunnel) and build.py.

## Reference implementation excerpt

These are the two reference tunnel hooks. Resolve tunnel_contain to 0xC5DCE0 and shared_order_owner to 0xF513DB for this exact build.

```asm
allowed_tunnel_fallback:
    cmp DWORD PTR [ecx], tunnel_contain
    jne native_exit_first
    mov ecx, [ebp+8]
    call shared_order_owner
    cmp eax, [ebp-0x14]
    jne 0x0077cfe6
    mov ecx, [esi]
native_exit_first:
    mov eax, [ecx]
    push 1
    call DWORD PTR [eax+0x84]
    jmp 0x0077ad49

# Mines and tunnels can have an AIUpdate to fire arrows. Exit all still
# belongs to their TunnelContain, as it does for an unarmed mine.
evacuate_tunnel:
    mov esi, [eax+0x260]
    test esi, esi
    jz native_evacuate
    mov ecx, [eax+0x258]
    test ecx, ecx
    jz native_evacuate
    cmp DWORD PTR [ecx], tunnel_contain
    jne native_evacuate
    mov ecx, [eax+4]
    jmp 0x0077268b
native_evacuate:
    test esi, esi
    mov ecx, [eax+4]
    jmp 0x00772605
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
