"""Second concept sheet: six more M-Bot body ideas (side views). Usage: python3 concepts2.py <out-dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concept_helpers import INK, wheel, eyes, label, callout, ground
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
R = 'rx="14"'
C = []

# 7 Mars rover
s = ground()
s += f'<rect x="130" y="175" width="270" height="70" {R} fill="#f1f3f5" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="150" y="160" width="230" height="18" rx="4" fill="#364fc7" stroke="{INK}" stroke-width="2.5"/>'  # solar panel
for x in range(158, 372, 26): s += f'<line x1="{x}" y1="161" x2="{x}" y2="177" stroke="#91a7ff" stroke-width="2"/>'
s += f'<rect x="355" y="95" width="8" height="65" fill="#adb5bd" stroke="{INK}" stroke-width="2"/>'  # mast
s += f'<rect x="335" y="78" width="50" height="26" rx="8" fill="#f1f3f5" stroke="{INK}" stroke-width="3"/>'
s += f'<circle cx="352" cy="91" r="6" fill="{INK}"/><circle cx="370" cy="91" r="6" fill="{INK}"/>'  # camera eyes
s += f'<path d="M190,158 Q205,120 240,128" fill="none" stroke="{INK}" stroke-width="3"/><circle cx="242" cy="128" r="6" fill="#fa5252" stroke="{INK}" stroke-width="2"/>'  # antenna = LED
s += eyes(402, 212, 10)
s += f'<path d="M160,245 L200,265 L250,245" fill="none" stroke="#868e96" stroke-width="6"/>'  # rocker look
s += wheel(150, 270, 30, hub="#adb5bd") + wheel(390, 270, 30, hub="#adb5bd")
s += callout(240, 128, 120, 95, "LED light pipe = antenna beacon")
s += callout(300, 168, 300, 320 - 2, "printed solar-panel lid = battery door")
C.append(("07-mars-rover", "7. Mars rover", s,
    ["'Cool' theme for 11–14-year-olds", "Fits space missions in the lessons", "Mast 'camera' is decorative; real eyes in front"]))

# 8 Snail
s = ground()
s += f'<path d="M110,262 L420,262 Q470,262 470,225 L450,200 L420,250 L120,250 Z" fill="#69db7c" stroke="{INK}" stroke-width="3"/>'  # body/foot
s += f'<circle cx="250" cy="175" r="85" fill="#f59f00" stroke="{INK}" stroke-width="3"/>'  # shell
s += f'<path d="M250,175 m-60,0 a60,60 0 1,1 120,0 a45,45 0 1,1 -90,0 a30,30 0 1,1 60,0 a15,15 0 1,1 -30,0" fill="none" stroke="{INK}" stroke-width="3"/>'
s += f'<line x1="440" y1="205" x2="452" y2="150" stroke="{INK}" stroke-width="3"/><circle cx="452" cy="146" r="7" fill="#fa5252" stroke="{INK}" stroke-width="2"/>'
s += eyes(425, 232, 9)
s += wheel(300, 272, 28, hub="#ffd43b")
s += callout(300, 140, 360, 85, "spiral shell lifts off: AA box inside")
s += callout(452, 146, 470, 105, "LED on a stalk")
C.append(("08-snail", "8. Snail", s,
    ["Instantly lovable; slow and steady theme", "Big round shell hides the battery", "Spiral relief prints well without supports"]))

# 9 Fire truck
s = ground()
s += f'<rect x="90" y="170" width="230" height="95" {R} fill="#e03131" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="310" y="150" width="120" height="115" {R} fill="#c92a2a" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="330" y="166" width="80" height="44" rx="8" fill="#bfe6f5" stroke="{INK}" stroke-width="2.5"/>'
s += f'<rect x="350" y="128" width="40" height="22" rx="8" fill="#4dabf7" stroke="{INK}" stroke-width="3"/>'  # beacon
s += f'<path d="M100,160 L300,128" stroke="#dee2e6" stroke-width="12"/><path d="M100,160 L300,128" stroke="{INK}" stroke-width="2" stroke-dasharray="2 12"/>'  # ladder
s += f'<rect x="110" y="195" width="60" height="40" rx="6" fill="#ffd43b" stroke="{INK}" stroke-width="2"/>'
s += eyes(372, 238, 9)
s += wheel(150, 270, 30) + wheel(380, 270, 30)
s += callout(370, 128, 430, 95, "light pipe = blue/red siren")
s += callout(200, 144, 150, 95, "ladder = handle + cargo rack")
s += callout(140, 215, 60, 320 - 2, "hose-reel side door")
C.append(("09-fire-truck", "9. Fire truck", s,
    ["Siren with the LED + piezo is a great first program", "'Rescue' challenges: push a toy out of the way", "Ladder doubles as a carry handle"]))

# 10 Robo-pup
s = ground()
s += f'<rect x="120" y="170" width="250" height="95" rx="40" fill="#ffd8a8" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="330" y="125" width="120" height="115" rx="40" fill="#ffd8a8" stroke="{INK}" stroke-width="3"/>'  # head
s += f'<path d="M345,140 Q315,150 322,210 Q340,200 355,160 Z" fill="#a0522d" stroke="{INK}" stroke-width="3"/>'  # ear
s += f'<circle cx="452" cy="200" r="9" fill="#fa5252" stroke="{INK}" stroke-width="2"/>'  # LED nose
s += eyes(378, 170, 10)
s += f'<path d="M122,190 Q80,160 95,130" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'  # tail
s += f'<rect x="190" y="150" width="70" height="22" rx="8" fill="#4dabf7" stroke="{INK}" stroke-width="2"/>'
s += label(225, 166, "name", 12, "700", INK, "middle")
s += wheel(200, 270, 30, hub="#a0522d") + wheel(320, 270, 30, hub="#a0522d")
s += callout(322, 190, 290, 110, "flexible TPU ears")
s += callout(458, 205, 470, 265, "LED nose")
s += callout(225, 150, 170, 115, "name-tag collar slot")
C.append(("10-robo-pup", "10. Robo-pup", s,
    ["Kids 'teach' it tricks: follow, sit (stop), fetch", "Name tag gives every robot an owner", "Ears and tail are cheap to swap or reprint"]))

# 11 Drawing turtle
s = ground()
s += f'<path d="M120,255 Q120,140 265,135 Q410,140 410,255 Z" fill="#40c057" stroke="{INK}" stroke-width="3"/>'
for (x, y) in [(200, 190), (265, 175), (330, 190), (232, 225), (298, 225)]:
    s += f'<polygon points="{x-20},{y} {x-10},{y-17} {x+10},{y-17} {x+20},{y} {x+10},{y+17} {x-10},{y+17}" fill="#69db7c" stroke="{INK}" stroke-width="2"/>'
s += f'<ellipse cx="440" cy="225" rx="38" ry="30" fill="#69db7c" stroke="{INK}" stroke-width="3"/>'
s += eyes(426, 218, 8)
s += f'<rect x="258" y="105" width="14" height="190" rx="4" fill="#fab005" stroke="{INK}" stroke-width="2.5"/>'  # pen
s += f'<polygon points="258,295 272,295 265,302" fill="{INK}"/>'
s += f'<path d="M150,300 Q230,290 265,300" fill="none" stroke="#7048e8" stroke-width="3"/>'  # drawn line
s += wheel(265, 270, 26, hub="#ffd43b")
s += callout(265, 110, 330, 80, "felt pen through the shell, at the wheel axis")
s += callout(170, 298, 80, 320, "draws shapes: geometry lessons")
C.append(("11-drawing-turtle", "11. Drawing turtle", s,
    ["Pen at the turning centre draws clean squares and stars", "Blockly 'draw a square' = maths + coding", "Shell lifts off for the batteries"]))

# 12 Brick-top builder
s = ground()
s += f'<rect x="120" y="180" width="300" height="85" {R} fill="#fcc419" stroke="{INK}" stroke-width="3"/>'
s += f'<rect x="120" y="165" width="300" height="20" rx="4" fill="#fab005" stroke="{INK}" stroke-width="3"/>'
for x in range(132, 412, 24): s += f'<rect x="{x}" y="155" width="14" height="10" rx="2" fill="#fab005" stroke="{INK}" stroke-width="2"/>'
s += f'<rect x="170" y="105" width="50" height="50" rx="4" fill="#4dabf7" stroke="{INK}" stroke-width="2.5"/>'
s += f'<rect x="230" y="125" width="70" height="30" rx="4" fill="#ff6b6b" stroke="{INK}" stroke-width="2.5"/>'
s += f'<rect x="310" y="115" width="35" height="40" rx="4" fill="#69db7c" stroke="{INK}" stroke-width="2.5"/>'
s += eyes(400, 220, 10)
s += wheel(170, 270, 30) + wheel(370, 270, 30)
s += callout(330, 160, 430, 95, "stud plate fits common building bricks")
s += callout(195, 110, 90, 85, "kids build their own cab")
C.append(("12-brick-top", "12. Brick-top builder", s,
    ["Endless customising with toys kids already own", "Brick-built attachments for challenges", "Studs print flat; check the fit tolerance"]))

defs = f'<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>'
for slug, title, body, bullets in C:
    b = "".join(label(30, 352 + i * 22, "• " + t, 15, "400", "#374151") for i, t in enumerate(bullets))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="520" height="430" viewBox="0 0 520 430">{defs}'
           f'<rect width="520" height="430" rx="18" fill="#fffdf5" stroke="#e5e7eb" stroke-width="2"/>'
           + label(30, 42, title, 22, "800") + body + b + '</svg>')
    open(f"{OUT}/{slug}.svg", "w").write(svg)
print("ok", len(C))
