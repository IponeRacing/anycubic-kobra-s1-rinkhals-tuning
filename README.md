# Anycubic Kobra S1 + Rinkhals tuning

English · [Français](README.fr.md)

What we run on our Anycubic Kobra S1 Combo with [Rinkhals](https://github.com/rinkhals-community/Rinkhals): a faster start sequence without `G9111`, OrcaSlicer presets, printer settings, handy macros, and the pitfalls we hit along the way.

The Rinkhals code and the Anycubic firmware stay untouched. Printer settings go through the override files Rinkhals provides (`printer.custom.cfg`, `moonraker.custom.conf`); the start sequence lives in the slicer.

Tested with: Kobra S1 Combo + ACE Pro, 0.4 brass nozzle, Anycubic firmware 2.7.2.1, Rinkhals 20260901_01, OrcaSlicer 2.4.2.

> These values work on our machine. Read each part before using it, keep a copy of your files, and use them at your own risk.

## Measured results

Measured on 2026-10-02 with [`tools/trace.py`](tools/trace.py), a logger that reads Moonraker every 0.4 s (use it to measure your own printer). "Time to first layer" runs from the moment the printer switches to *printing* until the nozzle extrudes over the bed below Z 0.6 mm.

| Start sequence | Time to first layer | Conditions |
|---|---|---|
| Anycubic stock (`G9111`) | **7:19** | PETG first layer test, bed at 57 °C when started |
| FAST start (this repo) | **4:04** | PETG Benchy, bed at 47 °C when started, earlier v2.3 of the start code |
| FAST start, other runs | 4:54 to 5:25 | depends on the bed temperature at start (33 to 61 °C) and on the purge |

Print time, PLA Benchy, same printer:

| Process | Print | Total |
|---|---|---|
| 0.20 Reliable + brim | 50:30 | 54:18 |
| 0.20 ULTRA PLA | **36:25** | **39:35** (−27 %) |

Most of the ULTRA gain came from two settings: overhang speeds 50/30/10 instead of 30/20/10, and a minimum layer time of 4 s instead of 8 s.

Where the start time went with `G9111` (about 2:30 lost on our printer):
- two automatic Z-offset measurements (LeviQ) that always fail on our **Funssor** bed ("Abnormal exit"). Before the Funssor bed, with the stock bed, starting a print also took about 8 minutes on our printer (seen, not logged);
- a nozzle cycle 210 → 140 → 255 °C;
- a double purge of 2 × 104 mm, because Orca sends a `T` again after `G9111`.

## What's inside

| File | What it does | For |
|---|---|---|
| [`orca/start_fast.gcode`](orca/start_fast.gcode) | FAST start without `G9111` | any Kobra S1 |
| [`orca/end.gcode`](orca/end.gcode) | end sequence: bed down 100 mm, purge over the chute, hot wipe | any Kobra S1 |
| [`orca/postprocess_kobra.py`](orca/postprocess_kobra.py) | removes Orca's redundant first tool change (second purge) | any Kobra S1 |
| [`orca/install_presets.py`](orca/install_presets.py) | installs the Orca presets below | any Kobra S1 |
| [`printer.custom.cfg`](printer.custom.cfg) | 7 × 7 bed mesh, careful probing, faster ACE, load purge, 6 macros | any Kobra S1 |
| [`moonraker.custom.conf`](moonraker.custom.conf) | 10 Moonraker connections instead of 5 | any Kobra S1 |
| [`funssor/printer.custom.funssor.cfg`](funssor/printer.custom.funssor.cfg) | bed heater PID, Z travel | **Funssor aluminium bed only** |
| [`tools/trace.py`](tools/trace.py) | logs a print from Moonraker to a CSV file, to measure your own times | any Kobra S1 |

## The FAST start

[`orca/start_fast.gcode`](orca/start_fast.gcode) replaces `G9111`. Based on the "newStartcode V4" by Kreativling / theMechanic and the "STARTCODE V4 ohne G9111" by Spegeli (drucktipps3d forum):

1. The bed heats first, and the nozzle waits above the waste chute at print temperature − 40 °C (185 °C max), so residue drips into the chute.
2. Hot wipe on the silicone wiper, fan cool down to 141 °C, last wipe.
3. One Z homing, with a clean nozzle and a bed already at temperature (the plate has expanded).
4. The saved bed mesh is loaded instead of probing again.
5. Final heating above the chute, one ACE load with `T[initial_tool]`, wipe, purge line along the front edge.

Before using it:
- **A saved bed mesh named `default` must exist.** On our printer it's stored in `printer_mutable.cfg`; check it in Fluidd (Height map). If the bed changes, level again.
- Set the **post-processing script**, otherwise Orca sends a second `T` and you get a second purge.
- **Calibrate your first layer** with Orca's Z offset (see [pitfalls](#pitfalls)).

Tip: start the `PREHEAT_PETG` (or `PREHEAT_PLA`) macro while you slice. It skips most of the bed heating wait. Estimated −1:45 for PETG, not measured on its own.

## Orca presets

Run [`orca/install_presets.py`](orca/install_presets.py) with OrcaSlicer closed:

```
python install_presets.py            # stock bed: first layer Z offset 0, calibrate it
python install_presets.py --funssor  # Funssor bed: our Z offset (-0.02)
```

It needs OrcaSlicer 2.4.2 with the system profiles "Anycubic Kobra S1 0.4 nozzle": each preset only stores its differences from them. It works on Windows, macOS and Linux, and sets the post-processing script for you. In Orca, enter your printer address in the printer settings (Rinkhals exposes the OctoPrint API through Moonraker).

| Preset | Use |
|---|---|
| Printer "Kobra S1 Rinkhals - FAST start" | FAST start, end sequence, no initial `T` |
| 0.20 Reliable | PETG and everyday parts: accelerations 6000 (outer wall 3000), outer wall 150 mm/s, slow overhangs, first layer 25 mm/s |
| 0.20 Reliable + brim | same, with a 5 mm brim for small footprints |
| 0.20 Fast | PLA: 2 walls, 200/300 mm/s, accelerations 10000 (outer wall 5000) |
| 0.20 ULTRA PLA | PLA only, with "PLA - ULTRA FAST": up to 450 mm/s infill, capped by the 21 mm³/s flow |
| PETG, PETG smooth PEI (glue), PLA, PLA ULTRA FAST, PLA-CF, ASA | filament profiles, with temperatures per plate (textured PEI, smooth PEI, holo) |

The accelerations match the input shaper we measured on our printer (X 79.2 Hz 3hump_ei, Y 48.2 Hz ei). "PLA - ULTRA FAST" runs at 225 °C and 21 mm³/s, which has never been flow-tested on the S1: if walls look dull or hollow, go back to 18.

## Printer settings (`printer.custom.cfg`)

| Setting | Stock | Here |
|---|---|---|
| Bed mesh | 5 × 5, lagrange | 7 × 7, bicubic (one point at the bed center) |
| Probe speed / final speed / lift | 4 / 4 / 4 | 3 / 2 / 5 |
| Probe samples / tolerance | 2 / 0.04 | 3 / 0.03 |
| ACE feed / unwind | 30 / 20 | 60 / 70 |
| Old ACE unwind | 15 | 60 |
| Initial load purge (`flush_multiplier`) | 1.5 | 1.0 (2 × 70 mm instead of 2 × 104) |

The probing and mesh settings are about precision, not speed. For reference, after adjusting the bed screws, our corners are within 0.04 mm and the 7 × 7 mesh spans 0.126 mm (holo plate, 65 °C, 10 min heat soak). The ACE speeds come from MPC561 on the drucktipps3d forum; we haven't measured their effect on time. Watch the first loads, and lower them if your ACE skips or grinds. On our printer the firmware also keeps `flush_multiplier` in `/userdata/app/gk/config/ams_config.cfg`; both are at 1.0.

### Macros

Plain G-code (no Jinja, which GoKlipper doesn't reliably support). They only home X and Y, never Z: Z homing probes the bed center, where a part may be. If Z isn't homed yet, the Z move at the end fails with "Must home axis first", which is harmless. The printer screen doesn't show `M117` messages, only Fluidd does.

- `MAINTENANCE_POSITION`: bed down, head front center
- `NOZZLE_CLEAN`: nozzle at 240 °C, head front, bed down (brass brush only)
- `PLATE_CHANGE`: bed down, head at the back
- `PREHEAT_PLA`: 210 °C / 60 °C
- `PREHEAT_PETG`: 240 °C / 75 °C
- `COOL_DOWN`: heaters and part fan off

### Why 10 Moonraker connections

Rinkhals caps Moonraker at 5 websocket connections to save memory. A few Fluidd tabs, OctoEverywhere and a phone app fill them up, and the next client is refused with "Maximum Number of Websocket Connections Reached". 10 has run fine on our printer since November 2026. We also turned off Mainsail, mDNS and Remote Display in Rinkhals to save RAM (Fluidd is enough).

## How to install the printer settings

No SSH needed.

1. Open Fluidd or Mainsail and go to **Configuration**.
2. Open `printer.custom.cfg` (or `moonraker.custom.conf`) and download a copy first.
3. Paste the blocks you want **at the end** of the file and save.
4. Restart the printer. Rinkhals merges these files at boot.
5. Check the result in `printer.generated.cfg` and `moonraker.generated.conf`.

To undo a change, delete its block and restart.

## Funssor aluminium bed

<img src="images/funssor-bed-kit.jpg" alt="Funssor aluminium bed kit for the Kobra S1: 8 mm aluminium plate, magnetic sheet, 1000 W silicone heater and springs" width="320" align="right">

The [`funssor/`](funssor/printer.custom.funssor.cfg) file is only for the Funssor bed: 8 mm aluminium plate, 1000 W mains silicone heater, NTC3950 sensor, 4 spring screws. It sets the bed PID measured on our bed at 65 °C, and reduces the Z travel to 247 mm (253 stock) because the plate is thicker. Run your own `PID_CALIBRATE HEATER=heater_bed TARGET=65` and use your values: every bed is a little different.

With this bed, the springs give way a little when probing, so the measured zero sits below the real surface. Our first layer is right with an Orca Z offset of −0.02 (`install_presets.py --funssor`).

<br clear="right">

## Pitfalls

- **Never use `TEMPERATURE_WAIT` in a G-code file.** Under GoKlipper it never returns: the print freezes and can't be cancelled. Only an emergency stop and a power cycle get you out.
- **`SET_GCODE_OFFSET` inside a print file is ignored** ([rinkhals-community #156](https://github.com/rinkhals-community/Rinkhals/issues/156)); sent live from Fluidd it works. Set the first layer height with Orca's Z offset instead.
- **Rinkhals auto-feed** ([#464](https://github.com/rinkhals-community/Rinkhals/issues/464)): when no filament is loaded, Rinkhals loads a slot as soon as the nozzle reaches target − 10 °C (190 °C or more), then the `T` of the file purges again. The FAST start keeps the cleaning temperature under 190 °C to stay out of its way.
- **Generated test files** must not copy the `; referenced_tools` line from another file, or the wrong slot gets loaded.
- **Boot loop protection:** if a Rinkhals boot is interrupted, the next boot runs the stock firmware (port 80 only, no SSH). To recover, put an empty file named `.enable-rinkhals` at the root of a USB stick, boot with it, then delete the file from the stick.
- **After a cancel**, wait about 2 minutes (filament cut and ACE retraction) before running a macro: the end of the cancel turns the heaters off. `print_stats.state` also goes back to *printing* for a moment during that sequence, so scripts waiting for the end must allow for it.
- **End of print:** after our end G-code lowers the bed, the firmware raises it to Z 2-4 for its filament cutter moves. This can't be prevented.
- **Single-core CPU:** the presets use a G-code resolution of 0.02 and no arc fitting, to avoid "Timer too close".

## Track your spools with Spool Master

<img src="images/spool-master-workshop.png" alt="Spool Master showing a Kobra S1 with its four ACE slots and the spool loaded in each" width="300" align="right">

We built [Spool Master](https://engageengine.ch/en/spool-master.html), a filament inventory app for iPhone and Android, and it knows the Kobra S1 under Rinkhals well:

- it connects to Moonraker on your network and shows the four ACE slots with the spool loaded in each;
- after each print, it takes the filament used from the right spool, per slot, from the G-code;
- it shows the print progress, the camera and the ACE dryer, and alerts you when a print ends, pauses or fails;
- it reads the NFC tags of Anycubic spools, so adding a spool to your stock takes one scan;
- an optional home relay (Docker) keeps all this working when you're away.

Free to download:

[<img src="https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/en-us?size=250x83" alt="Download on the App Store" height="50">](https://apps.apple.com/app/id6757678949)
[<img src="https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png" alt="Get it on Google Play" height="50">](https://play.google.com/store/apps/details?id=com.engagengine.nfc_anycubic)

<br clear="right">

## Thanks

- [Rinkhals](https://github.com/rinkhals-community/Rinkhals), now maintained by its community (current repository: [rinkhals-community/Rinkhals](https://github.com/rinkhals-community/Rinkhals)), and [jbatonnet](https://github.com/jbatonnet), who created it. They make all this possible. Docs: [rinkhals-community.github.io/Rinkhals](https://rinkhals-community.github.io/Rinkhals/).
- On the drucktipps3d forum: Spegeli, Kreativling and theMechanic for the start code without `G9111`, MPC561 for the ACE values and input shaper limits, and the Funssor users who shared their probing settings.
- si1m4ri11i0n and Ridethesky for the nozzle wiping idea.

## Also worth a look: Elegoo Centauri Carbon

Printing on an Elegoo Centauri Carbon? [PandaWorks Studios](https://github.com/Ganja-Panda/Elegoo-Centauri-Carbon-Series) shares carefully tested printer, filament and process profiles for the Centauri Carbon series, plus a HueForge library for Elegoo PLA colors. Every setting is checked on real prints, and it's a great place to start.

## License

[MIT](LICENSE). Not affiliated with Anycubic, Rinkhals or Elegoo.
