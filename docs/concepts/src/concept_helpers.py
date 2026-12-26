"""Draw simple side-view concept sketches for M-Bot body ideas (SVG -> PNG via Playwright)."""
import sys, os, asyncio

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

