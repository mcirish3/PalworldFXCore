"""Draw the mod page images for PalworldFXCore (1920x1080 gallery images and a 1300x372 header)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
F = "C:/Windows/Fonts/"


def font(bold, size):
    return ImageFont.truetype(F + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


BG, PANEL, LINE = (14, 24, 30), (24, 38, 46), (52, 72, 84)
TEXT, MUTED, ACCENT = (232, 238, 241), (150, 166, 176), (92, 196, 222)
TEAL, BLUE, GOLD = (84, 196, 150), (110, 150, 230), (231, 176, 74)


def centered(d, x0, w, y, s, f, fill):
    d.text((x0 + (w - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill)


def base(title, sub):
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1920, 8), fill=ACCENT)
    d.text((110, 60), title, font=font(True, 80), fill=TEXT)
    d.text((114, 170), sub, font=font(False, 32), fill=MUTED)
    return im, d


def main_image():
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1920, 8), fill=ACCENT)
    d.text((110, 60), "PalworldFXCore", font=font(True, 96), fill=TEXT)
    d.text((114, 190), "CPU scheduling mod for Palworld on older CPUs", font=font(False, 42), fill=ACCENT)
    d.text((114, 256), "No graphics settings changed  \u00b7  No game files touched  \u00b7  Works with UE4SS  \u00b7  Open source (MIT)",
           font=font(False, 28), fill=MUTED)
    stats = [("\u221255%", "stutters > 50 ms", TEAL), ("+9%", "1% low FPS", BLUE), ("= ", "average FPS (CPU-bound)", MUTED)]
    for i, (big, small, col) in enumerate(stats):
        x = 110 + i * 580
        d.rounded_rectangle((x, 350, x + 540, 610), 18, fill=PANEL, outline=col, width=4)
        centered(d, x, 540, 380, big.strip() or "=", font(True, 96), col)
        centered(d, x, 540, 520, small, font(False, 34), TEXT)
    d.text((110, 670), "Measured at a busy end-game base on an AMD FX-8350 + Radeon RX 6600, 1080p Epic (PresentMon)",
           font=font(False, 30), fill=MUTED)
    d.text((110, 760), "What it does", font=font(True, 36), fill=TEXT)
    items = ["Game, render and RHI threads each get their own CPU module or core",
             "Background workers stay free to use every core (they're busy at a big base)",
             "Above Normal priority floors for the frame threads",
             "0.5 ms timer  \u00b7  no Windows power throttling",
             "Loads as xinput1_3.dll: no clash with UE4SS (dwmapi.dll)"]
    for i, s in enumerate(items):
        d.text((130, 820 + i * 46), "\u2022  " + s, font=font(False, 30), fill=TEXT)
    im.save(OUT / "pal-1-main.png", optimize=True)


def results_image():
    im, d = base("Measured on the test PC",
                 "FX-8350  \u00b7  RX 6600  \u00b7  1080p Epic, TSR  \u00b7  busy base  \u00b7  stock and mod alternated in one session")
    rows = [("Stutters over 50 ms, per minute", 15.8, 7.2, 18, "{:.1f}"), ("1% low FPS", 15.8, 17.2, 20, "{:.1f}"),
            ("Average FPS", 28.9, 29.5, 32, "{:.1f}")]
    y = 250
    for name, a, b, scale, fmt in rows:
        d.text((110, y), name, font=font(True, 36), fill=TEXT)
        for j, (lab, v, col) in enumerate((("Stock", a, LINE), ("With the mod", b, TEAL))):
            yy = y + 56 + j * 62
            d.rounded_rectangle((110, yy, 110 + int(1300 * v / scale), yy + 52), 10, fill=col)
            d.text((130, yy + 6), f"{lab}: " + fmt.format(v), font=font(True, 30), fill=TEXT if col == LINE else BG)
        y += 215
    d.text((110, 910), "The game thread runs at 93\u201396% of one core in every mode, so the average can't rise.",
           font=font(False, 30), fill=MUTED)
    d.text((110, 960), "The mod keeps the rest of the game out of its way: fewer hitches.",
           font=font(False, 30), fill=MUTED)
    im.save(OUT / "pal-2-results.png", optimize=True)


def log_image():
    im, d = base("Check it's working", r"Pal\Binaries\Win64\PalworldFXCore.log, written at every launch")
    lines = [
        r"PalworldFXCore 1.0.0 loaded into ...\Palworld-Win64-Shipping.exe",
        "CPU: AMD FX(tm)-8350 Eight-Core Processor",
        "Topology: 8 logical processors, 4 execution groups, 1 L3 domain(s)",
        "Timer resolution: 0.500 ms",
        "Power throttling opt-out: ok (execution speed only)",
        "Process priority: raised",
        "Critical LPs: game 0, render 2, rhi 4, audio 6",
        "  GameThread       tid 40384  prio 1 (game's own: 0)",
        "  RHIThread        tid 38132  prio 1 (game's own: 0)",
        "  RenderThread     tid 38500  prio 1 (game's own: 0)",
    ]
    d.rounded_rectangle((110, 240, 1810, 880), 16, fill=PANEL, outline=LINE, width=3)
    mono = ImageFont.truetype(F + "consola.ttf", 34)
    for i, s in enumerate(lines):
        d.text((150, 275 + i * 58), s, font=mono, fill=ACCENT if "Thread" in s else TEXT)
    d.text((110, 940), "No log file means the DLL did not load.", font=font(False, 28), fill=MUTED)
    im.save(OUT / "pal-3-log.png", optimize=True)


def header():
    im = Image.new("RGB", (1300, 372), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1300, 6), fill=ACCENT)
    d.text((70, 70), "PalworldFXCore", font=font(True, 80), fill=TEXT)
    d.text((74, 186), "CPU scheduling mod for older CPUs", font=font(False, 38), fill=ACCENT)
    d.text((74, 254), "About half the stutters at a busy base  \u00b7  +9% 1% lows (FX-8350)", font=font(False, 26), fill=MUTED)
    im.save(OUT / "pal-header-1300x372.png", optimize=True)


main_image()
results_image()
log_image()
header()
print("ok")
