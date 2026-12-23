"""Draw simple side-view concept sketches for M-Bot body ideas (SVG -> PNG via Playwright)."""
import sys, os, asyncio
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

INK = "#1f2a37"; GROUND = "#c9ccd1"
def wheel(cx, cy, r, tyre="#2b2f36", hub="#f26b1d"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tyre}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.62}" fill="{hub}" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.15}" fill="{INK}"/>')
def eyes(x, y, r=11):
    return "".join(f'<circle cx="{x+dx}" cy="{y}" r="{r}" fill="#e9eef3" stroke="{INK}" stroke-width="2.5"/>'
                   f'<circle cx="{x+dx+3}" cy="{y}" r="{r*0.45}" fill="{INK}"/>' for dx in (0, 26))
def label(x, y, t, size=15, w="600", fill=INK, anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{t}</text>'
def callout(x1, y1, x2, y2, t):
    w = len(t) * 6.9                      # approx text width at 13 px
    if x2 >= x1: tx, anc = x2 + 4, "start"
    else: tx, anc = x2 - 4, "end"
    if anc == "start" and tx + w > 505: tx, anc = 505, "end"
    if anc == "end" and tx - w < 15: tx, anc = 15, "start"
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#6b7280" stroke-width="1.5" stroke-dasharray="4 3"/>'
            f'<circle cx="{x1}" cy="{y1}" r="3" fill="#6b7280"/>' + label(tx, y2 + 5 if anc != "start" or x2 >= x1 else y2 + 5, t, 13, "500", "#374151", anc))
def ground():
    return f'<line x1="20" y1="300" x2="500" y2="300" stroke="{GROUND}" stroke-width="3"/>'

R = 'rx="14"'
concepts = []

# 1 Hood-door tractor
s = ground()
s += f'<rect x="150" y="120" width="150" height="150" {R} fill="#34b54a" stroke="{INK}" stroke-width="3"/>'  # cab
s += f'<rect x="170" y="138" width="110" height="60" rx="8" fill="#bfe6f5" stroke="{INK}" stroke-width="2.5"/>'  # window
s += f'<rect x="290" y="185" width="140" height="85" rx="12" fill="#2f9e44" stroke="{INK}" stroke-width="3"/>'  # hood
s += f'<rect x="300" y="178" width="120" height="14" rx="5" fill="#ffd43b" stroke="{INK}" stroke-width="2"/>'  # hood lid
s += f'<rect x="395" y="135" width="10" height="45" fill="#868e96" stroke="{INK}" stroke-width="2"/>'  # exhaust
s += eyes(420, 228, 10)
s += wheel(205, 245, 58) + wheel(395, 272, 28)
s += callout(360, 182, 330, 100, "hood = AA battery door (1 screw)")
s += callout(230, 165, 150, 75, "cab over PCB, light pipe on roof")
concepts.append(("1-hood-door-tractor", "1. Hood-door tractor", s,
    ["Closest to current design; rev B direction", "Battery under a screwed 'engine hood'", "Classic tractor look, big rear wheels"]))

# 2 Dump truck
s = ground()
s += f'<rect x="300" y="150" width="120" height="120" {R} fill="#f59f00" stroke="{INK}" stroke-width="3"/>'  # cab front
s += f'<rect x="318" y="166" width="84" height="48" rx="8" fill="#bfe6f5" stroke="{INK}" stroke-width="2.5"/>'
s += f'<polygon points="80,140 290,140 290,250 110,250" fill="#ffd43b" stroke="{INK}" stroke-width="3"/>'  # bed
s += f'<rect x="90" y="250" width="215" height="22" rx="6" fill="#495057" stroke="{INK}" stroke-width="2.5"/>'  # frame
s += f'<rect x="120" y="205" width="110" height="34" rx="6" fill="#adb5bd" stroke="{INK}" stroke-width="2"/>'  # battery box in bed
s += label(175, 228, "4×AA", 13, "700", INK, "middle")
s += eyes(372, 240, 10)
s += wheel(150, 272, 30) + wheel(370, 272, 30)
s += callout(95, 145, 60, 75, "tipping bed on a printed hinge")
s += callout(175, 205, 210, 105, "battery box visible under the bed")
concepts.append(("2-dump-truck", "2. Dump truck", s,
    ["Bed tips up = battery access + cargo play", "Kids can haul blocks in obstacle challenges", "Bed prints flat, no supports"]))

# 3 Ladybug / beetle
s = ground()
s += f'<path d="M110,262 Q110,120 270,115 Q430,120 430,262 Z" fill="#e03131" stroke="{INK}" stroke-width="3"/>'
s += f'<line x1="270" y1="118" x2="270" y2="262" stroke="{INK}" stroke-width="3"/>'
for (cx, cy, r) in [(190, 175, 16), (215, 230, 12), (330, 170, 15), (360, 225, 13), (245, 150, 9)]:
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>'
s += f'<path d="M420,262 Q470,262 470,215 Q470,180 430,180" fill="{INK}" stroke="{INK}" stroke-width="3"/>'  # head
s += eyes(430, 222, 10)
s += wheel(270, 270, 32, hub="#ffd43b")
s += callout(150, 200, 60, 85, "one-piece dome shell (fast print)")
s += callout(285, 262, 330, 318, "wheels hidden under the shell")
concepts.append(("3-ladybug", "3. Ladybug / beetle", s,
    ["Friendly for younger kids, very recognisable", "Shell = 1 part; wheels tucked inside (no pinch)", "Spots can be multi-colour filament or stickers"]))

# 4 Crawler / tank
s = ground()
s += f'<rect x="90" y="210" width="340" height="80" rx="40" fill="#495057" stroke="{INK}" stroke-width="3"/>'  # track skin
for x in range(110, 420, 26):
    s += f'<rect x="{x}" y="206" width="12" height="8" fill="#343a40"/>'
s += wheel(140, 250, 32, hub="#ffd43b") + wheel(380, 250, 32, hub="#ffd43b")
s += f'<rect x="150" y="130" width="220" height="80" {R} fill="#94d82d" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="215" y="98" width="90" height="40" rx="10" fill="#74b816" stroke="{INK}" stroke-width="3"/>'  # turret
s += eyes(320, 170, 10)
s += f'<path d="M440,200 L470,190 L478,292 L445,292 Z" fill="#ffd43b" stroke="{INK}" stroke-width="3"/>'  # blade
s += callout(250, 215, 200, 318, "decorative track skirt over real wheels")
s += callout(460, 200, 440, 85, "bulldozer blade")
concepts.append(("4-crawler", "4. Crawler / bulldozer", s,
    ["Track look without real tracks (cheap, reliable)", "Skirt also guards fingers from the wheels", "Top 'turret' hides the AA box"]))

# 5 Skateboard + snap-on skins
s = ground()
s += f'<rect x="110" y="230" width="300" height="28" rx="10" fill="#adb5bd" stroke="{INK}" stroke-width="3"/>'  # flat chassis
s += wheel(170, 262, 34) + wheel(350, 262, 34)
s += f'<rect x="205" y="200" width="110" height="30" rx="6" fill="#ced4da" stroke="{INK}" stroke-width="2"/>'
s += label(260, 221, "PCB + AA", 12, "700", INK, "middle")
skins = [("#4dabf7", "car"), ("#34b54a", "tractor"), ("#f783ac", "pig")]
for i, (c, n) in enumerate(skins):
    x = 70 + i * 135
    s += f'<rect x="{x}" y="62" width="110" height="70" rx="22" fill="{c}" stroke="{INK}" stroke-width="3" opacity="0.95"/>'
    s += label(x + 55, 104, n, 15, "700", INK, "middle")
s += f'<path d="M260,140 L260,190" stroke="{INK}" stroke-width="3" marker-end="url(#arr)"/>'
s += callout(410, 244, 430, 175, "4 snap clips")
concepts.append(("5-skins", "5. One chassis, swappable skins", s,
    ["Cheapest: base ~3–4 h print; skins optional", "Kids design their own skin (CAD lesson!)", "One robot, many characters for a classroom"]))

# 6 Open frame
s = ground()
s += f'<rect x="120" y="190" width="290" height="18" rx="6" fill="#f8f9fa" stroke="{INK}" stroke-width="3"/>'  # lower deck
s += f'<rect x="140" y="120" width="250" height="14" rx="6" fill="#f8f9fa" stroke="{INK}" stroke-width="3"/>'  # top deck
for x in (150, 380):
    s += f'<rect x="{x-5}" y="134" width="10" height="56" fill="#f8f9fa" stroke="{INK}" stroke-width="2.5"/>'
s += f'<rect x="175" y="96" width="170" height="24" rx="3" fill="#2f9e44" stroke="{INK}" stroke-width="2.5"/>'  # PCB
for x in range(190, 335, 22):
    s += f'<rect x="{x}" y="101" width="12" height="9" fill="#ffd43b"/>'
s += f'<rect x="200" y="150" width="120" height="34" rx="6" fill="#adb5bd" stroke="{INK}" stroke-width="2"/>'
s += label(260, 172, "4×AA", 13, "700", INK, "middle")
s += eyes(398, 168, 10)
s += wheel(180, 262, 36, hub="#22b8cf") + wheel(360, 262, 36, hub="#22b8cf")
s += callout(260, 100, 200, 75, "labelled PCB on top: every part visible")
s += callout(140, 196, 60, 150, "flat decks + posts")
concepts.append(("6-open-frame", "6. Open-frame 'see-inside' bot", s,
    ["Least filament: flat parts only (~2–3 h)", "Electronics visible = teaches what each part does", "Needs a clear/printed cover over the PCB for safety"]))

defs = f'<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>'
def card(title, body, bullets):
    b = "".join(label(30, 352 + i * 22, "• " + t, 15, "400", "#374151") for i, t in enumerate(bullets))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="520" height="430" viewBox="0 0 520 430">{defs}'
            f'<rect width="520" height="430" rx="18" fill="#fffdf5" stroke="#e5e7eb" stroke-width="2"/>'
            + label(30, 42, title, 22, "800") + body + b + '</svg>')

svgs = []
for slug, title, body, bullets in concepts:
    svg = card(title, body, bullets)
    open(f"{OUT}/{slug}.svg", "w").write(svg); svgs.append((slug, svg))

async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(device_scale_factor=2)
        for slug, svg in svgs:
            await pg.set_viewport_size({"width": 520, "height": 430})
            await pg.set_content(f'<html><body style="margin:0">{svg}</body></html>')
            await pg.screenshot(path=f"{OUT}/{slug}.png")
        grid = "".join(f'<div style="display:inline-block;margin:8px">{svg}</div>' for _, svg in svgs)
        await pg.set_viewport_size({"width": 1640, "height": 920})
        await pg.set_content(f'<html><body style="margin:0;padding:8px;background:#f1f3f5;width:1620px">{grid}</body></html>')
        await pg.screenshot(path=f"{OUT}/all-concepts.png", full_page=True)
        await b.close()
asyncio.run(render())
print("ok")
