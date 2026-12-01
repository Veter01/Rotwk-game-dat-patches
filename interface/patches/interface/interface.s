.intel_syntax noprefix
.text

.global read_display_preferences
read_display_preferences:
    push edx
    push eax
    push eax
    call load_lobby_color
    add esp, 4
    pop eax
    pop edx
    jmp stock_read_display_pref

.global write_color_preference
write_color_preference:
    mov eax, [esp + 4]
    mov edx, [esp + 8]
    mov ecx, [esp + 12]
    jmp stock_write_display_pref

.global draw_shape_with_theme
draw_shape_with_theme:
    push esi
    push dword ptr [esp + 16]
    push dword ptr [esp + 16]
    push dword ptr [esp + 16]
    push ecx
    call render_lobby_shape
    add esp, 20
    ret 12

.global draw_text_with_theme
draw_text_with_theme:
    push esi
    push dword ptr [esp + 12]
    push dword ptr [esp + 12]
    call render_lobby_text
    add esp, 12
    ret

.global capture_custom_clip
capture_custom_clip:
    mov [esp + 0x24], esi
    mov ecx, edi
    call native_get_apt_value
    jmp native_custom_clip_resume

.global draw_custom_with_theme
draw_custom_with_theme:
    push dword ptr [esp + 0x38]
    push dword ptr [esp + 20]
    push dword ptr [esp + 20]
    push dword ptr [esp + 20]
    push dword ptr [esp + 20]
    call render_lobby_gadget
    add esp, 20
    ret

.global draw_combo_value_image
draw_combo_value_image:
    mov eax, [esi + 0x108]
    jmp .Lvalue_image

.global draw_list_value_image
draw_list_value_image:
    mov eax, [edx + 0x108]
.Lvalue_image:
    cmp dword ptr [render_theme], 0
    je .Ldraw_image
    push ebx
    mov ebx, [render_theme]
    mov dword ptr [render_theme], 0
    .rept 6
    push dword ptr [esp + 28]
    .endr
    call eax
    mov [render_theme], ebx
    pop ebx
    ret 24
.Ldraw_image:
    jmp eax

.global draw_gadget_sentence
draw_gadget_sentence:
    cmp dword ptr [render_theme], 3
    jne native_draw_sentence
    push ebx
    mov ebx, [render_theme]
    mov dword ptr [render_theme], 0
    .rept 4
    push dword ptr [esp + 20]
    .endr
    call native_draw_sentence
    mov [render_theme], ebx
    pop ebx
    ret 16

.global apt_color_with_theme
apt_color_with_theme:
    cmp dword ptr [render_theme], 0
    je stock_apt_color
    cmp dword ptr [render_theme], 3
    jne color_theme
    # Native display strings carry player names, chat and actual list values.
    cmp dword ptr [esp], 0x505cd6
    jne color_theme

.global stock_apt_color
stock_apt_color:
    fld dword ptr [0xbd1920]
    jmp native_apt_color_resume

.global localize_interface_if_missing
localize_interface_if_missing:
    cmp eax, esi
    jne native_text_found
    push edi
    push dword ptr [ebp + 8]
    call interface_translation
    add esp, 8
    test eax, eax
    jz missing_text_fallthrough
    mov ecx, [ebp + 12]
    test ecx, ecx
    je native_text_found
    mov byte ptr [ecx], 1
    jmp native_text_found
missing_text_fallthrough:
    push ebx
    jmp native_text_resume

.section .note.GNU-stack,"",@progbits
