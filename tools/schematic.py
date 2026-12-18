"""Draw the RobotDog wiring schematic to docs/RobotDog_Schematic.pdf (units: mm on A4 landscape)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

OUT = Path(__file__).resolve().parents[1] / "docs" / "RobotDog_Schematic.pdf"
RED, BLK, ORG, BLU, GRY = "#C00000", "#202020", "#E07000", "#1F4E78", "#606060"

fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.set_aspect("equal"); ax.axis("off")


def wire(pts, c=BLK, lw=1.4):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round")


def dot(x, y, c=BLK):
    ax.add_patch(Circle((x, y), 1.0, color=c, zorder=5))


def box(x, y, w, h, title, sub="", fc="#F2F2F2"):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=BLK, lw=1.3, zorder=3))
    ax.text(x + w / 2, y + h - 4, title, ha="center", va="top", fontsize=8.5, weight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h - 10, sub, ha="center", va="top", fontsize=6.5, color=GRY, zorder=4, linespacing=1.4)


def resistor(x, y_top, y_bot, label):
    n, amp = 6, 2.0
    seg = (y_top - y_bot - 8) / n
    pts = [(x, y_top), (x, y_top - 4)]
    for i in range(n):
        pts.append((x + (amp if i % 2 == 0 else -amp), y_top - 4 - seg * (i + 0.5)))
    pts += [(x, y_bot + 4), (x, y_bot)]
    wire(pts)
    ax.text(x - 4, (y_top + y_bot) / 2, label, ha="right", va="center", fontsize=7)


# title
ax.text(10, 202, "RobotDog: wiring schematic", fontsize=14, weight="bold")
ax.text(10, 195, "ESP32 DevKit V1 + 8 x MG90S (2 per leg)  |  2026-12-11", fontsize=8, color=GRY)

# battery + XT60
box(15, 120, 40, 40, "LiPo 2S", "7.4 V nominal\n6.6 - 8.4 V\n1500 mAh 50C", fc="#FFF2CC")
ax.text(53, 150, "+", ha="right", va="center", fontsize=9, color=RED, weight="bold", zorder=4)
ax.text(53, 128, "-", ha="right", va="center", fontsize=11, weight="bold", zorder=4)
ax.add_patch(Rectangle((60, 123), 10, 32, fc="#FFE699", ec=BLK, lw=1.0, zorder=3))
ax.text(65, 158, "XT60", ha="center", fontsize=7, weight="bold")
wire([(55, 150), (80, 150)], RED)
wire([(55, 128), (78, 128), (78, 45)])

# toggle switch
ax.add_patch(Circle((81, 150), 1.2, fc="white", ec=BLK, zorder=5))
ax.add_patch(Circle((93, 150), 1.2, fc="white", ec=BLK, zorder=5))
wire([(82, 150.5), (92, 156)], BLK, 1.6)
ax.text(87, 160, "SWITCH 6A+", ha="center", fontsize=7, weight="bold")
wire([(94, 150), (120, 150)], RED)
dot(100, 150, RED)

# UBEC
box(120, 120, 40, 40, "UBEC", "7A, 5 V out\nin: 2-8S", fc="#DDEBF7")
ax.text(122, 150, "IN+", fontsize=6, va="center", zorder=4)
ax.text(122, 128, "IN-", fontsize=6, va="center", zorder=4)
ax.text(158, 150, "OUT+", fontsize=6, va="center", ha="right", zorder=4)
ax.text(158, 128, "OUT-", fontsize=6, va="center", ha="right", zorder=4)
wire([(120, 128), (115, 128), (115, 45)])
wire([(160, 128), (166, 128), (166, 45)])

# 5 V rail
wire([(160, 150), (185, 150)], RED)
dot(172, 150, RED)
wire([(172, 150), (172, 185), (248, 185)], RED)
ax.text(210, 187, "+5 V servo rail", fontsize=7.5, color=RED, ha="center")

# battery divider
resistor(100, 146, 112, "R1 = 30k\n(3 x 10k)")
wire([(100, 150), (100, 146)], RED)
dot(100, 105)
wire([(100, 112), (100, 105), (185, 105)], BLU)
resistor(100, 98, 64, "R2 = 10k")
wire([(100, 105), (100, 98)])
wire([(100, 64), (100, 45)])
ax.text(140, 107, "Vbat / 4  (8.4 V -> 2.1 V)", fontsize=6.5, color=BLU, ha="center")

# ESP32
box(185, 48, 45, 122, "ESP32 DevKit V1", "30-pin, 3.3 V logic", fc="#E2EFDA")
for y, name in ((150, "VIN"), (105, "GPIO34"), (70, "GND")):
    ax.text(187, y, name, fontsize=6.5, va="center", zorder=4)
wire([(185, 70), (178, 70), (178, 45)])

# servos
pins = [16, 17, 18, 19, 21, 22, 23, 25]
names = ["FL-A", "FL-B", "FR-A", "FR-B", "RL-A", "RL-B", "RR-A", "RR-B"]
ys = [150 - 13 * i for i in range(8)]
wire([(248, 185), (248, ys[-1] + 3)], RED)
wire([(242, ys[0] - 3), (242, 45)])
for i, (y, p, n) in enumerate(zip(ys, pins, names)):
    ax.text(228, y, f"GPIO{p}", fontsize=6.5, va="center", ha="right", zorder=4)
    wire([(230, y), (256, y)], ORG, 1.1)
    wire([(248, y + 3), (256, y + 3)], RED, 1.1); dot(248, y + 3, RED)
    wire([(242, y - 3), (256, y - 3)], BLK, 1.1); dot(242, y - 3)
    ax.add_patch(Rectangle((256, y - 5), 34, 10, fc="#FCE4D6", ec=BLK, lw=1.0, zorder=3))
    ax.text(273, y, f"S{i + 1}  {n}", fontsize=7, ha="center", va="center", weight="bold", zorder=4)
dot(248, 185, RED)

# GND rail
wire([(78, 45), (242, 45)])
for x in (100, 115, 166, 178):
    dot(x, 45)
ax.text(160, 40, "GND (common to everything)", fontsize=7.5, ha="center")

# legend + notes
lx, ly = 15, 100
for c, t in ((RED, "+ power"), (BLK, "GND"), (ORG, "servo signal"), (BLU, "battery sense")):
    wire([(lx, ly), (lx + 8, ly)], c, 2); ax.text(lx + 10, ly, t, fontsize=7, va="center"); ly -= 6
notes = [
    "Notes",
    "1. Servos + ESP32 powered only from the UBEC, never from ESP32 3V3 pin.",
    "2. All GNDs common. Power wires AWG16-20, signal AWG26.",
    "3. Divider after the switch: no drain when off. Firmware: Vbat = Vpin x 4.",
    "4. Do not use GPIO 0, 2, 5, 12, 15 (boot) or 1, 3, 14 (pulse at boot).",
    "5. Servo plug: brown = GND, red = +5 V, orange = signal.",
    "6. Check the DevKit has a diode between USB and VIN before USB + UBEC together.",
    "7. Leg A = upper crank servo, B = thigh servo. Test one servo first.",
]
ax.text(15, 34, notes[0], fontsize=8, weight="bold")
for i, t in enumerate(notes[1:]):
    ax.text(15 + 140 * (i // 4), 28 - 5 * (i % 4), t, fontsize=6.6)

OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT)
fig.savefig(OUT.parent / "images" / "RobotDog_Schematic.png", dpi=130)
print(OUT)
