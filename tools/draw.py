#!/usr/bin/env python3
"""Offline renderer (PIL) for the wordless reindeer-nap picture.
The shipped entrypoint main.py is stdlib-only and copies entry.png;
this script is how entry.png was drawn. Supersampled 2x, down to 1024."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = 1024 * S
img = Image.new("RGB", (W, W), (16, 24, 64))
d = ImageDraw.Draw(img, "RGBA")
random.seed(1220)

def C(hexs, a=255):
    h = hexs.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

# ---- sky gradient ----
top, mid, bot = (10, 16, 54), (28, 42, 102), (74, 92, 158)
for y in range(W):
    t = y / W
    if t < 0.55:
        k = t / 0.55
        col = tuple(int(top[i] + (mid[i]-top[i])*k) for i in range(3))
    else:
        k = (t-0.55)/0.45
        col = tuple(int(mid[i] + (bot[i]-mid[i])*k) for i in range(3))
    d.line([(0, y), (W, y)], fill=col+(255,))

# stars
for _ in range(260):
    x, y = random.uniform(0, W), random.uniform(0, W*0.62)
    r = random.uniform(1.5, 4.5)
    a = random.randint(90, 255)
    d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 244, 200, a))
for _ in range(26):  # sparkle crosses
    x, y = random.uniform(0, W), random.uniform(0, W*0.5)
    r = random.uniform(8, 16)
    d.line([(x-r, y), (x+r, y)], fill=(255,255,230,160), width=3)
    d.line([(x, y-r), (x, y+r)], fill=(255,255,230,160), width=3)

# moon + glow (top right)
mx, my, mr = 1710, 300, 175
glow = Image.new("RGBA", (W, W), (0,0,0,0))
gd = ImageDraw.Draw(glow)
for rr, aa in [(mr*2.6, 26), (mr*2.0, 40), (mr*1.5, 60)]:
    gd.ellipse([mx-rr, my-rr, mx+rr, my+rr], fill=(255, 238, 180, aa))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0,0))
d = ImageDraw.Draw(img, "RGBA")
d.ellipse([mx-mr, my-mr, mx+mr, my+mr], fill=C("#fdf3c8"))
for cx, cy, cr in [(mx-60, my-40, 34), (mx+55, my+60, 26), (mx+80, my-70, 20), (mx-95, my+75, 18)]:
    d.ellipse([cx-cr, cy-cr, cx+cr, cy+cr], fill=C("#f0dfae"))

# distant rooftops + pines silhouette
sil = C("#1b2752")
roofs = [(0, 1080), (0, 940), (180, 860), (360, 940), (360, 1080)]
d.polygon(roofs, fill=sil)
d.polygon([(300,1080),(300,970),(520,880),(740,970),(740,1080)], fill=C("#222f5e"))
d.polygon([(1500,1080),(1500,950),(1720,860),(1940,950),(2048,900),(2048,1080)], fill=sil)
# chimneys + warm windows
for x, y in [(120, 880), (600, 905), (1820, 885)]:
    d.rectangle([x, y-70, x+52, y+30], fill=sil)
    d.rectangle([x-6, y-82, x+58, y-62], fill=C("#e8eefc"))
for x, y in [(90,980),(210,1010),(430,990),(580,1020),(1600,990),(1780,1010),(1930,980)]:
    d.rounded_rectangle([x, y, x+44, y+56], 6, fill=C("#ffd873"))
    d.line([(x+22,y),(x+22,y+56)], fill=C("#8a5a1e"), width=4)
    d.line([(x,y+28),(x+44,y+28)], fill=C("#8a5a1e"), width=4)
# pines
def pine(x, base, h, col):
    d.rectangle([x-10, base-40, x+10, base], fill=C("#4a2f1d"))
    for i in range(3):
        wdt = h*0.34*(1-i*0.22); yy = base-30-i*h*0.28
        d.polygon([(x-wdt, yy), (x+wdt, yy), (x, yy-h*0.42)], fill=col)
        d.polygon([(x-wdt*0.55, yy-h*0.20), (x+wdt*0.55, yy-h*0.20), (x, yy-h*0.42)], fill=C("#dfe9fb", 200))
for x, h in [(60,300),(790,340),(900,260),(1420,300),(2000,360)]:
    pine(x, 1140, h, C("#173d33"))

# ---- snow ground ----
d.ellipse([-500, 980, 1500, 1750], fill=C("#dbe7fb"))
d.ellipse([500, 1040, 2600, 1900], fill=C("#eef4ff"))
d.rectangle([0, 1500, W, W], fill=C("#eef4ff"))
d.ellipse([-300, 1420, 1200, 2050], fill=C("#f7faff"))
# soft shadows / drifts shading
for box in [(80,1580,900,1720),(1050,1620,2050,1780)]:
    d.ellipse(box, fill=C("#c9d9f6", 120))
# falling snow dots
for _ in range(180):
    x, y = random.uniform(0, W), random.uniform(0, W)
    r = random.uniform(2, 7)
    d.ellipse([x-r, y-r, x+r, y+r], fill=(255,255,255,random.randint(70,190)))

def thick_line(pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width/2
        d.ellipse([x-r, y-r, x+r, y+r], fill=fill)

def rot_ellipse(cx, cy, w, h, angle, fill, outline=None, ow=0):
    layer = Image.new("RGBA", (int(w*1.6), int(h*1.6)), (0,0,0,0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([(layer.width-w)/2, (layer.height-h)/2, (layer.width+w)/2, (layer.height+h)/2],
               fill=fill, outline=outline, width=ow)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(cx-layer.width/2), int(cy-layer.height/2)), layer)
    return ImageDraw.Draw(img, "RGBA")

def gift(x, y, w, h, body, ribbon, angle=0):
    layer = Image.new("RGBA", (w+80, h+80), (0,0,0,0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([40, 40, 40+w, 40+h], 14, fill=C(body))
    ld.rectangle([40+w/2-16, 40, 40+w/2+16, 40+h], fill=C(ribbon))
    ld.rectangle([40, 40+h/2-13, 40+w, 40+h/2+13], fill=C(ribbon))
    # bow
    ld.ellipse([40+w/2-58, 2, 40+w/2-4, 48], outline=C(ribbon), width=13)
    ld.ellipse([40+w/2+4, 2, 40+w/2+58, 48], outline=C(ribbon), width=13)
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(x-layer.width/2), int(y-layer.height/2)), layer)
    return ImageDraw.Draw(img, "RGBA")

# ================= SLEIGH (left, waiting, piled high) =================
# shadow
d.ellipse([60, 1560, 860, 1700], fill=C("#b9cdef", 160))
# gifts pile behind sleigh body
d = gift(300, 1010, 300, 240, "#2e7d5b", "#ffd166", -6)
d = gift(560, 980, 260, 220, "#7b4fa6", "#ffd166", 7)
d = gift(430, 830, 280, 210, "#d6455a", "#ffe9a8", -3)
d = gift(640, 1130, 190, 160, "#2f6fb2", "#ffffff", 10)
d = gift(190, 1160, 180, 150, "#e8933a", "#7b2d8b", -9)
# big sack
d.ellipse([360, 900, 600, 1180], fill=C("#8a5a33"))
d.polygon([(430,920),(540,920),(500,800),(470,800)], fill=C("#754a28"))
d.ellipse([440, 790, 530, 850], fill=C("#96683c"))
d.ellipse([400,960,520,1100], fill=C("#96683c",160))
d.rounded_rectangle([430,1020,520,1110], 12, fill=C("#754a28"))
d = gift(485, 780, 170, 130, "#2e7d5b", "#ff5a5a", 12)
# sleigh body: curved red hull
hull = [(90,1240),(760,1240),(700,1460),(560,1540),(240,1540),(130,1440)]
d.polygon(hull, fill=C("#b01e2e"))
d.polygon([(90,1240),(760,1240),(730,1330),(120,1330)], fill=C("#cf2b3d"))
# gold trim + curl front (right side toward reindeer)
thick_line([(110,1345),(740,1345)], C("#f2b544"), 22)
d.arc([640, 1120, 860, 1340], start=270, end=150, fill=C("#f2b544"), width=34)
d.ellipse([742, 1132, 792, 1182], fill=C("#f2b544"))
# seat back left
d.rounded_rectangle([80, 1060, 210, 1300], 40, fill=C("#8f1626"))
d.rounded_rectangle([100, 1085, 190, 1280], 30, fill=C("#cf2b3d"))
# runners
thick_line([(70,1635),(820,1635)], C("#8a5a1e"), 26)
d.arc([760, 1500, 940, 1670], start=300, end=90, fill=C("#8a5a1e"), width=26)
for x in (210, 430, 650):
    thick_line([(x,1530),(x-30,1635)], C("#6e4514"), 24)
# string lights along hull
bulb_cols = ["#ffd166", "#ff5a5a", "#5ad18a", "#5ab2ff", "#ff9de2"]
for i in range(9):
    x = 150 + i*70; y = 1405 + int(26*math.sin(i*1.1))
    d.ellipse([x-17, y-17, x+17, y+17], fill=C(bulb_cols[i % 5]))
    d.ellipse([x-6, y-9, x+4, y+1], fill=(255,255,255,200))
# lantern hanging at front curl
thick_line([(767,1180),(767,1245)], C("#5a3a10"), 8)
d.rounded_rectangle([722, 1245, 812, 1375], 18, fill=C("#3a2c18"))
d.rounded_rectangle([738, 1265, 796, 1355], 12, fill=C("#ffca6a"))
d.ellipse([752, 1288, 782, 1332], fill=C("#fff3c4"))

# slack reins from sleigh front drooping into snow toward reindeer
thick_line([(800,1300),(960,1420),(1120,1470),(1260,1400)], C("#5a3418"), 16)
thick_line([(800,1340),(980,1500),(1150,1540),(1270,1460)], C("#6e421f"), 13)

# ================= REINDEER sprawled center =================
# shadow
d.ellipse([620, 1560, 1720, 1760], fill=C("#b9cdef", 170))
brown, dark, cream = "#a06a3f", "#7d4f2a", "#f3e0c2"
# far legs splayed (behind body)
thick_line([(820,1480),(660,1620),(560,1600)], C(dark), 78)   # hind far, hoof left
thick_line([(1280,1500),(1420,1650),(1540,1630)], C(dark), 72) # front far
for hx, hy in [(545,1595),(1560,1625)]:
    d.ellipse([hx-52, hy-40, hx+52, hy+40], fill=C("#3d2a1a"))
# tail
d.polygon([(700,1240),(600,1170),(640,1330)], fill=C(cream))
# body: big horizontal barrel, slightly tilted, sunk in snow
d = rot_ellipse(1050, 1360, 920, 520, 4, C(brown))
# belly patch
d = rot_ellipse(1080, 1460, 640, 330, 4, C(cream))
# snow blanket over hindquarters (he's been there a while!)
d.ellipse([620, 1090, 1020, 1290], fill=C("#f7faff"))
d.ellipse([680, 1110, 960, 1250], fill=C("#ffffff"))
for bx in (700,820,940):
    d.ellipse([bx,1200,bx+70,1300], fill=C("#ffffff"))
for x, y, r in [(720,1210,10),(830,1180,8),(920,1240,9),(780,1290,7)]:
    d.ellipse([x-r,y-r,x+r,y+r], fill=C("#cfe0fa"))
# near legs: one kicked up bent, one stretched
thick_line([(860,1520),(760,1700),(880,1760)], C(brown), 88)
d.ellipse([830,1715,945,1805], fill=C("#3d2a1a"))  # hoof
thick_line([(1240,1540),(1380,1720),(1510,1700)], C(brown), 80)
d.ellipse([1465,1655,1575,1745], fill=C("#3d2a1a"))
# spots on flank
for x, y, r in [(980,1280,26),(1080,1330,20),(900,1360,18)]:
    d.ellipse([x-r,y-r,x+r,y+r], fill=C("#b98355", 200))

# ---- harness HALF ON: chest strap buckled, second strap dangling loose ----
# chest strap (on)
thick_line([(1300,1170),(1380,1380),(1340,1560)], C("#b01e2e"), 56)
for t in range(6):  # gold bells on chest strap
    x = 1312 + int(46*math.sin(t*0.9)); y = 1210 + t*62
    d.ellipse([x-26,y-26,x+26,y+26], fill=C("#f2b544"))
    d.line([(x-14,y+8),(x+14,y+8)], fill=C("#8a5a1e"), width=6)
    d.ellipse([x-6,y+2,x+6,y+14], fill=C("#8a5a1e"))
# buckle
d.rounded_rectangle([1318, 1330, 1408, 1420], 16, outline=C("#f2b544"), width=18)
# dangling unbuckled strap trailing into snow with bells
thick_line([(1240,1200),(1180,1420),(1220,1620),(1120,1740)], C("#b01e2e"), 44)
for x, y in [(1195,1480),(1215,1625),(1140,1735)]:
    d.ellipse([x-28,y-28,x+28,y+28], fill=C("#f2b544"))
    d.line([(x-15,y+9),(x+15,y+9)], fill=C("#8a5a1e"), width=6)
# loose strap end flopped on snow + empty buckle hole row
thick_line([(1120,1740),(980,1790),(880,1760)], C("#8f1626"), 38)

# ---- head resting on gift pillow, turned toward Santa (right) ----
# gift pillow under chin
d = gift(1280, 1560, 330, 220, "#2e7d5b", "#ffd166", -4)
# neck
thick_line([(1180,1300),(1260,1330)], C(brown), 190)
# antlers (behind head) - big branching, one with Santa hat flopped, one with ornament
def antler(base, pts_list, col="#6e4a26"):
    for pts, wdt in pts_list:
        thick_line(pts, C(col), wdt)
antler((1320,1130), [
    ([(1210,1150),(1120,950),(1080,770)], 34),
    ([(1145,990),(1020,910),(950,800)], 24),
    ([(1105,860),(1025,770)], 20),
    ([(1085,790),(1150,670)], 20),
])
antler((1460,1110), [
    ([(1350,1130),(1390,910),(1450,730)], 34),
    ([(1375,960),(1490,870),(1570,770)], 24),
    ([(1420,820),(1530,750)], 20),
    ([(1445,750),(1410,620)], 20),
])
# ornament dangling from right antler + string lights tangled
thick_line([(1570,770),(1570,840)], C("#dddddd"), 5)
d.ellipse([1532,840,1608,916], fill=C("#d6455a"))
d.ellipse([1550,858,1572,880], fill=(255,255,255,210))
for i, (x, y) in enumerate([(1160,1020),(1100,890),(1370,990),(1430,810)]):
    d.ellipse([x-16,y-16,x+16,y+16], fill=C(bulb_cols[i % 5]))
# head
d = rot_ellipse(1290, 1290, 430, 360, -8, C(brown))
# muzzle
d = rot_ellipse(1440, 1380, 300, 220, -8, C(cream))
# red nose, dimmed / half-lit (sleeping!)
d.ellipse([1528, 1310, 1632, 1406], fill=C("#c22e3a"))
d.ellipse([1552, 1328, 1586, 1360], fill=(255,255,255,190))
# nostril + droopy mouth line, tongue tip out
d.arc([1440,1390,1560,1480], start=10, end=110, fill=C("#5a3a20"), width=10)
d.ellipse([1488,1458,1548,1520], fill=C("#e88aa0"))
# ears: one flopped down
d = rot_ellipse(1140, 1220, 200, 90, 38, C(dark))
d = rot_ellipse(1148, 1228, 130, 52, 38, C("#e8b48a"))
d = rot_ellipse(1370, 1130, 190, 86, -30, C(dark))
d = rot_ellipse(1376, 1138, 120, 48, -30, C("#e8b48a"))
# THE EYE: one cracked open, guilty sideways glance at Santa; other shut
# open eye (right, toward Santa)
d.ellipse([1348, 1232, 1442, 1316], fill=C("#ffffff"))
d.ellipse([1398, 1252, 1440, 1306], fill=C("#2a1a10"))  # pupil pushed right = looking at Santa
d.ellipse([1412, 1262, 1428, 1278], fill=(255,255,255,255))
# heavy eyelid half covering it
d.pieslice([1342, 1218, 1448, 1322], start=180, end=360, fill=C(brown))
thick_line([(1350,1272),(1438,1262)], C("#5a3a20"), 9)
# raised guilty eyebrow
d.arc([1338,1180,1452,1256], start=200, end=335, fill=C("#5a3a20"), width=13)
# closed eye (left) happy arc + lashes
d.arc([1200,1240,1290,1310], start=15, end=165, fill=C("#3d2a1a"), width=12)
for x in (1216, 1245, 1274):
    thick_line([(x,1298),(x-6,1322)], C("#3d2a1a"), 8)
# cheek blush
d.ellipse([1250,1340,1340,1400], fill=C("#e8937a", 150))
# nightcap flopped over left antler base
d.polygon([(1160,1170),(1280,1100),(1200,950),(1110,1020)], fill=C("#2f6fb2"))
d.ellipse([1080,970,1160,1050], fill=C("#ffffff"))
thick_line([(1150,1160),(1270,1095)], C("#ffffff"), 34)
for x, y in [(1190,1070),(1225,1020)]:
    d.ellipse([x-12,y-12,x+12,y+12], fill=C("#ffd166"))

# ---- alarm clock in snow, ringing, ignored ----
ax, ay = 1080, 1870
# ringing motion arcs
for r in (150, 195):
    d.arc([ax-r, ay-r, ax+r, ay+r], start=200, end=300, fill=C("#ffd166"), width=14)
    d.arc([ax-r, ay-r, ax+r, ay+r], start=-60, end=40, fill=C("#ffd166"), width=14)
d.ellipse([ax-125, ay-125, ax+125, ay+125], fill=C("#d6455a"))
d.ellipse([ax-102, ay-102, ax+102, ay+102], fill=C("#fff8e8"))
# bells on top
d.pieslice([ax-150, ay-190, ax-30, ay-90], start=90, end=270, fill=C("#f2b544"))
d.pieslice([ax+30, ay-190, ax+150, ay-90], start=270, end=90, fill=C("#f2b544"))
thick_line([(ax-90,ay-120),(ax-60,ay-95)], C("#8a5a1e"), 12)
thick_line([(ax+90,ay-120),(ax+60,ay-95)], C("#8a5a1e"), 12)
# hands: nearly midnight, both near 12
thick_line([(ax,ay),(ax+8,ay-78)], C("#2a1a10"), 15)
thick_line([(ax,ay),(ax-52,ay-58)], C("#2a1a10"), 12)
d.ellipse([ax-14,ay-14,ax+14,ay+14], fill=C("#d6455a"))
for ang in range(0, 360, 30):
    x1 = ax + 82*math.cos(math.radians(ang)); y1 = ay + 82*math.sin(math.radians(ang))
    d.ellipse([x1-7,y1-7,x1+7,y1+7], fill=C("#8a7a5a"))
# little legs
thick_line([(ax-70,ay+105),(ax-95,ay+155)], C("#8a5a1e"), 16)
thick_line([(ax+70,ay+105),(ax+95,ay+155)], C("#8a5a1e"), 16)

# ================= SANTA right, hands on hips, tapping foot =================
sx = 1820
d.ellipse([sx-190, 1700, sx+200, 1820], fill=C("#b9cdef", 170))
# boots: one planted, one tapping (lifted, motion lines)
d.rounded_rectangle([sx-175, 1595, sx-35, 1675], 26, fill=C("#2a1a10"))  # tapping toe lifted
d.rounded_rectangle([sx+30, 1660, sx+175, 1745], 26, fill=C("#2a1a10"))
for i in range(3):
    d.line([(sx-215-i*22,1620+i*26),(sx-175-i*22,1620+i*26)], fill=C("#7a93c4"), width=10)
# legs
d.rectangle([sx-140, 1440, sx-35, 1620], fill=C("#b01e2e"))
d.rectangle([sx+40, 1480, sx+145, 1680], fill=C("#b01e2e"))
d.rectangle([sx-140, 1565, sx-35, 1610], fill=C("#ffffff"))
d.rectangle([sx+40, 1620, sx+145, 1665], fill=C("#ffffff"))
# round belly coat
d = rot_ellipse(sx, 1230, 430, 560, 0, C("#cf2b3d"))
# coat trim + belt
thick_line([(sx,1010),(sx,1490)], C("#ffffff"), 44)
d.rectangle([sx-205, 1300, sx+205, 1385], fill=C("#2a1a10"))
d.rounded_rectangle([sx-58, 1308, sx+58, 1378], 12, outline=C("#f2b544"), width=18)
d.rounded_rectangle([sx-210, 1445, sx+210, 1535], 40, fill=C("#ffffff"))  # hem fluff
d.rectangle([sx-205, 1300, sx+205, 1385], fill=C("#2a1a10"))
d.rounded_rectangle([sx-58, 1308, sx+58, 1378], 12, outline=C("#f2b544"), width=18)
# arms akimbo: elbows out, hands on hips
thick_line([(sx-165,1080),(sx-270,1240),(sx-185,1360)], C("#cf2b3d"), 100)
thick_line([(sx+165,1080),(sx+255,1240),(sx+185,1360)], C("#cf2b3d"), 100)
d.ellipse([sx-245,1315,sx-145,1415], fill=C("#f2c49b"))  # hands
d.ellipse([sx+145,1315,sx+245,1415], fill=C("#f2c49b"))
d.ellipse([sx-285,1195,sx-195,1290], fill=C("#ffffff"))  # cuffs
d.ellipse([sx+180,1195,sx+270,1290], fill=C("#ffffff"))
# head + beard
d.ellipse([sx-135, 700, sx+135, 970], fill=C("#f2c49b"))
d.polygon([(sx-150,830),(sx+150,830),(sx+95,1160),(sx,1220),(sx-95,1160)], fill=C("#ffffff"))
d.ellipse([sx-155, 800, sx+155, 1010], fill=C("#ffffff"))
d.ellipse([sx-120, 720, sx+120, 940], fill=C("#f2c49b"))
# moustache + mouth (flat, unimpressed) under nose
d.ellipse([sx-105, 855, sx+105, 935], fill=C("#ffffff"))
d.ellipse([sx-34, 825, sx+34, 885], fill=C("#e88a7a"))  # nose
thick_line([(sx-42,925),(sx+42,925)], C("#8a4a3a"), 11)  # flat mouth
# eyes looking down-left at reindeer, brows angled
for ex in (sx-68, sx+68):
    d.ellipse([ex-26, 772, ex+26, 822], fill=C("#ffffff"))
    d.ellipse([ex-24, 788, ex+2, 818], fill=C("#2a1a10"))  # pupils down-left
thick_line([(sx-100,752),(sx-38,772)], C("#ffffff"), 20)  # angry brows
thick_line([(sx+100,752),(sx+38,772)], C("#ffffff"), 20)
# cheeks
d.ellipse([sx-125,820,sx-70,865], fill=C("#e8937a",160))
d.ellipse([sx+70,820,sx+125,865], fill=C("#e8937a",160))
# hat flopped
d.polygon([(sx-150,745),(sx+150,745),(sx+20,515),(sx-190,600),(sx-215,700)], fill=C("#cf2b3d"))
thick_line([(sx-155,740),(sx+155,740)], C("#ffffff"), 58)
d.ellipse([sx-262,665,sx-172,755], fill=C("#ffffff"))
# pocket watch dangling from hand? small clock in left hand area - skip, alarm covers it


# foreground: slack rein drooping in snow from sleigh to the half-on harness
thick_line([(800,1500),(930,1630),(1060,1650),(1140,1560)], C("#5a3418",200), 13)
# unbuckled strap flopped over the gift pillow, bells in the snow
thick_line([(1215,1330),(1130,1500),(1150,1680),(1040,1800)], C("#b01e2e"), 42)
for x, y in [(1145,1540),(1152,1685),(1055,1795)]:
    d.ellipse([x-27,y-27,x+27,y+27], fill=C("#f2b544"))
    d.line([(x-14,y+8),(x+14,y+8)], fill=C("#8a5a1e"), width=6)
d.ellipse([1492,1322,1600,1422], fill=C("#d92b3a"))
d.ellipse([1518,1342,1554,1376], fill=(255,255,255,210))
# Zzz rising from the nose, clear of Santa
try:
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 95)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 150)
    f3 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 225)
except Exception:
    f1 = f2 = f3 = ImageFont.load_default()
for (x, y, f, col) in [(1520,1130,f1,"#bcd6ff"),(1450,950,f2,"#d6e6ff"),(1310,700,f3,"#ffffff")]:
    d.text((x+5, y+5), "Z", font=f, fill=C("#27407e", 210))
    d.text((x, y), "Z", font=f, fill=C(col))

# foreground snow sparkles + a couple of gifts front-left
d = gift(230, 1840, 230, 180, "#7b4fa6", "#ffd166", 5)
d = gift(470, 1900, 180, 140, "#d6455a", "#ffffff", -7)
for _ in range(90):
    x, y = random.uniform(0, W), random.uniform(W*0.72, W)
    r = random.uniform(2, 5)
    d.ellipse([x-r,y-r,x+r,y+r], fill=(255,255,255,random.randint(120,255)))
# vignette-ish warm glow center
warm = Image.new("RGBA", (W, W), (0,0,0,0))
wd = ImageDraw.Draw(warm)
wd.ellipse([300, 700, 1900, 1950], fill=(255, 190, 110, 26))
img = Image.alpha_composite(img.convert("RGBA"), warm).convert("RGB")
img = img.resize((1024, 1024), Image.LANCZOS)
img.save("/tmp/reindeer/entry.png", optimize=True)
print("saved")
