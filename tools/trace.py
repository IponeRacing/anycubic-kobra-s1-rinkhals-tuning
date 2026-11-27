"""Print logger for the Kobra S1 under Rinkhals: position, temperatures, fan and
file position, read from Moonraker about every 0.4 s, written to a CSV file.

Usage (start it BEFORE sending the print, in a separate terminal):
    KS1_HOST=<printer address> python trace.py out.csv

It stops 200 s after the print leaves the printing/paused state, or after 4 h.

Time to first layer, as measured in the README: the clock starts at the first
sample in state "printing"; the first layer starts at the first sample where,
over 3 consecutive samples, the extruder position grows by more than 0.05 mm
with Z < 0.6 and X between 5 and 245, Y between 5 and 250.
"""
import json
import os
import sys
import time
import urllib.request

API = f"http://{os.environ['KS1_HOST']}:7125"


def get(path):
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.load(r)


out = open(sys.argv[1], "w", encoding="utf-8", buffering=1)
out.write("time;t;state;x;y;z;e;nozzle;nozzle_target;bed;bed_target;fan;file_pos;z_offset\n")
t0 = time.time()
end = None
seen_printing = False
while time.time() - t0 < 4 * 3600:
    try:
        s = get("/printer/objects/query?print_stats&toolhead&extruder&heater_bed&fan&virtual_sdcard&gcode_move")["result"]["status"]
    except Exception:
        time.sleep(2)
        continue
    ps = s["print_stats"]["state"]
    x, y, z, e = s["toolhead"]["position"][:4]
    seen_printing |= ps == "printing"
    out.write(
        f"{time.strftime('%X')};{time.time() - t0:.1f};{ps};{x:.1f};{y:.1f};{z:.2f};{e:.2f};"
        f"{s['extruder']['temperature']:.0f};{s['extruder']['target']:.0f};"
        f"{s['heater_bed']['temperature']:.0f};{s['heater_bed']['target']:.0f};{s['fan']['speed']:.2f};"
        f"{s['virtual_sdcard']['file_position']};{s['gcode_move']['homing_origin'][2]:.3f}\n"
    )
    # note: after a cancel, the state goes back to "printing" for a moment
    if seen_printing and ps not in ("printing", "paused") and end is None:
        end = time.time()
    if end and time.time() - end > 200:
        break
    time.sleep(0.4)
