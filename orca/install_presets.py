"""Install the Kobra S1 + Rinkhals presets into your OrcaSlicer user profile.

Close OrcaSlicer first, then run:
    python install_presets.py            # stock bed (first layer Z offset 0, calibrate it)
    python install_presets.py --funssor  # Funssor aluminium bed (our Z offset, -0.02)
    python install_presets.py --dry-run  # only show what would be written

Needs OrcaSlicer 2.4.2 or newer with the system profiles "Anycubic Kobra S1 0.4 nozzle":
every preset here only stores its differences from those profiles ("inherits").
Set ORCA_USER_DIR to override the profile folder.
Tuned on 2026-10-01/02 (see README for the measurements).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRY = "--dry-run" in sys.argv
FUNSSOR = "--funssor" in sys.argv


def orca_user_dir():
    if os.environ.get("ORCA_USER_DIR"):
        return os.environ["ORCA_USER_DIR"]
    if sys.platform.startswith("win"):
        return os.path.expandvars(r"%APPDATA%\OrcaSlicer\user\default")
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/OrcaSlicer/user/default")
    return os.path.expanduser("~/.config/OrcaSlicer/user/default")


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


U = orca_user_dir()
M = "Kobra S1 Rinkhals - FAST start"
BASE_M = "Anycubic Kobra S1 0.4 nozzle"
INFO = "sync_info = update\nuser_id = \nsetting_id = \nbase_id = {}\nupdated_time = 0\n"
POST = f'"{sys.executable}" "{os.path.join(HERE, "postprocess_kobra.py")}"'

machine = {
    "name": M, "inherits": BASE_M, "from": "User", "printer_settings_id": M,
    # Rinkhals: Moonraker exposes the OctoPrint API. Set your printer address in Orca.
    "host_type": "octoprint", "print_host": "", "printhost_apikey": "",
    # pick the plate type in Orca (per-plate temperatures)
    "support_multi_bed_types": "1",
    # thumbnails read by the printer screen (LAN mode)
    "thumbnails": "230x110/PNG", "thumbnails_format": "PNG",
    "default_print_profile": "0.20 Reliable @Kobra S1 Rinkhals",
    "default_filament_profile": ["PETG - textured PEI or holo @Kobra S1"],
    # Plates: Textured PEI = textured PEI | High Temp Plate = smooth PEI | Engineering Plate = holo
    "machine_start_gcode": read("start_fast.gcode"),
    "machine_end_gcode": read("end.gcode"),
    # SET_GCODE_OFFSET inside a print file is ignored by Rinkhals/GoKlipper (rinkhals-community #156),
    # so the first layer height is set with Orca's Z offset, which shifts every Z of the G-code.
    # Funssor bed (springs give way when probing): -0.02 after tests on 2026-10-02. Stock bed: calibrate.
    "z_offset": "-0.02" if FUNSSOR else "0",
    # no T at the very start (the start G-code already loaded the filament) -> no double purge;
    # real filament changes during the print stay handled by the firmware
    "change_filament_gcode": "{if previous_extruder >= 0}T[next_extruder] ; change extruder{endif}",
    "printer_notes": "Kobra S1 + ACE Pro, Rinkhals, FAST start without G9111. "
                     "https://github.com/IponeRacing/anycubic-kobra-s1-rinkhals-tuning",
}

process = {
    "name": "0.20 Reliable @Kobra S1 Rinkhals", "inherits": "0.20mm Standard @Anycubic Kobra S1 0.4 nozzle",
    "from": "User", "print_settings_id": "0.20 Reliable @Kobra S1 Rinkhals", "compatible_printers": [M, BASE_M],
    # single-core CPU: fewer micro-segments -> no "Timer too close"
    "resolution": "0.02", "enable_arc_fitting": "0",
    # removes Orca's redundant initial T (double purge), see postprocess_kobra.py
    "post_process": [POST],
    # input shaper on our printer: X 79.2 Hz 3hump_ei / Y 48.2 Hz ei -> moderate quality accelerations
    "default_acceleration": "6000", "outer_wall_acceleration": "3000", "inner_wall_acceleration": "5000",
    "top_surface_acceleration": "2000", "travel_acceleration": "8000", "initial_layer_acceleration": "500",
    "outer_wall_speed": "150", "inner_wall_speed": "250", "top_surface_speed": "150",
    "wall_loops": "3", "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
    # first layer squashed at 0.18 -> lip at the bottom and filled engraved text (Benchy PLA 2026-10-02)
    "elefant_foot_compensation": "0.1", "elefant_foot_compensation_layers": "1",
    "seam_position": "aligned", "seam_slope_type": "external",
    # travels go around walls -> strings inside the parts, not on the surfaces
    "reduce_crossing_wall": "1", "max_travel_detour_distance": "0",
    # slower overhangs (PETG Benchy came loose at 60 % on 2026-10-02: the bow probably caught the nozzle)
    "enable_overhang_speed": "1", "overhang_1_4_speed": "0", "overhang_2_4_speed": "30",
    "overhang_3_4_speed": "20", "overhang_4_4_speed": "10",
    "brim_type": "brim_ears", "brim_ears_max_angle": "125", "brim_width": "4", "exclude_object": "1",
    # slow first layer: PETG came loose on a smooth plate at 50/80 mm/s (test 2026-10-01)
    "initial_layer_speed": "25", "initial_layer_infill_speed": "40", "initial_layer_travel_speed": "50%",
}

petg = {
    "name": "PETG - textured PEI or holo @Kobra S1", "inherits": "Anycubic PETG @Anycubic Kobra S1 0.4 nozzle",
    "from": "User", "filament_settings_id": ["PETG - textured PEI or holo @Kobra S1"], "compatible_printers": [M, BASE_M],
    "textured_plate_temp": ["75"], "textured_plate_temp_initial_layer": ["80"],
    "hot_plate_temp": ["70"], "hot_plate_temp_initial_layer": ["70"],   # smooth PEI: glue stick (PETG sticks too well)
    "eng_plate_temp": ["75"], "eng_plate_temp_initial_layer": ["80"],   # holo
    # temperature tower 2026-10-02 (new Anycubic PETG, 230-250): almost no strings at 230/225, many at 240-245
    "nozzle_temperature_initial_layer": ["240"], "nozzle_temperature": ["230"],
    "filament_max_volumetric_speed": ["12"], "fan_min_speed": ["20"], "fan_max_speed": ["60"],
    "overhang_fan_speed": ["100"], "overhang_fan_threshold": ["10%"],
    # strings between parts: slightly longer retraction, moderate speed (PETG, direct drive)
    "filament_retraction_length": ["1.0"], "filament_retraction_speed": ["40"], "filament_deretraction_speed": ["30"],
}

pla = {
    "name": "PLA - all plates @Kobra S1", "inherits": "Anycubic PLA @Anycubic Kobra S1 0.4 nozzle",
    "from": "User", "filament_settings_id": ["PLA - all plates @Kobra S1"], "compatible_printers": [M, BASE_M],
    "textured_plate_temp": ["60"], "textured_plate_temp_initial_layer": ["65"],
    "hot_plate_temp": ["60"], "hot_plate_temp_initial_layer": ["65"],
    "eng_plate_temp": ["60"], "eng_plate_temp_initial_layer": ["65"],
    # Anycubic base at 205 C / 12 mm3/s is too tight for inner walls at 250 mm/s
    "nozzle_temperature": ["215"], "nozzle_temperature_initial_layer": ["220"],
    "filament_max_volumetric_speed": ["18"],
}

pla_cf = {
    "name": "PLA-CF - all plates @Kobra S1", "inherits": "Anycubic PLA @Anycubic Kobra S1 0.4 nozzle",
    "from": "User", "filament_settings_id": ["PLA-CF - all plates @Kobra S1"], "compatible_printers": [M, BASE_M],
    "filament_type": ["PLA-CF"], "filament_density": ["1.29"], "required_nozzle_HRC": ["40"],
    "textured_plate_temp": ["60"], "textured_plate_temp_initial_layer": ["65"],
    "hot_plate_temp": ["60"], "hot_plate_temp_initial_layer": ["65"],
    "eng_plate_temp": ["60"], "eng_plate_temp_initial_layer": ["65"],
    "nozzle_temperature": ["225"], "nozzle_temperature_initial_layer": ["235"],  # = official S1 Max profile
    # fibers: moderate flow, slightly lower flow ratio, short retraction (avoids clogs)
    "filament_max_volumetric_speed": ["12"], "filament_flow_ratio": ["0.94"],
    "filament_retraction_length": ["0.6"],
    "filament_notes": ["Abrasive: hardened steel nozzle only. Dry 6 h at 55 C."],
}

asa = {
    "name": "ASA - all plates @Kobra S1", "inherits": "Anycubic ASA @Anycubic Kobra S1 0.4 nozzle",
    "from": "User", "filament_settings_id": ["ASA - all plates @Kobra S1"], "compatible_printers": [M, BASE_M],
    "textured_plate_temp": ["100"], "textured_plate_temp_initial_layer": ["100"],
    "hot_plate_temp": ["95"], "hot_plate_temp_initial_layer": ["100"],   # smooth PEI: no glue needed
    "eng_plate_temp": ["100"], "eng_plate_temp_initial_layer": ["100"],  # holo
    "nozzle_temperature": ["255"], "nozzle_temperature_initial_layer": ["260"],
    # little cooling or it delaminates; fan off for the first 3 layers
    "fan_min_speed": ["10"], "fan_max_speed": ["35"], "overhang_fan_speed": ["60"],
    "close_fan_the_first_x_layers": ["3"], "filament_max_volumetric_speed": ["15"],
    "filament_retraction_length": ["0.8"],
    "filament_notes": ["Lid closed, bed preheated 10 min before starting. Brim ears advised. Ventilate the room (styrene)."],
}

# FAST process (mostly PLA): 2 walls, high speeds/accelerations within the input shaper limits
process_fast = dict(process, name="0.20 Fast @Kobra S1 Rinkhals", print_settings_id="0.20 Fast @Kobra S1 Rinkhals",
    wall_loops="2", outer_wall_speed="200", inner_wall_speed="300", sparse_infill_speed="300",
    internal_solid_infill_speed="250", top_surface_speed="200", gap_infill_speed="200", travel_speed="400",
    # outer wall 5000: input shaper limit measured by MPC561 (X 85 / Y 50 Hz) ~4600-5300
    default_acceleration="10000", outer_wall_acceleration="5000", inner_wall_acceleration="8000",
    initial_layer_speed="40", initial_layer_infill_speed="60",
    top_surface_acceleration="4000", travel_acceleration="10000", sparse_infill_acceleration="100%")

# ULTRA process (PLA only, with the "PLA - ULTRA FAST" filament): slow first layer, ramp over 2 layers,
# then speeds capped by the volumetric flow (21 mm3/s -> ~235 mm/s at 0.45 x 0.20).
process_ultra = dict(process_fast, name="0.20 ULTRA PLA @Kobra S1 Rinkhals", print_settings_id="0.20 ULTRA PLA @Kobra S1 Rinkhals",
    slow_down_layers="2",
    initial_layer_speed="30",   # small contours (engraved text) cleaner on the first layer
    outer_wall_speed="250", inner_wall_speed="400", sparse_infill_speed="450",
    internal_solid_infill_speed="350", top_surface_speed="200", gap_infill_speed="250", travel_speed="500",
    inner_wall_acceleration="10000",
    # overhangs from "Reliable" (30/20/10, for PETG) slow a Benchy down a lot -> PLA values (fan 100 %)
    overhang_2_4_speed="50", overhang_3_4_speed="30", overhang_4_4_speed="10",
    reduce_crossing_wall="0")   # avoiding walls = longer travels

# 5 mm brim for parts with a small footprint (Benchy, tall thin parts)
process_brim = dict(process, name="0.20 Reliable + brim @Kobra S1 Rinkhals", print_settings_id="0.20 Reliable + brim @Kobra S1 Rinkhals",
    brim_type="outer_only", brim_width="5", brim_object_gap="0.25")   # 0.1: brim welded to the part

petg_smooth = dict(petg, name="PETG - smooth PEI (GLUE REQUIRED) @Kobra S1",
    filament_settings_id=["PETG - smooth PEI (GLUE REQUIRED) @Kobra S1"],
    textured_plate_temp=["70"], textured_plate_temp_initial_layer=["70"],
    eng_plate_temp=["70"], eng_plate_temp_initial_layer=["70"],
    filament_notes=["Smooth PEI: apply glue stick BEFORE printing, or PETG tears the PEI off."])

# high-flow PLA: +20 C to melt fast enough at 21 mm3/s (no published flow test on the S1)
pla_ultra = dict(pla, name="PLA - ULTRA FAST @Kobra S1", filament_settings_id=["PLA - ULTRA FAST @Kobra S1"],
    nozzle_temperature=["225"], nozzle_temperature_initial_layer=["220"],
    filament_max_volumetric_speed=["21"],
    slow_down_layer_time=["4"],   # Anycubic PLA = 8 s -> small layers throttled; Orca PLA base = 4
    filament_notes=["Use with the 0.20 ULTRA PLA process. Dull or hollow walls: go back to 18 mm3/s."])

for d in (process, process_brim, process_fast, process_ultra, petg, petg_smooth, pla, pla_ultra, pla_cf, asa):
    d["compatible_printers"] = [M, BASE_M]


def write(kind, data, base_id=""):
    data = {**data, "version": "2.4.2.0"}
    d = os.path.join(U, kind)
    p = os.path.join(d, data["name"] + ".json")
    if DRY:
        json.dumps(data)
        print("would write", p)
        return
    os.makedirs(d, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    with open(p[:-5] + ".info", "w", encoding="utf-8") as f:
        f.write(INFO.format(base_id))
    print("->", p)


write("machine", machine, "IfuZplbodKgggoSZ")
for p in (process, process_brim, process_fast, process_ultra):
    write("process", p)
for f in (petg, petg_smooth, pla, pla_ultra, pla_cf, asa):
    write("filament", f)
print("Z offset:", machine["z_offset"], "(Funssor bed)" if FUNSSOR else "(stock bed: calibrate your first layer)")
