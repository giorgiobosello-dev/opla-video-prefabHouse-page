"""Cinematic trailer from the real Oplà footage only (no stock, no music).
Each shot: graded, 1280x720, dip fades; vertical clips sit on a blurred fill.
Title cards are rendered with Manrope and overlaid."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont
V = '/home/claude/opl--video-prefabhouse-page/video/'
OUT = '/home/claude/work/trailer/'
F8 = ImageFont.truetype(OUT + 'manrope800.ttf', 64)
F8b = ImageFont.truetype(OUT + 'manrope800.ttf', 120)
F5 = ImageFont.truetype(OUT + 'manrope500.ttf', 30)
F5s = ImageFont.truetype(OUT + 'manrope500.ttf', 24)

# (file, start, dur, title, subtitle)
SHOTS = [
    ('opla_389', 1.5, 4.0, None, None),
    ('opla_389', 33.0, 3.5, 'La casa che si apre.', None),
    ('opla_404', 2.5, 4.0, None, None),
    ('opla_409', 4.0, 3.2, 'Compatta nel trasporto.', None),
    ('opla_395', 0.4, 3.6, 'Straordinaria quando si apre.', None),
    ('opla_394', 17.5, 3.4, None, None),
    ('opla_396', 19.5, 3.0, 'Cucina living', None),
    ('opla_391', 54.0, 3.0, None, None),
    ('opla_408', 58.0, 3.0, 'Bagno completo', None),
    ('opla_405', 11.0, 3.2, None, None),
    ('opla_389', 44.5, 3.4, None, None),
]

def card(text, path, big=False):
    im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F8b if big else F8
    # subtle bottom gradient for legibility
    for y in range(470, 720):
        a = int(150 * (y - 470) / 250)
        d.line([(0, y), (1280, y)], fill=(8, 12, 22, a))
    d.text((72, 590), text, font=f, fill=(255, 255, 255, 255), anchor='ls')
    d.rectangle([72, 612, 140, 616], fill=(140, 203, 58, 255))
    im.save(path)

def end_card(path):
    im = Image.new('RGB', (1280, 720), (16, 22, 38)); d = ImageDraw.Draw(im)
    logo = Image.open('/home/claude/work/brand/opla_white_payoff.png').convert('RGBA')
    logo.thumbnail((420, 220)); im.paste(logo, ((1280 - logo.width) // 2, 170), logo)
    d.text((640, 470), 'Oplà 37 m²  ·  2 camere  ·  bagno completo  ·  cucina living', font=F5, fill=(230, 236, 245), anchor='mm')
    d.text((640, 520), 'Configura la tua casa su opla.bosellocasa.net', font=F5s, fill=(155, 214, 83), anchor='mm')
    d.text((640, 640), 'Distribuito da Bosello Centro Expò Casa', font=F5s, fill=(170, 180, 200), anchor='mm')
    im.save(path)

def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', V + f + '.mp4'], capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(',')[:2]); return w, h

parts = []
for i, (f, ss, du, title, sub) in enumerate(SHOTS):
    w, h = probe(f)
    grade = 'eq=contrast=1.06:saturation=1.08:brightness=0.01,unsharp=5:5:0.5'
    if h > w:   # vertical: blurred fill + centred clip
        vf = (f"[0:v]split[a][b];[a]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=20:2,eq=brightness=-0.12[bg];"
              f"[b]scale=-2:720[fg];[bg][fg]overlay=(W-w)/2:0,{grade}")
    else:
        vf = f"[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,{grade}"
    vf += f",fps=30,fade=t=in:st=0:d=0.35,fade=t=out:st={du - 0.35}:d=0.35,format=yuv420p[v]"
    inputs = ['-ss', str(ss), '-t', str(du), '-i', V + f + '.mp4']
    if title:
        cp = OUT + f'card{i}.png'; card(title, cp)
        vf = vf.replace('format=yuv420p[v]', 'format=yuv420p[vv];[vv][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.35,fade=t=out:st=%s:d=0.35[v]' % (du - 0.35))
        inputs += ['-loop', '1', '-t', str(du), '-i', cp]
    out = OUT + f'seg{i:02d}.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', vf, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', out]
    subprocess.run(cmd, check=True); parts.append(out)
# end card 4 s
end_card(OUT + 'end.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '4', '-i', OUT + 'end.png', '-vf', 'fps=30,fade=t=in:st=0:d=0.5,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', OUT + 'seg99.mp4'], check=True)
parts.append(OUT + 'seg99.mp4')
open(OUT + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'list.txt', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-movflags', '+faststart', '-pix_fmt', 'yuv420p', OUT + 'opla_trailer.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '6.5', '-i', OUT + 'opla_trailer.mp4', '-frames:v', '1', '-q:v', '3', OUT + 'opla_trailer.jpg'], check=True)
print('done', os.path.getsize(OUT + 'opla_trailer.mp4'))
