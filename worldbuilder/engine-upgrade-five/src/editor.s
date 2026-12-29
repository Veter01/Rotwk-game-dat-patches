# Freestanding i386, GNU as syntax. Addresses are resolved by build.py.
# Calls to editor routines use PC-relative branches. Data addresses receive
# IMAGE_REL_BASED_HIGHLOW records from R_386_32 in the intermediate ELF.
.intel_syntax noprefix
.text

# Preserve every previous registration before adding the new one.
.global register_ability
register_ability:
    push ebp
    mov ebp, esp
    push esi
    mov esi, ecx
    push [ebp+28]
    push [ebp+24]
    push [ebp+20]
    push [ebp+16]
    push [ebp+12]
    push [ebp+8]
    call prior_registration
    push 0
    mov ecx, esp
    push offset ability_name
    call read_name
    push 1
    push eax
    push 0
    push 0
    push offset construct_ability
    push offset generic_activation
    mov ecx, esi
    call register_module
    mov ecx, esp
    call destroy_name
    add esp, 4
    pop esi
    pop ebp
    ret 24

construct_ability:
    push esi
    push ABILITY_SIZE
    call allocate
    add esp, 4
    mov esi, eax
    test esi, esi
    jz 1f
    mov ecx, esi
    call initialize_data
    mov dword ptr [esi+8], 0
    push edi
    lea edi, [esi+0x38]
    xor eax, eax
    mov ecx, (ABILITY_SIZE-0x38)/4
    cld
    rep stosd
    pop edi
    mov ecx, [esp+8]
    test ecx, ecx
    jz 1f
    push offset bind_ability
    push esi
    call parse_bound
1:  mov eax, esi
    pop esi
    ret

bind_ability:
    mov ecx, [esp+4]
    push 0
    push offset ability_fields
    call bind_table
    ret

# An optional FX or modifier can have no payload. Stop at this line's end.
optional_tokens:
    push esi
    mov esi, [esp+8]
1:  push 0
    mov ecx, esi
    call next_token
    test eax, eax
    jnz 1b
    pop esi
    ret

# Original weapon call convention: ECX=INI, [esp+4]=weapon, [esp+8]=table.
# Use the editor's two-table mechanism. The native table always has priority.
weapon_block:
    push ebp
    mov ebp, esp
    push esi
    mov esi, ecx
    sub esp, 0x84
    mov ecx, esp
    call clear_chain
    mov ecx, esp
    push 0
    push [ebp+12]
    call bind_table
    mov ecx, esp
    push 0
    push offset weapon_fields
    call bind_table
    mov eax, esp
    push eax
    push [ebp+8]
    mov ecx, esi
    call parse_chain
    add esp, 0x84
    pop esi
    pop ebp
    ret 8

# Field reader, cdecl. Use a private destination for the nested block.
# Weapon memory and the editor's damage nugget list are never written here.
parse_nugget:
    sub esp, 16
    xor eax, eax
    mov [esp], eax
    mov [esp+4], eax
    mov [esp+8], eax
    mov [esp+12], eax
    mov ecx, [esp+20]
    mov edx, esp
    push offset nugget_fields
    push edx
    call parse_single
    add esp, 16
    ret

# Extend the standard draw binder. The original Table pointer is preserved.
bind_draw:
    push esi
    mov esi, ecx
    push [esp+12]
    push [esp+12]
    call bind_table
    mov ecx, esi
    push 0
    push offset draw_fields
    call bind_table
    pop esi
    ret 8

# BirthFadeAdditive occupies 0x154. Initialize its three padding bytes too.
clear_draw:
    mov dword ptr [edx+0x154], 0
    ret

# A tagged 16-bit index lives in the existing three-byte gap at +0x155.
# Immutable (scale, x, y, z) records allow copies to be overridden independently.
# get_pose: EDX points at the three-byte field, EAX returns a record or null.
get_pose:
    xor eax, eax
    cmp byte ptr [edx+2], 0xA6
    jne 1f
    movzx eax, word ptr [edx]
    test eax, eax
    jz 1f
    cmp eax, dword ptr [pose_count]
    ja 2f
    shl eax, 4
    add eax, offset poses
1:  ret
2:  xor eax, eax
    ret

# cdecl(INI*, object, address_of_tag, kind), kind 0=scale, 1=offset.
read_pose:
    push ebp
    mov ebp, esp
    push esi
    push edi
    push ebx
    sub esp, 16
    mov ebx, esp
    mov edx, [ebp+16]
    call get_pose
    test eax, eax
    jz 1f
    mov esi, eax
    mov edi, ebx
    mov ecx, 4
    cld
    rep movsd
    jmp 2f
1:  mov dword ptr [ebx], 0x3f800000
    mov [ebx+4], eax
    mov [ebx+8], eax
    mov [ebx+12], eax
2:  push 0
    cmp dword ptr [ebp+20], 0
    jne 3f
    push ebx
    push 0
    push [ebp+8]
    call read_float
    jmp 4f
3:  lea eax, [ebx+4]
    push eax
    push 0
    push [ebp+8]
    call read_vector
4:  add esp, 16
    # Ignore nonpositive scale and non-finite data in the preview.
    cmp dword ptr [ebx], 0
    jle 9f
    mov ecx, 4
5:  mov eax, [ebx+ecx*4-4]
    and eax, 0x7f800000
    cmp eax, 0x7f800000
    je 9f
    loop 5b
    mov edx, [pose_count]
    mov eax, edx
    cld
6:  test eax, eax
    jz 7f
    mov edi, eax
    shl edi, 4
    add edi, offset poses
    mov esi, ebx
    mov ecx, 4
    repe cmpsd
    je 8f
    dec eax
    jmp 6b
7:  cmp edx, 65535
    jae 9f
    lea eax, [edx+1]
    mov edi, eax
    shl edi, 4
    add edi, offset poses
    mov esi, ebx
    mov ecx, 4
    rep movsd
    mov [pose_count], eax
8:  mov edx, [ebp+16]
    mov [edx], ax
    mov byte ptr [edx+2], 0xA6
9:  add esp, 16
    pop ebx
    pop edi
    pop esi
    pop ebp
    ret

# Intercept only the five W3D calls that build a temporary 3x4 draw matrix.
# Complete WorldBuilder's original transform before applying local adjustments.
draw_transform:
    push esi
    push edi
    mov edi, ecx
    mov esi, [esp+12]
    push esi
    call base_transform
    mov edx, [edi+4]
    test edx, edx
    jz 4f
    add edx, 0x155
    call get_pose
    test eax, eax
    jz 4f
    mov ecx, 3
1:  cmp dword ptr [eax], 0x3f800000
    je 2f
    .irp col, 0,4,8
        fld dword ptr [esi+\col]
        fmul dword ptr [eax]
        fstp dword ptr [esi+\col]
    .endr
2:  fld dword ptr [esi]
    fmul dword ptr [eax+4]
    fld dword ptr [esi+4]
    fmul dword ptr [eax+8]
    faddp
    fld dword ptr [esi+8]
    fmul dword ptr [eax+12]
    faddp
    fadd dword ptr [esi+12]
    fstp dword ptr [esi+12]
    add esi, 16
    loop 1b
4:  pop edi
    pop esi
    ret 4

.bss
.balign 16
poses: .zero 65536*16
pose_count: .zero 4
.text
