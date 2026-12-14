"""Builds OPLA brochure (12 pages, A4) as HTML and exports print / digital PDFs with Chromium."""
import os, sys, json, asyncio, base64, io
from PIL import Image, ImageOps, ImageFilter
sys.path.insert(0, '/home/claude/work')
from plan_svg2 import plan_svg2

MODE = sys.argv[1] if len(sys.argv) > 1 else 'digital'      # print | digital
VIDEO_URL = sys.argv[2] if len(sys.argv) > 2 else ''
W = '/home/claude/work'
OUT = f'{W}/brochure2_{MODE}'
os.makedirs(f'{OUT}/img', exist_ok=True)
DPI = 300 if MODE == 'print' else 150
Q = 90 if MODE == 'print' else 74
BLEED = 3 if MODE == 'print' else 0
R = f'{W}/renders/'
C = f'{W}/crops/'
T = f'{W}/tex/'

def img(name, src, w_mm, h_mm=None, crop=None, rot=0, fit=True, bg=(247, 244, 238), sharpen=False, upscale=True):
    """Prepare image: optional crop box (fractions l,t,r,b), resized to cover w_mm x h_mm at DPI."""
    if not os.path.exists(src):
        im = Image.new('RGB', (1200, 800), (200, 196, 188))
    else:
        im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        import numpy as _np
        arr = _np.asarray(im).copy(); al = arr[..., 3].astype(_np.float32)
        al = _np.clip((al - 26) * 255 / (255 - 26), 0, 255); arr[..., 3] = al.astype(_np.uint8)
        im = Image.fromarray(arr, 'RGBA'); b = Image.new('RGBA', im.size, (*bg, 255)); b.alpha_composite(im); im = b
    im = im.convert('RGB')
    if rot: im = im.rotate(rot, expand=True)
    if crop:
        l, t, r, bb = crop; Wp, Hp = im.size
        im = im.crop((int(l * Wp), int(t * Hp), int(r * Wp), int(bb * Hp)))
    tw = int(w_mm / 25.4 * DPI)
    if h_mm:
        th = int(h_mm / 25.4 * DPI)
        im = ImageOps.fit(im, (tw, th), Image.LANCZOS, centering=(0.5, 0.5)) if (upscale or im.width >= tw) else ImageOps.fit(im, (min(tw, im.width), int(min(tw, im.width) * th / tw)), Image.LANCZOS)
    else:
        if im.width > tw or upscale:
            im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    if sharpen: im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    p = f'img/{name}.jpg'
    im.save(f'{OUT}/{p}', quality=Q, optimize=True, progressive=True, subsampling=0 if MODE == 'print' else 2)
    return p

def png(name, src, w_mm):
    im = Image.open(src).convert('RGBA') if os.path.exists(src) else Image.new('RGBA', (1600, 800), (200, 196, 188, 255))
    tw = int(w_mm / 25.4 * DPI)
    if im.width > tw: im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    p = f'img/{name}.png'; im.save(f'{OUT}/{p}', optimize=True); return p

def qr_svg(data, dark='#1E2F5C'):
    import segno
    q = segno.make(data, error='h' if len(data) < 60 else 'q', micro=False)
    buf = io.BytesIO(); q.save(buf, kind='svg', scale=10, border=0, dark=dark, light=None, xmldecl=False, svgns=True, nl=False)
    svg = buf.getvalue().decode()
    import re as _re
    m = _re.search(r'width="([\d.]+)" height="([\d.]+)"', svg)
    w_, h_ = m.group(1), m.group(2)
    svg = svg.replace(m.group(0), f'viewBox="0 0 {w_} {h_}" preserveAspectRatio="xMidYMid meet" shape-rendering="crispEdges"', 1)
    return svg

