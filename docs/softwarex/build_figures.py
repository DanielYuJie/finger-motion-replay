from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from xml.sax.saxutils import escape

BASE = Path(__file__).resolve().parent
DOCS = BASE.parent
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)
SNAP = BASE / "source-snapshot" / "finger-motion-replay-main"

FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
WHITE = "#FFFFFF"
TEXT = "#17242B"
MUTED = "#52636C"
BLUE = "#0072B2"
PALE = "#EAF4F8"
PALE2 = "#F4F7F8"
BORDER = "#7A9EAD"
ORANGE = "#B96B00"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def centered(draw, xy, text, size=38, fill=TEXT, bold=False):
    draw.text(xy, text, font=font(size, bold), fill=fill, anchor="mm")


def box(draw, rect, title, lines, fill=PALE2, title_fill=TEXT):
    x0, y0, x1, y1 = rect
    draw.rounded_rectangle(rect, radius=22, fill=fill, outline=BORDER, width=3)
    centered(draw, ((x0+x1)//2, y0+46), title, 42, title_fill, True)
    if lines:
        step = min(52, (y1-y0-100)//max(1, len(lines)))
        start = y0 + 100 + step//2
        for i, line in enumerate(lines):
            centered(draw, ((x0+x1)//2, start+i*step), line, 32, MUTED)


def arrow(draw, start, end, color=BLUE, width=5, dashed=False):
    x1, y1 = start
    x2, y2 = end
    if dashed:
        parts = 12
        for i in range(0, parts, 2):
            a = i/parts
            b = (i+1)/parts
            draw.line((x1+(x2-x1)*a, y1+(y2-y1)*a, x1+(x2-x1)*b, y1+(y2-y1)*b), fill=color, width=width)
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)
    import math
    angle = math.atan2(y2-y1, x2-x1)
    size = 20
    pts = [
        (x2, y2),
        (x2-size*math.cos(angle-0.55), y2-size*math.sin(angle-0.55)),
        (x2-size*math.cos(angle+0.55), y2-size*math.sin(angle+0.55)),
    ]
    draw.polygon(pts, fill=color)


def architecture():
    W, H = 2400, 1250
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    centered(d, (390, 75), "LOCAL ACQUISITION", 40, BLUE, True)
    centered(d, (1175, 75), "SHARED PROCESSING", 40, BLUE, True)
    centered(d, (2005, 75), "TARGET ADAPTERS", 40, BLUE, True)

    boxes = [
        ((80, 150, 700, 365), "Browser", ["MediaPipe Hand Landmarker", "21 landmarks • bundled local model"], PALE),
        ((80, 455, 700, 670), "Mobile mini-program", ["VisionKit hand detector", "21 landmarks • on-device inference"], PALE),
        ((850, 150, 1500, 430), "Geometry and stabilization", ["Flexion = 180° − interior angle", "One Euro filtering", "Mobile: angle + path-curl fusion"], PALE2),
        ((850, 520, 1500, 820), "Hand-frame contract", ["hand • source • fingers", "flex: 0–100", "mcp / pip / dip: degrees", "optional world_landmarks"], PALE),
        ((850, 920, 1500, 1100), "Three.js replay", ["Landmark skeleton + parameterized fingers"], PALE2),
        ((1690, 130, 2320, 330), "BLE adapter", ["Calibrated servo angles", "Five-servo underactuated hand"], PALE2),
        ((1690, 390, 2320, 590), "HTTP relay :8765", ["Latest frame + stale timeout", "Minecraft / Create mechanism"], PALE2),
        ((1690, 650, 2320, 850), "ORCA adapter :8766", ["Direct mapping or optional gRPC", "Mock • MuJoCo • real hand"], PALE2),
        ((1690, 930, 2320, 1130), "Adapter-specific safeguards", ["ROM clipping • rate limiting", "Tracking-loss fallback"], "#FFF7E9"),
    ]
    for rect, title, lines, fill in boxes:
        box(d, rect, title, lines, fill)

    arrow(d, (700, 255), (850, 255))
    arrow(d, (700, 560), (815, 560))
    arrow(d, (815, 560), (815, 330))
    arrow(d, (815, 330), (850, 330))
    arrow(d, (1175, 430), (1175, 520))
    arrow(d, (1175, 820), (1175, 920))
    arrow(d, (1500, 620), (1595, 620))
    arrow(d, (1595, 620), (1595, 230))
    arrow(d, (1595, 230), (1690, 230))
    arrow(d, (1500, 670), (1690, 490))
    arrow(d, (1500, 720), (1690, 750))
    centered(d, (1200, 1200), "Solid arrows: per-frame hand data. Optional gRPC retargeting also consumes world_landmarks.", 31, MUTED)
    im.save(FIG / "figure1-architecture.png", dpi=(300, 300))

    def svg_box(rect, title, lines, fill):
        x0, y0, x1, y1 = rect
        out = [f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="22" fill="{fill}" stroke="{BORDER}" stroke-width="3"/>',
               f'<text x="{(x0+x1)/2}" y="{y0+58}" text-anchor="middle" font-size="42" font-weight="700" fill="{TEXT}">{escape(title)}</text>']
        if lines:
            step = min(52, (y1-y0-100)//max(1, len(lines)))
            start = y0+100+step//2+12
            for i, line in enumerate(lines):
                out.append(f'<text x="{(x0+x1)/2}" y="{start+i*step}" text-anchor="middle" font-size="32" fill="{MUTED}">{escape(line)}</text>')
        return out

    def svg_arrow(start, end, dashed=False):
        x1, y1 = start; x2, y2 = end
        dash = ' stroke-dasharray="18 12"' if dashed else ''
        return [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="5"{dash}/>',
                f'<polygon points="{x2},{y2} {x2-20},{y2-11} {x2-20},{y2+11}" fill="{BLUE}" transform="rotate(0 {x2} {y2})"/>']

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           '<g font-family="Arial, sans-serif">',
           f'<text x="390" y="85" text-anchor="middle" font-size="40" font-weight="700" fill="{BLUE}">LOCAL ACQUISITION</text>',
           f'<text x="1175" y="85" text-anchor="middle" font-size="40" font-weight="700" fill="{BLUE}">SHARED PROCESSING</text>',
           f'<text x="2005" y="85" text-anchor="middle" font-size="40" font-weight="700" fill="{BLUE}">TARGET ADAPTERS</text>']
    for rect, title, lines, fill in boxes:
        svg.extend(svg_box(rect, title, lines, fill))
    # SVG lines use explicit end markers for consistent direction.
    svg.append('<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#0072B2"/></marker></defs>')
    for (x1,y1,x2,y2) in [(700,255,850,255),(700,560,815,560),(815,560,815,330),(815,330,850,330),(1175,430,1175,520),(1175,820,1175,920),(1500,620,1595,620),(1595,620,1595,230),(1595,230,1690,230),(1500,670,1690,490),(1500,720,1690,750)]:
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="5" marker-end="url(#arrow)"/>')
    svg.append(f'<text x="1200" y="1210" text-anchor="middle" font-size="31" fill="{MUTED}">Solid arrows: per-frame hand data. Optional gRPC retargeting also consumes world_landmarks.</text>')
    svg.extend(['</g>', '</svg>'])
    (FIG / "figure1-architecture.svg").write_text("\n".join(svg), encoding="utf-8")


def panel_label(draw, x, y, width, label):
    centered(draw, (x+width//2, y), label, 40, TEXT, True)


def mobile_panels():
    W, H = 2400, 1510
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    items = [
        (DOCS / "evidence-app-open.jpg", "(a) Open hand"),
        (DOCS / "evidence-app-fist.jpg", "(b) Fist"),
        (DOCS / "evidence-app-gesture-a.jpg", "(c) Index/middle extension"),
    ]
    x_positions = [65, 855, 1645]
    pw, ph = 690, 1330
    for (path, label), x in zip(items, x_positions):
        panel_label(d, x, 55, pw, label)
        src = Image.open(path).convert("RGB")
        fitted = ImageOps.contain(src, (pw, ph), Image.Resampling.LANCZOS)
        px = x + (pw-fitted.width)//2
        py = 125 + (ph-fitted.height)//2
        im.paste(fitted, (px, py))
        d.rectangle((x, 120, x+pw, 120+ph), outline="#D4DDE1", width=2)
    im.save(FIG / "figure2-mobile-acquisition.png", dpi=(300, 300))


def hardware_panels():
    W, H = 2400, 1510
    im = Image.new("RGBA", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    panel_label(d, 70, 60, 900, "(a) Articulated five-finger prototype")
    panel_label(d, 1090, 60, 1240, "(b) Servo and controller assembly")
    left = Image.open(FIG / "hand-cutout.png").convert("RGBA")
    right = Image.open(FIG / "electronics-cutout.png").convert("RGBA")
    left = ImageOps.contain(left, (850, 1290), Image.Resampling.LANCZOS)
    right = ImageOps.contain(right, (1210, 1290), Image.Resampling.LANCZOS)
    im.alpha_composite(left, (70+(850-left.width)//2, 150+(1290-left.height)//2))
    im.alpha_composite(right, (1090+(1210-right.width)//2, 150+(1290-right.height)//2))
    d.line((1025, 170, 1025, 1430), fill="#D4DDE1", width=2)
    im.convert("RGB").save(FIG / "figure3-hardware-white.png", dpi=(300, 300))


def orca_panel():
    src_path = SNAP / "orca-link" / "docs" / "sim-from-webcam-v-sign.png"
    src = Image.open(src_path).convert("RGB")
    # Remove only the repository figure's Chinese title strip; camera and simulation pixels are retained.
    content = src.crop((0, 38, src.width, src.height))
    W, H = 2400, 980
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    panel_label(d, 40, 65, 1370, "(a) Webcam input and extracted finger values")
    panel_label(d, 1430, 65, 930, "(b) ORCA MuJoCo pose")
    fitted = ImageOps.contain(content, (2320, 760), Image.Resampling.LANCZOS)
    im.paste(fitted, ((W-fitted.width)//2, 160))
    d.line((1415, 150, 1415, 920), fill="#D4DDE1", width=2)
    im.save(FIG / "figure4-orca-webcam-mujoco.png", dpi=(300, 300))


if __name__ == "__main__":
    architecture()
    mobile_panels()
    hardware_panels()
    orca_panel()
    for p in sorted(FIG.glob("figure*.png")):
        with Image.open(p) as im:
            print(f"{p.name}: {im.width}x{im.height}, {p.stat().st_size} bytes")
