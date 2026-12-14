"""Oplà 37 m² — technical plan (catalogue p.6, layout with 2 bedrooms, bathroom, kitchen-living),
drawn in catalogue coordinates (mm) and rotated 90° clockwise so that the entrance faces DOWN.
Dimension values are the catalogue's; drawing at indicative scale."""

BLUE = '#21428F'; GREEN = '#8CCB3A'; INK = '#2A2D31'; DIM = '#8A6B3F'
W0, H0 = 5900, 6420     # catalogue orientation: x across 5900, y down 6420; entrance on the right side

def T(x, y):            # rotate 90° clockwise: right side -> bottom
    return (H0 - y, x)

class SVG:
    def __init__(s): s.o = []
    def rect(s, x, y, w, h, **a):
        (x1, y1), (x2, y2) = T(x, y), T(x + w, y + h)
        X, Y = min(x1, x2), min(y1, y2)
        s.o.append(f'<rect x="{X:.0f}" y="{Y:.0f}" width="{abs(x2 - x1):.0f}" height="{abs(y2 - y1):.0f}" ' + s._a(a) + '/>')
    def line(s, x1, y1, x2, y2, **a):
        (X1, Y1), (X2, Y2) = T(x1, y1), T(x2, y2)
        s.o.append(f'<line x1="{X1:.0f}" y1="{Y1:.0f}" x2="{X2:.0f}" y2="{Y2:.0f}" ' + s._a(a) + '/>')
    def arc(s, x1, y1, r, x2, y2, sweep, **a):
        (X1, Y1), (X2, Y2) = T(x1, y1), T(x2, y2)
        s.o.append(f'<path d="M{X1:.0f} {Y1:.0f} A{r} {r} 0 0 {sweep} {X2:.0f} {Y2:.0f}" fill="none" ' + s._a(a) + '/>')
    def poly(s, pts, **a):
        P = ' '.join(f'{T(x, y)[0]:.0f},{T(x, y)[1]:.0f}' for x, y in pts)
        s.o.append(f'<polygon points="{P}" ' + s._a(a) + '/>')
    def circle(s, x, y, r, **a):
        X, Y = T(x, y); s.o.append(f'<circle cx="{X:.0f}" cy="{Y:.0f}" r="{r}" ' + s._a(a) + '/>')
    def ellipse(s, x, y, rx, ry, **a):
        X, Y = T(x, y); s.o.append(f'<ellipse cx="{X:.0f}" cy="{Y:.0f}" rx="{ry}" ry="{rx}" ' + s._a(a) + '/>')
    def text(s, x, y, t, size=200, weight=700, fill=BLUE, anchor='middle', raw=False):
        X, Y = (x, y) if raw else T(x, y)
        s.o.append(f'<text x="{X:.0f}" y="{Y:.0f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{t}</text>')
    def raw(s, t): s.o.append(t)
    @staticmethod
    def _a(a): return ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())

def plan_svg2(width_mm=110, furniture=True, ids=False):
    s = SVG()
    t, pt = 90, 70
    xb = 80 + 3150; yb = 2440; ybath1 = yb + pt + 1380; xbath = 80 + 2200; xshow = 80 + 800
    ykit = H0 - t - 1750; xkit = 80 + 2080
    zones = {'camera1': (t, t, xb - t, yb - t, '#F3EEE5'), 'camera2': (xb + pt, t, W0 - t - xb - pt, yb - t, '#F3EEE5'),
             'bagno': (t, yb + pt, xbath - t, ybath1 - yb - pt, '#E8EEF2'), 'giorno': (xbath + pt, yb + pt, W0 - t - xbath - pt, H0 - t - yb - pt, '#F6F1E8'),
             'cucina': (t, ybath1 + pt, xbath - t + pt, H0 - t - ybath1 - pt, '#F6F1E8')}
    for k, (x, y, w, h, c) in zones.items():
        s.rect(x, y, w, h, fill=c, **({'id': 'z-' + k, 'class': 'zone'} if ids else {}))
    # outer walls (4 rects)
    for (x, y, w, h) in [(0, 0, W0, t), (0, H0 - t, W0, t), (0, 0, t, H0), (W0 - t, 0, t, H0)]:
        s.rect(x, y, w, h, fill=INK)
    for y in (2085, 4335):
        s.line(0, y, W0, y, stroke=BLUE, stroke_width=14, stroke_dasharray='80 60', opacity='.5')
    def wall(x, y, w, h): s.rect(x, y, w, h, fill=INK)
    wall(xb, t, pt, yb - t); wall(t, yb, xb - 1000 - t, pt); wall(xb - 100, yb, 300 + pt, pt); wall(xb + 1100, yb, W0 - t - xb - 1100, pt)
    wall(xbath, yb + pt, pt, ybath1 - yb - pt - 850); wall(t, ybath1, xbath + pt - t, pt); wall(xshow, yb + pt, 40, ybath1 - yb - pt)
    def win_h(x, y, w=930):
        s.rect(x, y, w, t, fill='#fff'); s.line(x, y + t / 2, x + w, y + t / 2, stroke='#5BA8D6', stroke_width=22)
    def win_v(x, y, w=930):
        s.rect(x, y, t, w, fill='#fff'); s.line(x + t / 2, y, x + t / 2, y + w, stroke='#5BA8D6', stroke_width=22)
    win_h(1100, 0); win_v(W0 - t, 700); win_v(0, yb + 450, 500); win_v(0, ykit + 400); win_h(W0 - 1900, H0 - t); win_h(1000, H0 - t)
    # entrance (double door, right side in catalogue -> bottom after rotation)
    ey = 2085 + 400
    s.rect(W0 - t, ey, t, 1400, fill='#fff')
    for (yy, sg) in ((ey, 1), (ey + 1400, -1)):
        s.line(W0, yy, W0 + 650, yy, stroke=INK, stroke_width=16)
        s.arc(W0 + 650, yy, 650, W0, yy + 650 * sg, 1 if sg > 0 else 0, stroke=INK, stroke_width=8, stroke_dasharray='30 25')
    # interior doors
    s.arc(xb - 1000, yb + pt, 900, xb - 100, yb + pt + 900, 0, stroke=INK, stroke_width=8, stroke_dasharray='30 25'); s.line(xb - 100, yb + pt, xb - 100, yb + pt + 900, stroke=INK, stroke_width=16)
    s.arc(xb + 1100, yb + pt, 900, xb + 200, yb + pt + 900, 1, stroke=INK, stroke_width=8, stroke_dasharray='30 25'); s.line(xb + 200, yb + pt, xb + 200, yb + pt + 900, stroke=INK, stroke_width=16)
    by = ybath1 - 850
    s.arc(xbath + pt, by, 750, xbath + pt + 750, by + 750, 1, stroke=INK, stroke_width=8, stroke_dasharray='30 25'); s.line(xbath + pt, by + 750, xbath + pt + 750, by + 750, stroke=INK, stroke_width=16)
    if furniture:
        f = dict(fill='#fff', stroke='#8C8F94', stroke_width=12)
        s.rect(t + 80, t + 350, 2000, 1600, rx=40, **f); s.rect(t + 80, t + 400, 420, 680, rx=60, **f); s.rect(t + 80, t + 1200, 420, 680, rx=60, **f)
        s.rect(t + 20, t + 30, 420, 300, **f); s.rect(t + 20, t + 1980, 420, 300, **f)
        bx = W0 - t - 2000 - 60
        s.rect(bx, t + 150, 2000, 1400, rx=40, **f); s.rect(bx + 1520, t + 200, 420, 600, rx=60, **f); s.rect(bx + 1520, t + 880, 420, 600, rx=60, **f)
        s.rect(W0 - t - 440, t + 1620, 420, 300, **f)
        s.rect(t + 40, yb + pt + 60, xshow - t - 80, 1250, **f)
        s.rect(xshow + 250, yb + pt + 40, 420, 250, rx=40, **f); s.ellipse(xshow + 460, yb + pt + 520, 190, 260, **f)
        s.rect(xshow + 800, yb + pt + 40, 600, 460, rx=30, **f); s.ellipse(xshow + 1100, yb + pt + 260, 200, 140, **f)
        s.poly([(t, ykit), (xkit, ykit), (xkit, ykit + 600), (t + 600, ykit + 600), (t + 600, H0 - t), (t, H0 - t)], **f)
        s.rect(t + 80, ykit + 60, 480, 380, rx=30, **f); s.circle(t + 300, ykit + 1100, 90, **f); s.circle(t + 300, ykit + 1380, 90, **f)
        s.circle(W0 - 1500, 4335 + 500, 480, **f)
        s.rect(W0 - t - 2400, H0 - t - 900, 2300, 820, rx=60, **f); s.rect(W0 - t - 2400, H0 - t - 300, 2300, 220, **f)
    # room labels (upright text)
    def lab(x, y, txt, sub=None):
        s.text(*T(x, y), txt, size=200, raw=True)
        if sub: X, Y = T(x, y); s.text(X, Y + 220, sub, size=160, weight=500, fill='#5F646B', raw=True)
    lab(1500, 1300, 'Camera', 'matrimoniale'); lab(4500, 1300, 'Camera'); lab(1000, 3200, 'Bagno'); lab(4250, 3300, 'Ingresso')
    lab(1300, 5650, 'Cucina'); lab(3800, 5500, 'Soggiorno')
    # dimension helpers in rotated space (draw directly in output coordinates)
    RW, RH = H0, W0          # rotated drawing size: width 6420, height 5900
    def dimh(x1, x2, y, txt, fs=175):
        s.raw(f'<g stroke="{DIM}" stroke-width="12"><line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/><line x1="{x1}" y1="{y-90}" x2="{x1}" y2="{y+90}"/><line x1="{x2}" y1="{y-90}" x2="{x2}" y2="{y+90}"/>'
              f'<line x1="{x1-50}" y1="{y+50}" x2="{x1+50}" y2="{y-50}" stroke-width="22"/><line x1="{x2-50}" y1="{y+50}" x2="{x2+50}" y2="{y-50}" stroke-width="22"/></g>'
              f'<text x="{(x1+x2)/2}" y="{y-60}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{DIM}">{txt}</text>')
    def dimv(y1, y2, x, txt, fs=175):
        cx, cy = x - 60, (y1 + y2) / 2
        s.raw(f'<g stroke="{DIM}" stroke-width="12"><line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}"/><line x1="{x-90}" y1="{y1}" x2="{x+90}" y2="{y1}"/><line x1="{x-90}" y1="{y2}" x2="{x+90}" y2="{y2}"/>'
              f'<line x1="{x-50}" y1="{y1+50}" x2="{x+50}" y2="{y1-50}" stroke-width="22"/><line x1="{x-50}" y1="{y2+50}" x2="{x+50}" y2="{y2-50}" stroke-width="22"/></g>'
              f'<text x="{cx}" y="{cy}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{DIM}" transform="rotate(-90 {cx} {cy})">{txt}</text>')
    # after rotation: catalogue y (0..6420) runs along output x reversed; catalogue x (0..5900) along output y
    dimh(0, RW, -1050, '6420')
    dimh(H0 - 2085, H0, -500, '2085'); dimh(H0 - 4335, H0 - 2085, -500, '2250'); dimh(0, H0 - 4335, -500, '2085')
    dimv(0, RH, -1100, '5900')
    dimv(0, xb + pt / 2, -550, '3020'); dimv(xb + pt / 2, RH, -550, '2320')
    dimh(H0 - yb, H0 - t, RH + 420, '2440', 150)
    dimh(t, H0 - (ybath1 + pt), RH + 420, '2350', 150)
    X, Y = T(1240, 3200); s.text(X, Y + 260, '2200 × 1380', size=140, weight=600, fill=DIM, raw=True)
    X, Y = T(1300, ykit + 300); s.text(X, Y + 230, '2080 × 1750', size=140, weight=600, fill=DIM, raw=True)
    # ENTRANCE arrow (bottom)
    ex, eyy = T(W0, ey + 700)
    s.raw(f'<g><path d="M{ex} {eyy + 1180} V{eyy + 330}" stroke="{GREEN}" stroke-width="70" stroke-linecap="round"/>'
          f'<path d="M{ex - 230} {eyy + 560} L{ex} {eyy + 250} L{ex + 230} {eyy + 560}" fill="none" stroke="{GREEN}" stroke-width="70" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<text x="{ex}" y="{eyy + 1480}" text-anchor="middle" font-size="230" font-weight="800" fill="{GREEN}" letter-spacing="40">INGRESSO</text></g>')
    s.raw(f'<text x="{RW - 0}" y="{RH + 1000}" text-anchor="end" font-size="140" font-weight="600" fill="#5BA8D6">finestre 930 mm</text>')
    s.raw(f'<g transform="translate(0,{RH + 820})"><rect x="0" y="0" width="1000" height="40" fill="{INK}"/><rect x="1000" y="0" width="1000" height="40" fill="#fff" stroke="{INK}" stroke-width="10"/><text x="0" y="230" font-size="140" fill="#5F646B">0</text><text x="1000" y="230" font-size="140" fill="#5F646B" text-anchor="middle">1 m</text><text x="2000" y="230" font-size="140" fill="#5F646B" text-anchor="middle">2 m</text></g>')
    pad_l, pad_t, pad_r, pad_b = 1500, 1300, 250, 1700
    VW, VH = RW + pad_l + pad_r, RH + pad_t + pad_b
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad_l} {-pad_t} {VW} {VH}" width="{width_mm}mm" height="{width_mm*VH/VW:.2f}mm" font-family="Manrope, sans-serif">')
    return head + '\n'.join(s.o) + '</svg>'

if __name__ == '__main__':
    open('/tmp/plan2.svg', 'w').write(plan_svg2())
