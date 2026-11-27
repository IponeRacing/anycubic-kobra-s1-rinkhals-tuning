"""OrcaSlicer post-processing script for the Kobra S1 FAST start.

Orca calls it after each slice with the G-code path as last argument.
It comments out the initial tool change Orca adds ("T<n> ; change extruder"
before the first layer): the FAST start already loaded the slot with
T[initial_tool], and a second T would make a useless "T2 -> T2" purge.

Orca: Process > Others > Post-processing scripts:
    "<path to python>" "<path to>/postprocess_kobra.py"
On Windows, do not end the line with ";": it sticks to the path and fails.
"""
import sys

p = sys.argv[-1]
L = open(p, encoding="utf-8", errors="surrogateescape").read().split("\n")
try:
    i1 = next(i for i, l in enumerate(L) if l.startswith(";LAYER_CHANGE"))
except StopIteration:
    sys.exit(0)
seen_start_T = False
for i in range(i1):
    l = L[i]
    if l[:1] == "T" and l[1:2].isdigit():
        if "change extruder" in l and seen_start_T:
            L[i] = "; " + l + " (removed by postprocess_kobra.py)"
        else:
            seen_start_T = True
open(p, "w", encoding="utf-8", errors="surrogateescape", newline="\n").write("\n".join(L))
