; === End G-code, Kobra S1 + Rinkhals ===
; Lower the bed by 100 mm BEFORE the firmware's filament cut / ACE retraction sequence,
; so the head travels far from the parts (no more PETG strings on them).
; The nozzle stays hot: the ACE needs a hot nozzle to retract the filament.
; Note: the firmware then raises the bed to Z 2-4 for its cutter moves; this can't be prevented.
G92 E0
G1 E-3 F3000 ; retract
{if max_layer_z < max_print_height-1}G1 Z{z_offset+min(max_layer_z+100, max_print_height)} F900 ; bed down by 100 mm{endif}
G1 F12000
G1 X44 Y250 ; to the waste chute, from the back
G1 X44 Y270
; gravity purge: +15 C for 35 s above the chute
M109 S{min(nozzle_temperature[current_extruder] + 15, 270)}
G4 P35000
; back to 10 C below print temperature (less oozing), then wipe
M106 S255
M109 S{nozzle_temperature[current_extruder] - 10}
M106 S0
; HOT wipe: the nozzle cools down clean -> reliable Z homing at the next start (si1m4ri11i0n / Ridethesky)
G1 X84 Y250 F12000
G1 X84 Y270 F6000
G1 X98 Y270
G1 X84 Y272
G1 X98 Y272
G1 X84 Y274
G1 X98 Y274
G1 X84 Y250 F12000
G1 X44 Y250
G1 X44 Y270
M140 S0
M104 S0
M106 P1 S0
M106 P2 S0
M106 P3 S0
M84
