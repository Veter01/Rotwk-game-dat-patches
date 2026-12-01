.intel_syntax noprefix
.text

.global start_game_with_backdrops
start_game_with_backdrops:
    call prewarm_backdrops
    jmp stock_game_main

.global tick_video_cleanup
tick_video_cleanup:
    call stock_display_tick
    jmp menu_video_idle

.section .note.GNU-stack,"",@progbits
