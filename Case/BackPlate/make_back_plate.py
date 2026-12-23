import sys
# Back plate: 0.1 mm stainless steel, fits the 35 mm square recess on the back of the case
RECESS = 35.0
CLEAR = 0.1                 # clearance per side
SIZE = RECESS - 2*CLEAR     # 34.8 mm
out = sys.argv[1] if len(sys.argv) > 1 else "Back Plate 34.8mm.dxf"

def poly(layer, pts):
    s = ["0", "POLYLINE", "8", layer, "66", "1", "70", "1", "10", "0", "20", "0", "30", "0"]
    for x, y in pts:
        s += ["0", "VERTEX", "8", layer, "10", f"{x:.4f}", "20", f"{y:.4f}", "30", "0"]
    return s + ["0", "SEQEND", "8", layer]

hdr = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC",
       "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "1",
       "0", "LAYER", "2", "CUT", "70", "0", "62", "1", "6", "CONTINUOUS",
       "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
ents = poly("CUT", [(0, 0), (SIZE, 0), (SIZE, SIZE), (0, SIZE)])
open(out, "w", newline="\r\n").write("\n".join(hdr + ents + ["0", "ENDSEC", "0", "EOF"]) + "\n")
print(out, SIZE, "mm square")
