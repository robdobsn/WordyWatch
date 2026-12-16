import sys, colorsys
out_dir = sys.argv[1]
NAME = "Watch Face Front Layer Solid Swatches"

def shade(hexc, dl):
    r, g, b = (int(hexc[i:i+2], 16)/255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    l = min(1, max(0, l*(1+dl)))
    return "#%02X%02X%02X" % tuple(round(c*255) for c in colorsys.hls_to_rgb(h, l, sat))

BASE = "#5A657B"
SHADES = [(0.30, "lighter 30%"), (0.15, "lighter 15%"), (0, "BASE"), (-0.15, "darker 15%"), (-0.30, "darker 30%")]
CUT = 36.5            # final front layer size (mm)
SW = 42.0             # printed swatch size - 2.75 mm bleed each side of the cut
M, G = 15, 4.0        # left margin, gap between swatches
ROW = SW + 9          # row pitch (swatch + label)
Y0 = 16
COLS = 4

swatches = []         # (x, y) top-left of each swatch in page mm
el = []
for r, (dl, lab) in enumerate(SHADES):
    c = shade(BASE, dl)
    y = Y0 + r*ROW
    for k in range(COLS):
        x = M + k*(SW + G)
        swatches.append((x, y))
        el.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{SW}" height="{SW}" fill="{c}"/>')
        # centre-line alignment ticks just outside each edge
        cx, cy = x + SW/2, y + SW/2
        for x1, y1, x2, y2 in ((cx, y-0.5, cx, y-2), (cx, y+SW+0.5, cx, y+SW+2),
                               (x-0.5, cy, x-2, cy), (x+SW+0.5, cy, x+SW+2, cy)):
            el.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#000" stroke-width="0.15"/>')
        el.append(f'<text x="{cx:.2f}" y="{y+SW+5:.2f}" font-family="Arial" font-size="2.4" text-anchor="middle" fill="#000">{lab}  {c}</text>')

yb = Y0 + len(SHADES)*ROW + 2
el.append(f'<rect x="{M}" y="{yb}" width="50" height="3" fill="none" stroke="#000" stroke-width="0.2"/>')
for k in range(0, 51, 10):
    el.append(f'<line x1="{M+k}" y1="{yb}" x2="{M+k}" y2="{yb+5}" stroke="#000" stroke-width="0.2"/>')
el.append(f'<text x="{M+55}" y="{yb+3}" font-family="Arial" font-size="2.8" fill="#000">Must measure 50.0 mm. Print at 100%. Swatch {SW:.1f} mm, cut {CUT:.1f} mm (centred).</text>')
el.append(f'<text x="{M}" y="{yb+9}" font-family="Arial" font-size="2.6" fill="#000">Ticks mark each swatch centre line. Cut with "{NAME} Single Cut.dxf" (one square) or "... Full Sheet.dxf" (all, page-aligned).</text>')

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
<title>WordyWatch front layer - solid colour swatches for laser cutting</title>
{chr(10).join(el)}
</svg>'''
open(f"{out_dir}/{NAME}.svg", "w", encoding="utf8").write(svg)

# ---- DXF (R12, mm). CUT layer red, REFERENCE layer blue (don't cut) ----
def poly(layer, pts):
    s = ["0", "POLYLINE", "8", layer, "66", "1", "70", "1", "10", "0", "20", "0", "30", "0"]
    for x, y in pts:
        s += ["0", "VERTEX", "8", layer, "10", f"{x:.4f}", "20", f"{y:.4f}", "30", "0"]
    return s + ["0", "SEQEND", "8", layer]

def rect(layer, x, y, w, h):
    return poly(layer, [(x, y), (x+w, y), (x+w, y+h), (x, y+h)])

def dxf(path, ents):
    hdr = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC",
           "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "2",
           "0", "LAYER", "2", "CUT", "70", "0", "62", "1", "6", "CONTINUOUS",
           "0", "LAYER", "2", "REFERENCE", "70", "0", "62", "5", "6", "CONTINUOUS",
           "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    open(path, "w", newline="\r\n").write("\n".join(hdr + ents + ["0", "ENDSEC", "0", "EOF"]) + "\n")

inset = (SW - CUT)/2
# single swatch: origin at swatch bottom-left
dxf(f"{out_dir}/{NAME} Single Cut.dxf", rect("REFERENCE", 0, 0, SW, SW) + rect("CUT", inset, inset, CUT, CUT))
# whole sheet: origin at page bottom-left (DXF Y up, SVG Y down)
ents = rect("REFERENCE", 0, 0, 210, 297)
for x, y in swatches:
    yd = 297 - y - SW
    ents += rect("REFERENCE", x, yd, SW, SW) + rect("CUT", x+inset, yd+inset, CUT, CUT)
dxf(f"{out_dir}/{NAME} Full Sheet.dxf", ents)
print("swatches", len(swatches), "bottom text y", yb+9)
