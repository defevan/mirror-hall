; Free-roaming Mirror Hall, Game Boy Color only. Stock actions and loader retained.
screen:
    ld hl,sp+2
    ld a,[hl+]
    ld [page_start],a
    ld a,[hl]
    ld [page_start+1],a
    ld hl,sp+0
    ld a,[hl]
    ld [page_end],a
    ld hl,sp+4
    ld a,l
    ld [name_ptr],a
    ld a,h
    ld [name_ptr+1],a
    ld a,[$bc8e]
    or a
    jr z,dirty_screen
    call prepare_room
    call set_layout
    ld a,[page_start]
    ld [item_idx],a
    ld a,[page_start+1]
    ld [item_idx+1],a
    xor a
    ld [slot],a
build_room:
    ld a,[item_idx]
    ld hl,page_end
    cp [hl]
    jr z,full_portals_done
    call get_entry
    jp nz,$a88f
    call name_address
    ld de,228
    add hl,de
    ld c,$14
    bit 4,[hl]
    jr z,room_kind
    ld c,$19
room_kind:
    ld a,[slot]
    call cell_pos
    call draw_portal
    ld hl,item_idx
    inc [hl]
    jr nz,next_slot
    inc hl
    inc [hl]
next_slot:
    ld hl,slot
    inc [hl]
    jr build_room
full_portals_done:
    call draw_return
    jr selected
three_tiles:
    ld [hl+],a
    inc a
    ld [hl+],a
    inc a
    ld [hl],a
    ret
dirty_screen:
selected:
    call clear_title_buffer
    ld a,[near_slot]
    cp $ff
    jr z,no_title
    ld a,[$bc84]
    ld [item_idx],a
    ld a,[$bc85]
    ld [item_idx+1],a
    call get_entry
    jp nz,$a88f
    call capture_name
no_title:
    call flush
    ld e,0
    jp $a88f
name_address:
    ld a,[name_ptr]
    ld l,a
    ld a,[name_ptr+1]
    ld h,a
    ret
get_entry:
    ld a,[item_idx]
    ld l,a
    ld a,[item_idx+1]
    ld h,a
    add hl,hl
    add hl,hl
    ld a,[$bc94]
    ld e,a
    ld a,[$bc95]
    ld d,a
    add hl,de
    ld e,[hl]
    inc hl
    ld d,[hl]
    inc hl
    ld c,[hl]
    inc hl
    ld b,[hl]
    call name_address
    push hl
    push bc
    push de
    ld hl,$024e
    call os_go
    add sp,6
    ld a,e
    or a
    ret
prepare_room:
    ld hl,$c145
    ld bc,340
    ld d,$0f
room_floor:
    ld a,d
    ld [hl+],a
    dec bc
    ld a,b
    or c
    jr nz,room_floor
    ret
; A = slot in 4x3 grid. DE = buffered portal upper-left, HL = map.
cell_pos:
    push bc
    call coords
    ld a,c
    swap a
    add a
    ld h,$98
    jr nc,cell_no_carry
    inc h
cell_no_carry:
    add b
    ld l,a
    push hl
    ld hl,$c145
    ld e,b
    ld d,0
    add hl,de
    ld de,20
    ld a,c
cell_y:
    or a
    jr z,cell_done
    add hl,de
    dec a
    jr cell_y
cell_done:
    ld d,h
    ld e,l
    pop hl
    pop bc
    ret
; Edge marker tile/attribute helper only (cursor uses OAM).
focus_cell:
    call vwait
    ld a,c
    ld [hl],a
    ld a,1
    ldh [$4f],a
    call vwait
    ld a,c
    cp $0f
    ld a,9
    jr z,focus_attr
    ld a,b
focus_attr:
    ld [hl],a
    xor a
    ldh [$4f],a
    ret
draw_corners:
    ld a,[near_slot]
    cp $ff
    jp z,clear_corners
    call coords
    ld a,b
    add a
    add a
    add a
    ld b,a
    ld a,c
    add a
    add a
    add a
    add 8
    ld c,a
    call oam_wait
    ld hl,$fe00
    ld d,$1e
    ld e,8
    call corner_obj
    ld a,b
    add 32
    ld b,a
    set 5,e
    call corner_obj
    ld a,c
    add 24
    ld c,a
    set 6,e
    call corner_obj
    ld a,b
    sub 32
    ld b,a
    res 5,e
corner_obj:
    ld a,c
    ld [hl+],a
    ld a,b
    ld [hl+],a
    ld a,d
    ld [hl+],a
    ld a,e
    ld [hl+],a
    ret
settled_frame:
    call marquee_step
    ld hl,arrow_phase
    inc [hl]
    ld a,[hl]
    and 15
    jr nz,settled_next
    call draw_arrows
settled_next:
    jp world_loop
last_depth:
    db 0
piece2:
hit_none:
    ld a,$ff
    ret
oam_wait:
    ldh a,[$44]
    cp 144
    jr c,oam_wait
    cp 146
    jr nc,oam_wait
    ret

strip_title:
    call name_address
    push hl
    ld de,228
    add hl,de
    bit 4,[hl]
    pop hl
    ret nz
    ld b,224
strip_scan:
    ld a,[hl+]
    or a
    jr z,strip_end
    dec b
    jr nz,strip_scan
    ret
strip_end:
    ld a,b
    cp 222
    ret nc
    dec hl
    dec hl
    ld a,[hl]
    and $df
    cp $43
    jr nz,strip_b
    ld a,b
    cp 221
    ret nc
    dec hl
strip_b:
    ld a,[hl-]
    and $df
    cp $42
    ret nz
    ld a,[hl-]
    and $df
    cp $47
    ret nz
    ld a,[hl]
    cp $2e
    ret nz
    xor a
    ld [hl],a
    ret

os_go:
    ld a,[hl+]
    ld h,[hl]
    ld l,a
    jp hl

flush:
    ld a,[$bc8e]
    or a
    jr z,dirty_flush
full_flush:
    call hide_lcd
    call $09cc
    call room_on
    call paint_focus
    call draw_arrows
    call avatar_move
    jp show_lcd
dirty_flush:
    call dirty_title
paint_focus:
    jp draw_corners
empty_entry:
    xor a
    ld [visible],a
    ld [edge_flags],a
    call init_if_needed
    call clear_title_buffer
    call prepare_room
    call draw_return
    ; stock already printed "empty" text in grid, replaced by clean room.
    ; No portal to focus when count is zero.
    call full_flush
    ld e,0
    jp $a88f
dirty_title:
    ld hl,$c299
    ld de,$9a20
    ld c,20
title_cell:
    call vwait
    ld a,[de]
    cp [hl]
    jr z,title_next
    ld a,[hl]
    ld [de],a
title_next:
    inc hl
    inc de
    dec c
    jr nz,title_cell
    ret
vwait:
    ldh a,[$41]
    and 2
    jr nz,vwait
    ret
; Upload bank-1 visual art only on entry. Full page reset BG tile attributes.
room_on:
    ldh a,[$4f]
    inc a
    ret z
    ld a,1
    ldh [$4f],a
    ld a,[active]
    or a
    jr nz,room_attrs
    inc a
    ld [active],a
    ld hl,$80f0
    ld de,glyphs
    ld bc,272
    call upload
    ld hl,$8200
    ld de,walk_art1
    ld bc,320
    call upload
    ld de,arrow_art
    ld bc,48
    call upload
room_attrs:
    ld c,9
    call attr_grid
    xor a
    ldh [$4f],a
    ret
; Selected 16x16 OBJ consists of two 8x16 sprites. Wait for real VBlank.
avatar_move:
    call pick_pose
    ld a,[px]
    add 8
    ld b,a
    ld a,[py]
    add 16
    ld c,a
    call oam_wait
    ld hl,$fe10
    bit 5,e
    jr z,actor_left
    inc d
    inc d
actor_left:
    call corner_obj
    ld a,b
    add 8
    ld b,a
    bit 5,e
    jr z,actor_right
    dec d
    dec d
    jr actor_put
actor_right:
    inc d
    inc d
actor_put:
    call corner_obj
    ldh a,[$40]
    or 6
    ldh [$40],a
    ret
; Keep original key result and register state. Remove custom graphics before
; stock dialog/settings/launch actions, preserving stock OAM-disabled LCD mode.
attr_grid:
    ld hl,$9800
    ld b,17
attr_row:
    ld d,20
attr_cell:
    call vwait
    ld a,c
    ld [hl+],a
    dec d
    jr nz,attr_cell
    ld a,l
    add 12
    ld l,a
    jr nc,attr_next
    inc h
attr_next:
    dec b
    jr nz,attr_row
    ret
page_start:
    db 0,0
page_end:
    db 0
name_ptr:
    db 0,0
item_idx:
    db 0,0
slot:
    db 0
active:
    db 0
px:
    db 72
py:
    db 112
near_slot:
    db $ff
prev_buttons:
    db 15
held:
    db 0
visible:
    db 0
row_cols:
    db 1
top_y:
    db 6
hit_index:
    db 0
face_tile:
    db $1a
face_attr:
    db 8
anim_tick:
    db 0
palettes:
    db $5a,$5b,$e4,$1c,$cd,$56,$f8,$4a
    db $00,$00,$e4,$1c,$93,$36,$be,$63
pose_idle:
    ld a,[face_tile]
    ld d,a
    ld a,[face_attr]
    ld e,a
    ret
clear_corners:
    call oam_wait
    ld b,4
clear_objs:
    ld hl,$fe00
    ld de,4
    xor a
objs_loop:
    ld [hl],a
    add hl,de
    dec b
    jr nz,objs_loop
    ret
parent_spawn:
    ld a,[$bc84]
    ld hl,page_start
    sub [hl]
    call coords
    ld hl,px
    ld a,b
    add a
    add a
    add a
    add 4
    ld [hl+],a
    ld a,c
    add a
    add a
    add a
    add 26
    ld [hl],a
    ld a,$1a
    jp reset_pose
glyphs:
    db $fc,$fc,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00,$04,$04,$00,$00
    db $00,$00,$01,$00,$07,$01,$07,$03,$0e,$07,$0a,$03,$1c,$0f,$1c,$0f
    db $ff,$00,$ff,$ff,$ff,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff
    db $00,$00,$80,$00,$e0,$80,$e0,$c0,$70,$e0,$50,$c0,$38,$f0,$38,$f0
    db $1c,$0f,$1c,$0f,$1c,$0f,$1c,$0f,$1c,$0f,$1c,$0f,$1c,$0f,$1c,$0f
    db $00,$ff,$00,$ef,$00,$c7,$00,$8f,$00,$1e,$00,$bd,$00,$fb,$00,$f7
    db $38,$f0,$38,$f0,$38,$f0,$38,$f0,$38,$f0,$38,$f0,$38,$f0,$38,$f0
    db $1c,$0f,$0a,$03,$0e,$03,$07,$01,$03,$01,$3f,$00,$3f,$00,$03,$00
    db $00,$ff,$00,$ff,$00,$ff,$00,$ff,$ff,$ff,$ff,$ff,$ff,$00,$ff,$00
    db $38,$f0,$50,$c0,$70,$c0,$e0,$80,$c0,$80,$fc,$00,$fc,$00,$c0,$00
    db $3c,$c3,$40,$bf,$86,$79,$99,$66,$91,$66,$81,$7e,$42,$bd,$3c,$c3
    db $07,$00,$08,$07,$10,$0f,$20,$1f,$4c,$33,$4f,$30,$5b,$24,$55,$2e
    db $5b,$24,$5f,$20,$6f,$10,$f3,$0c,$be,$41,$bf,$40,$ff,$00,$7e,$00
    db $e0,$00,$10,$e0,$08,$f0,$04,$f8,$32,$cc,$f2,$0c,$da,$24,$aa,$74
    db $da,$24,$fa,$04,$f6,$08,$cf,$30,$7f,$80,$ff,$00,$e7,$18,$7e,$00
    db $00,$00,$00,$00,$00,$00,$0f,$00,$0f,$07,$0c,$04,$0c,$04,$0c,$04
    db $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
piece3:
; A08A..A296: audited stock directional handlers and wait only.
; No stack frame changes. A/B/Select/Start go to original dispatcher A297.
world_loop:
    ; Synchronize to each new VBlank, not multiple movements in same blank.
frame_end:
    ldh a,[$44]
    cp 144
    jr nc,frame_end
    call oam_wait
frame_input:
    call $0a16
    ld a,e
    ld [held],a
    ld hl,prev_buttons
    and $0f
    ld c,a
    ld a,[hl]
    cpl
    and c
    ld b,a
    ld [hl],c
    ; AND above already set Z; LD does not change flags.
    jr z,walk
    ; Keep stock A/B inversion option.
    ld a,[$09c0]
    or a
    jr z,room_action
    ld a,b
    and 3
    dec a
    cp 2
    jr nc,room_action
swap_actions:
    ld a,b
    xor 3
    ld b,a
room_action:
    ; Logical B has no browser action. Only A at an actual Back mirror
    ; may synthesize the original stock parent dispatch below.
    res 1,b
    bit 0,b
    jr z,action_ok
    ld a,[near_slot]
    cp $fe
    jr c,action_ok
    res 0,b
    jr nz,action_ok
    set 1,b
action_ok:
    ld a,b
    or a
    jr z,walk
    ; HL still points to prev_buttons. Consume any held action key after
    ; the stock dialog returns; require an actual release before another
    ; browser action. Prevent a held cancel B from leaving the folder.
    ld [hl],$0f
    ld hl,sp+0
    ld [hl],a
    call room_off
    jp $a297
walk:
    ld a,[held]
    and $f0
    jr z,walk_y
moving:
    call choose_step
    ld hl,px
    ld a,[held]
    bit 4,a
    jr z,walk_left
    ld a,[hl]
    cp 144
    jr nc,edge_right
    add b
    cp 145
    jr c,store_x
    ld a,144
store_x:
    ld [hl],a
    jr walk_y
walk_left:
    bit 5,a
    jr z,walk_y
    ld a,[hl]
    or a
    jr z,edge_left
    sub b
    jr nc,store_x
    xor a
    jr store_x
edge_right:
    ld a,[edge_flags]
    bit 1,a
    jr z,walk_y
    call load_page_start
    ld de,12
    add hl,de
    xor a
    ld [px],a
    jr backing_room
edge_left:
    ; Empty child may retain stale page_start from its parent. Use actual
    ; left-neighbor flag (also used by arrow and Back presence).
    ld a,[edge_flags]
    rrca
    jr nc,walk_y
    call load_page_start
    ld de,$fff4
    add hl,de
    ld a,144
    ld [px],a
backing_room:
    ld a,l
    ld [$bc84],a
    ld a,h
    ld [$bc85],a
    ld a,$ff
    ld [near_slot],a
    ld a,1
    ld [$bc8e],a
    jp $a079
walk_y:
    ld hl,py
    ld a,[held]
    bit 6,a
    jr z,walk_down
    ld a,[hl]
    or a
    jr z,update_player
    sub b
    jr nc,store_y
    xor a
    jr store_y
walk_down:
    bit 7,a
    jr z,update_player
    ld a,[hl]
    cp 120
    jr nc,update_player
    add b
    cp 121
    jr c,store_y
    ld a,120
store_y:
    ld [hl],a
update_player:
    call avatar_move
    call hit_test
    ld hl,near_slot
    cp [hl]
    jp z,settled_frame
    ld [hl],a
    cp $ff
    jr nz,approach
    call clear_corners
    call clear_title_buffer
    call dirty_title
    jp world_loop
approach:
    cp $fe
    jp z,focus_back
    ld e,a
    ld d,0
    call load_page_start
    add hl,de
    ld a,l
    ld [$bc84],a
    ld a,h
    ld [$bc85],a
    jp $a079
; No nearest-distant selection: exact bounded proximity with gaps.
hit_test:
    xor a
    ld [hit_index],a
hit_next:
    ld a,[hit_index]
    ld hl,visible
    cp [hl]
    jr c,hit_coords
    jp nz,hit_none
    call has_back
    jp z,hit_none
    ld a,$fe
    ld [hit_index],a
hit_coords:
    call coords
    ld a,b
    add a
    add a
    add a
    add 4
    ld hl,px
    sub [hl]
    add 14
    cp 29
    jp nc,hit_miss
    ld a,c
    add a
    add a
    add a
    add 10
    ld hl,py
    sub [hl]
    add 14
    cp 29
    jp nc,hit_miss
    ld a,[hit_index]
    ret
; Center 1-3 in one row; 4 in 2x2; 5-6 in 3x2; 7-9 in 3x3;
; 10-12 in 4x3. Last partial row independently centered.
set_layout:
    ld a,[page_end]
    ld hl,page_start
    sub [hl]
    ld [visible],a
    ld b,3
    ld c,7
    cp 4
    jr c,save_layout
    ld c,5
    jr nz,layout_five
    ld b,2
    jr save_layout
layout_five:
    cp 7
    jr c,save_layout
    ld c,3
    cp 10
    jr c,save_layout
    ld b,4
save_layout:
    ld hl,row_cols
    ld [hl],b
    inc hl
    ld a,[$bc86]
    or a
    jr z,layout_top
    dec c
    dec c
layout_top:
    ld [hl],c
    call edge_neighbors
init_if_needed:
    ld a,[active]
    or a
    ret nz
    ld a,$ff
    ld [near_slot],a
    ld a,[$bc86]
    ld hl,last_depth
    cp [hl]
    ld [hl],a
    ret z
    jp c,parent_spawn
    ld hl,px
    ld [hl],68
    inc hl
    ld [hl],98
    ld a,$24
    jp reset_pose
; A=slot -> B=x tile, C=y tile.
coords:
    cp $fe
    jr nz,regular_coords
    ld bc,$080d
    ret
regular_coords:
    ld hl,row_cols
    ld b,[hl]
    inc hl
    ld c,[hl]
    ld d,a
    ld a,[visible]
    ld e,a
    ld a,d
coord_row:
    cp b
    jp c,coord_col
    sub b
    ld d,a
    ld a,e
    sub b
    ld e,a
    ld a,c
    add 4
    ld c,a
    ld a,d
    jr coord_row
pick_pose:
    ld a,[held]
    and $f0
    jp z,pose_idle
    ld d,$2c
    ld e,8
    bit 4,a
    jr nz,pose_set
    bit 5,a
    jp z,pose_vertical
    set 5,e
    jr pose_set
pose_set:
    ld a,d
    ld [face_tile],a
    ld a,e
    ld [face_attr],a
    ld hl,anim_tick
    inc [hl]
    bit 3,[hl]
    ret z
    ld a,d
    cp $1a
    jr nz,pose_alt
    inc d
    inc d
pose_alt:
    inc d
    inc d
    inc d
    inc d
    ret
piece4:
diag_phase:
    db 128
walk_art1:
    db $07,$00,$08,$07,$10,$0f,$20,$1f,$4c,$33,$4f,$30,$5b,$24,$55,$2e
    db $5b,$24,$5f,$20,$6f,$10,$f3,$0c,$fe,$01,$ff,$00,$e7,$18,$7e,$00
    db $e0,$00,$10,$e0,$08,$f0,$04,$f8,$32,$cc,$f2,$0c,$da,$24,$aa,$74
    db $da,$24,$fa,$04,$f6,$08,$cf,$30,$7d,$82,$fd,$02,$ff,$00,$7e,$00
    db $07,$00,$08,$07,$10,$0f,$27,$18,$4f,$30,$5f,$20,$5f,$20,$5f,$20
    db $5f,$20,$7f,$00,$ff,$00,$ff,$00,$bf,$40,$bf,$40,$ff,$00,$7e,$00
    db $e0,$00,$10,$e0,$08,$f0,$e4,$18,$f2,$0c,$fa,$04,$fa,$04,$fa,$04
    db $fa,$04,$fe,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$e7,$18,$7e,$00
    db $07,$00,$08,$07,$10,$0f,$27,$18,$4f,$30,$5f,$20,$5f,$20,$5f,$20
    db $5f,$20,$7f,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$e7,$18,$7e,$00
    db $e0,$00,$10,$e0,$08,$f0,$e4,$18,$f2,$0c,$fa,$04,$fa,$04,$fa,$04
    db $fa,$04,$fe,$00,$ff,$00,$ff,$00,$fd,$02,$fd,$02,$ff,$00,$7e,$00
    db $07,$00,$08,$07,$10,$0f,$23,$1c,$27,$18,$2f,$10,$2f,$10,$2e,$11
    db $2f,$10,$6f,$10,$97,$68,$b9,$46,$fe,$01,$ff,$00,$ff,$00,$ff,$00
    db $e0,$00,$10,$e0,$08,$f0,$f4,$08,$fc,$00,$fc,$00,$74,$88,$a8,$dc
    db $74,$88,$fc,$00,$fc,$00,$f4,$08,$2c,$d0,$fc,$00,$fc,$00,$fc,$00

walk_art2:
    db $07,$00,$08,$07,$10,$0f,$21,$1e,$23,$1c,$27,$18,$27,$18,$27,$18
    db $27,$18,$67,$18,$9b,$64,$bc,$43,$ff,$00,$ff,$00,$ff,$00,$ff,$00
    db $e0,$00,$10,$e0,$08,$f0,$fc,$00,$fc,$00,$fc,$00,$dc,$20,$ac,$70
    db $dc,$20,$fc,$00,$fc,$00,$fc,$00,$14,$e8,$fc,$00,$fc,$00,$fc,$00
load_palette:
    ld b,8
palette_loop:
    call vwait
    ld a,[hl+]
    ldh [c],a
    dec b
    jr nz,palette_loop
    ret
upload:
    call vwait
    ld a,[de]
    ld [hl+],a
    inc de
    dec bc
    ld a,b
    or c
    jr nz,upload
    ret
reset_pose:
    ld [face_tile],a
    ld hl,face_attr
    ld [hl],8
    inc hl
    ld [hl],0
    ret


draw_portal:
    ld h,d
    ld l,e
    ld a,$10
    call three_tiles
    ld de,18
    add hl,de
    ld a,$13
    ld [hl+],a
    ld a,c
    ld [hl+],a
    ld a,$15
    ld [hl],a
    add hl,de
    ld a,$16
    jp three_tiles
draw_return:
    call has_back
    ret z
    ld de,$c251
    ld c,$36
    jp draw_portal

; First segment of a non-root room only. edge_flags bit0 is the
; existence of a left neighbor, and is cleared for empty rooms.
; Mask depth to zero for later segments; same test for drawing and hits.
has_back:
    ld a,[edge_flags]
    and 1
    dec a
    ld hl,$bc86
    and [hl]
    ret
focus_back:
    call clear_title_buffer
    ld hl,back_name
    call cache_literal
    call draw_corners
    call dirty_title
    jp world_loop
back_name:
    db "Back",0
coord_col:
    ld d,a
    ld a,e
    cp b
    jr c,coord_count
    ld a,b
coord_count:
    ld b,a
    add a
    add a
    add b
    ld b,a
    ld a,22
    sub b
    srl a
    ld b,a
    ld a,d
    add a
    add a
    add d
    add b
    ld b,a
    ret
piece5:
piece6:
; Render/cache only. Bank1 8400..84df is otherwise unused room tile data,
; never interpreted as code or selected entry records.
clear_title_buffer:
    ld hl,$c299
    ld b,20
    ld a,$a0
clear_title_loop:
    ld [hl+],a
    dec b
    jr nz,clear_title_loop
    ld hl,name_len
    xor a
    ld [hl+],a
    ld [hl+],a
    ld [hl],60
    ret
capture_name:
    call strip_title
    call name_address
cache_literal:
    ld a,1
    ldh [$4f],a
    ld de,$8400
    ld b,224
cache_loop:
    ld a,[hl+]
    or a
    jr z,cache_done
    ld c,a
    call vwait
    ld a,c
    ld [de],a
    inc de
    dec b
    jr nz,cache_loop
cache_done:
    ld a,e
    ld [name_len],a
    xor a
    ldh [$4f],a
    jp marquee_render
marquee_render:
    ld a,[name_offset]
    ld l,a
    ld h,$84
    ld b,a
    ld a,[name_len]
    sub b
    ld c,a
    ld de,$c299
    ld b,20
    ld a,1
    ldh [$4f],a
marquee_cell:
    ld a,c
    or a
    jr z,marquee_blank
    call vwait
    ld a,[hl+]
    or $80
    dec c
    jr marquee_store
marquee_blank:
    ld a,$a0
marquee_store:
    ld [de],a
    inc de
    dec b
    jr nz,marquee_cell
    xor a
    ldh [$4f],a
    ret
marquee_step:
    ld a,[name_len]
    cp 21
    ret c
    ld hl,marquee_tick
    dec [hl]
    ret nz
    ld hl,name_offset
    sub 20
    cp [hl]
    jr z,marquee_reset
    inc [hl]
    cp [hl]
    ld a,8
    jr nz,marquee_wait
    ld a,60
    jr marquee_wait
marquee_reset:
    xor a
    ld [hl],a
    ld a,60
marquee_wait:
    ld [marquee_tick],a
    call marquee_render
    jp dirty_title
; Synchronize uniform tan palette mask to VBlank. Full maps and
; attribute/OAM resets happen while masked; LCD stays enabled.
hide_lcd:
    call oam_wait
    ld a,$80
    ldh [$68],a
    ld c,$69
    ld b,8
    call tan_palette
    ld a,$80
    ldh [$6a],a
    ld c,$6b
    ld b,4
tan_palette:
    ld a,$5a
    ldh [c],a
    ld a,$5b
    ldh [c],a
    dec b
    jr nz,tan_palette
    ret
name_len:
    db 0
name_offset:
    db 0
marquee_tick:
    db 60
arrow_phase:
    db 0
edge_flags:
    db 0

room_off:
    push af
    push bc
    push de
    push hl
    call hide_lcd
    ldh a,[$40]
    and $f9
    ldh [$40],a
    call oam_wait
    ld b,6
    call clear_objs
    xor a
    ld [active],a
    ld c,a
    inc a
    ldh [$4f],a
    call attr_grid
    xor a
    ldh [$4f],a
    call $217a
    call $09cc
    call show_lcd
room_off_done:
    pop hl
    pop de
    pop bc
    pop af
    ret
draw_arrows:
    ld a,[arrow_phase]
    and 16
    ld c,$34
    jr z,arrow_tile
    inc c
arrow_tile:
    ld a,[edge_flags]
    bit 0,a
    jr z,arrow_right
    ld hl,$9900
    ld b,$29
    call focus_cell
arrow_right:
    ld a,[edge_flags]
    bit 1,a
    ret z
    ld hl,$9913
    ld b,9
    jp focus_cell
load_page_start:
    ld hl,page_start
    ld a,[hl+]
    ld h,[hl]
    ld l,a
    ret
diag_store:
    ld [hl],a
    ret c
    dec b
    ret
pose_vertical:
    ld d,$24
    bit 6,a
    jp nz,pose_set
    ld d,$1a
    jp pose_set
piece7:
edge_neighbors:
    call load_page_start
    or h
    ld b,0
    jr z,edge_check_right
    inc b
edge_check_right:
    ld de,12
    add hl,de
    ld d,h
    ld e,l
    ld hl,$bc8c
    ld a,e
    sub [hl]
    inc hl
    ld a,d
    sbc [hl]
    jr nc,edge_flags_done
    set 1,b
edge_flags_done:
    ld a,b
    ld [edge_flags],a
    ret
choose_step:
    ld b,2
    ld c,a
    and $30
    ret z
    ld a,c
    and $c0
    ret z
    ld hl,diag_phase
    ld a,[hl]
    ; Signed horizontal fractional phase: reversing a diagonal retraces
    ; the same integer steps (instead of drifting by one pixel).
    bit 4,c
    jp z,diag_left
    add 106
    jp diag_store
diag_left:
    sub 106
    jp diag_store
hit_miss:
    ld hl,hit_index
    inc [hl]
    jp hit_next
arrow_art:
    db $00,$00,$50,$70,$28,$38,$14,$1c,$0a,$0e,$14,$1c,$28,$38,$50,$70
    db $00,$00,$28,$38,$14,$1c,$0a,$0e,$05,$07,$0a,$0e,$14,$1c,$28,$38
    db $08,$ff,$18,$f7,$3f,$e7,$7f,$c0,$7f,$80,$3f,$c0,$18,$e7,$08,$f7

piece8:
piece9:
piece10:
show_lcd:
    call oam_wait
    ld a,$80
    ldh [$68],a
    ld c,$69
    ld hl,$1fa4
    call load_palette
    ld hl,palettes
    call load_palette
    ld a,$80
    ldh [$6a],a
    ld c,$6b
    jp load_palette
