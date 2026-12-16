import re, sys, colorsys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf8").read()
d = re.search(r'<path\s+id="rect1"[^>]*?\sd="([^"]+)"', s, re.S).group(1)
PX = 96/25.4
X0, Y0, W = 34.0881/PX, 22.3963/PX, 137.574/PX   # face bbox in mm (from inkscape --query-all)

def shade(hexc, dl):
    r, g, b = (int(hexc[i:i+2], 16)/255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    l = min(1, max(0, l*(1+dl)))
    return "#%02X%02X%02X" % tuple(round(c*255) for c in colorsys.hls_to_rgb(h, l, sat))

BASE = "#5A657B"
el = []
solid = d[:d.lower().index('z')+1]   # outer outline only (first subpath) = face square without letters
def face(x, y, fill, label, path=d):
    el.append(f'<g transform="translate({x-X0:.4f},{y-Y0:.4f})"><path d="{path}" fill="{fill}" stroke="none"/></g>')
    el.append(f'<text x="{x+W/2:.2f}" y="{y+W+4:.2f}" font-family="Arial" font-size="2.8" text-anchor="middle" fill="#000">{label}</text>')

M, G = 15, (180 - 4*W)/3
cols = [M + i*(W+G) for i in range(4)]
y1, y2 = 18, 18 + W + 12
for x, dl, lab in zip(cols, (-0.15, 0, 0.15, 0.30), ("darker 15%", "BASE", "lighter 15%", "lighter 30%")):
    c = shade(BASE, dl); face(x, y1, c, f"{lab}  {c}")
face(cols[0], y2, BASE, f"BASE  {BASE}")
face(cols[1], y2, BASE, f"BASE  {BASE}")
face(cols[2], y2, "#000000", "black light-block layer")
face(cols[3], y2, "#000000", "black light-block layer")

# solid squares (no letters) in the same colours as the top row
ys = y2 + W + 12
for x, dl, lab in zip(cols, (-0.15, 0, 0.15, 0.30), ("darker 15%", "BASE", "lighter 15%", "lighter 30%")):
    c = shade(BASE, dl); face(x, ys, c, f"{lab}  {c}  solid", solid)

# swatch strip: lightness x hue variations
y3 = ys + W + 14
el.append(f'<text x="{M}" y="{y3-2}" font-family="Arial" font-size="3" fill="#000">Colour match strip (L = lightness, H = hue shift in degrees)</text>')
sw = 180/8
i = 0
for dh in (-10, 0, 10):
    for dl in (-0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4, 0.5):
        r, g, b = (int(BASE[k:k+2], 16)/255 for k in (1, 3, 5))
        h, l, sat = colorsys.rgb_to_hls(r, g, b)
        h = (h + dh/360) % 1; l = min(1, max(0, l*(1+dl)))
        c = "#%02X%02X%02X" % tuple(round(v*255) for v in colorsys.hls_to_rgb(h, l, sat))
        x = M + (i % 8)*sw; yy = y3 + (i//8)*18
        el.append(f'<rect x="{x+0.5:.2f}" y="{yy:.2f}" width="{sw-1:.2f}" height="10" fill="{c}"/>')
        el.append(f'<text x="{x+sw/2:.2f}" y="{yy+12.6:.2f}" font-family="Arial" font-size="2.2" text-anchor="middle" fill="#000">L{dl:+.0%} H{dh:+d}</text>')
        el.append(f'<text x="{x+sw/2:.2f}" y="{yy+15.2:.2f}" font-family="Arial" font-size="2.2" text-anchor="middle" fill="#000">{c}</text>')
        i += 1

# scale check + notes
y4 = y3 + 3*18 + 6
el.append(f'<rect x="{M}" y="{y4}" width="50" height="3" fill="none" stroke="#000" stroke-width="0.2"/>')
for k in range(0, 51, 10):
    el.append(f'<line x1="{M+k}" y1="{y4}" x2="{M+k}" y2="{y4+5}" stroke="#000" stroke-width="0.2"/>')
el.append(f'<text x="{M+55}" y="{y4+3}" font-family="Arial" font-size="3" fill="#000">Must measure exactly 50.0 mm. Print at 100% / Actual size (no fit-to-page). Face = {W:.2f} mm square.</text>')
notes = ["Print on the coated (slightly rough) side of the film, unmirrored: with that side facing the glass the face reads correctly.",
         "Media: transparency/film, best quality. Let ink dry 24 h before fitting against the glass.",
         "Letters are unprinted (clear). Black layers can go under the colour layer to stop LED glow showing through the colour."]
for k, n in enumerate(notes):
    el.append(f'<text x="{M}" y="{y4+11+k*5}" font-family="Arial" font-size="2.8" fill="#000">{n}</text>')

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
<title>WordyWatch face - PETG blue-grey {BASE} - transparency print sheet</title>
{chr(10).join(el)}
</svg>'''
open(out, "w", encoding="utf8").write(svg)
print("face mm", round(W, 3), "gap", round(G, 2), "bottom y", y4+11+2*5)
