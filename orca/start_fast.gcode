; === FAST start v2.4, Kobra S1 + Rinkhals (no G9111) ===
; Based on "newStartcode V4.x" (Kreativling / theMechanic) and "STARTCODE V4 ohne G9111"
; (Spegeli), drucktipps3d forum; nozzle wiping from si1m4ri11i0n / Ridethesky.
; Needs a saved bed mesh named "default" (see README).
SET_GCODE_OFFSET Z=0
M117 Heating
M83
M140 S[first_layer_bed_temperature]
M104 S141
G28 X Y
; XY homing ends in the front-left corner -> wait at the back, above the waste chute
G90
G1 X44 Y250 F12000
G1 X44 Y270
; NOZZLE CLEANING before probing: cleaning temperature = print temperature - 40 C,
; while the bed heats, above the chute (softened residue drips into the chute)
M104 S{min(first_layer_temperature[initial_tool] - 40, 185)}
M190 S[first_layer_bed_temperature]
M109 S{min(first_layer_temperature[initial_tool] - 40, 185)} ; stay < 190: otherwise the Rinkhals auto-feed loads during cleaning
G4 P3000
; thorough hot wipe (zigzag on the silicone wiper X84-98 Y270-274)
G1 X84 Y250 F12000
G1 X84 Y270 F6000
G1 X98 Y270
G1 X84 Y272
G1 X98 Y272
G1 X84 Y274
G1 X98 Y274
G1 X84 Y270
G1 X98 Y270
; fast cool down to probing temperature, then a last wipe
G1 X44 Y250 F12000
G1 X44 Y270
M106 S255
M109 S141
G1 X84 Y250 F12000
G1 X84 Y270 F6000
G1 X98 Y270
G1 X84 Y270
G1 X98 Y250 F12000
M107
M117 Homing Z
G28 Z
BED_MESH_PROFILE LOAD=default
; final heating ABOVE THE CHUTE (drips fall into the chute)
M104 S[first_layer_temperature[initial_tool]]
G1 Z5 F900
G1 X125 Y250 F15000
G1 X44 Y250
G1 X44 Y270
M109 S[first_layer_temperature[initial_tool]]
; NOTE: if no filament is loaded, the Rinkhals auto-feed already loads a slot (the last selected one)
; at target - 10 C, then T does a "change" (second purge). Do NOT use TEMPERATURE_WAIT to get ahead
; of it: under GoKlipper it never returns (tested 2026-10-02).
M117 Loading filament
T[initial_tool]
; explicit X+Y move: after its purge, the firmware travels to the next XY position of the file
; (otherwise it rushes to the first point of the part, mid-bed, with a hot nozzle)
G1 X44 Y270 F12000
G92 E0
; wipe, then front purge line (no retraction at the end), travels along the edges
G1 X84 Y250 F12000
G1 X84 Y270 F6000
G1 X98 Y270
G1 X84 Y270
G1 X84 Y250 F12000
G1 X0 Y250 F15000
G1 X0 Y0
G1 X34 Y0
G1 Z0.3 F600
G1 X126.5 E12 F1200
G1 X142 E2 F600
G1 X150 F7200
G1 Z1 F900
M117 Printing
