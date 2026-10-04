import re, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = sys.argv[1]; OUT = sys.argv[2]
FD = "C:/Windows/Fonts/"
F = lambda n, s: ImageFont.truetype(FD + n, s)
W, H, SS = 1280, 392, 2
AMBER = (240, 180, 41)

def spaced(d, xy, text, font, fill, track=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track

def glow(l, r, g=1.0):
    im = l.filter(ImageFilter.GaussianBlur(r))
    return Image.eval(im, lambda v: min(255, int(v*g))) if g != 1 else im

s = open(S+"/src/fw/4-firmware/lib/gem_core/artwork/eye_mask.h", encoding="utf-8", errors="replace").read()
i = s.index("gem_eye_grid_L"); j = s.index("{", i); k = s.index("};", j)
grid = []
for line in s[j+1:k].splitlines():
    n = re.findall(r'\d+', line.split("/*")[0])
    if len(n) >= 20: grid.append([int(v) for v in n])
N = len(grid)

base = Image.new("RGB", (W*SS, H*SS), (7, 8, 11))
art = Image.new("RGB", (W*SS, H*SS), (0, 0, 0))
ad = ImageDraw.Draw(art)
dim = Image.new("RGB", (W*SS, H*SS), (0, 0, 0))
dimd = ImageDraw.Draw(dim)

PANEL = 326*SS
PX, PY = 46*SS, 22*SS
step = PANEL/(N-1)
r_on = step*0.42
r_off = step*0.17
COL = {1: (72, 80, 100), 2: (247, 172, 28), 3: (255, 255, 255)}
for row in range(N):
    for col in range(N):
        if row % 2 == 1 and col % 2 == 1:      # no LED at this lattice site
            continue
        cx = PX + col*step; cy = PY + row*step
        v = grid[row][col]
        if v == 0:
            dimd.ellipse([cx-r_off, cy-r_off, cx+r_off, cy+r_off], fill=(30, 33, 41))
        else:
            rr = r_on if v != 3 else r_on*1.15
            ad.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], fill=COL[v])

base.paste(dim, (0, 0), dim.convert("L").point(lambda v: 255 if v > 8 else 0))
base = Image.blend(base, glow(art, 12*SS, 1.9), 0.82)
base = Image.blend(base, glow(art, 3.5*SS, 1.15), 0.55)
base.paste(art, (0, 0), art.convert("L").point(lambda v: 255 if v > 20 else 0))

d = ImageDraw.Draw(base)
TX = PX + PANEL + 72*SS
d.rectangle([TX-26*SS, 104*SS, TX-20*SS, 244*SS], fill=AMBER)
spaced(d, (TX, 86*SS), "SOURCE 1  \u2014  THE PRODUCT", F("seguisb.ttf", 17*SS), (152, 122, 62), 2.0*SS)
tl = Image.new("RGB", (W*SS, H*SS), (0, 0, 0)); ImageDraw.Draw(tl).text((TX, 100*SS), "GEM", font=F("impact.ttf", 128*SS), fill=AMBER)
base = Image.blend(base, glow(tl, 15*SS, 1.5), 0.55)
d = ImageDraw.Draw(base)
d.text((TX, 100*SS), "GEM", font=F("impact.ttf", 128*SS), fill=(255, 238, 196))
spaced(d, (TX+6*SS, 252*SS), "WEARABLE LED EYE PANELS", F("seguisb.ttf", 24*SS), (228, 234, 242), 1.7*SS)
d.text((TX+8*SS, 288*SS), "1825 LEDs \u00d7 2 eyes   \u00b7   ESP32-S3   \u00b7   15 W", font=F("consola.ttf", 19*SS), fill=(132, 142, 158))
f_l = F("consola.ttf", 15*SS)
d.text((PX+6*SS, PY+PANEL+16*SS), "the shipped eye artwork, on the real 49\u00d749 lattice", font=f_l, fill=(96, 104, 118))

RX = 1020*SS
d.line([RX-30*SS, 92*SS, RX-30*SS, 318*SS], fill=(42, 38, 28), width=max(1,int(1.5*SS)))
f_k = F("consola.ttf", 16*SS); f_v = F("seguisb.ttf", 20*SS)
stats = [("PANEL", "100.32 × 88.32 mm flex"), ("LATTICE", "49 × 49, 576 open"),
         ("CHAINS", "4 per eye, 8 total"), ("CELL", "10 Ah Li-ion"), ("BOARDS", "3")]
yy = 96*SS
for kk, vv in stats:
    spaced(d, (RX, yy), kk, f_k, (128, 104, 56), 1.4*SS)
    d.text((RX, yy+19*SS), vv, font=f_v, fill=(214, 222, 233))
    yy += 46*SS
base.resize((W, H), Image.LANCZOS).save(OUT)
print("wrote", OUT, os.path.getsize(OUT)//1024, "KB")
