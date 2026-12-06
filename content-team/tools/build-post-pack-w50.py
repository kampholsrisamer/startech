import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

A = '/home/user/02-assets/'
OUT = '/home/user/04-weeks/2026-W50/พร้อมโพสต์/'
TMP = '/tmp/claude-0/s/200259428486/scratchpad/frames/'
os.makedirs(TMP, exist_ok=True)
FB = '/usr/share/fonts/opentype/tlwg/Loma-Bold.otf'
NAVY = (13, 43, 89)
YEL = (255, 196, 0)

def font(sz): return ImageFont.truetype(FB, sz, layout_engine=ImageFont.Layout.RAQM)

def crop_frac(path, box):
    im = Image.open(A + path).convert('RGB'); w, h = im.size
    return im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))

def cover(im, W, H, ay=0.5):
    r = max(W/im.width, H/im.height)
    im = im.resize((int(im.width*r+1), int(im.height*r+1)), Image.LANCZOS)
    x = (im.width-W)//2; y = int((im.height-H)*ay)
    return im.crop((x, y, x+W, y+H))

def fit_on_blur(im, W, H):
    bg = cover(im, W, H).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.35)
    r = min(W/im.width, H/im.height)
    fg = im.resize((int(im.width*r), int(im.height*r)), Image.LANCZOS)
    bg.paste(fg, ((W-fg.width)//2, (H-fg.height)//2))
    return bg

def center_text(d, y, text, f, fill, W):
    tw = d.textlength(text, font=f)
    d.text(((W-tw)/2, y), text, font=f, fill=fill, stroke_width=3, stroke_fill=(0, 0, 0))

def headline(im, lines, top=True, sizes=(86, 62)):
    """dark gradient band + 1-2 lines of text"""
    W, H = im.size
    band = int(H*0.34)
    grad = Image.new('L', (1, band))
    for y in range(band):
        v = y/band if not top else 1-y/band
        grad.putpixel((0, y), int(235*min(1, v*1.8)))
    grad = grad.resize((W, band))
    dark = Image.new('RGB', (W, band), NAVY)
    y0 = 0 if top else H-band
    im.paste(dark, (0, y0), grad)
    d = ImageDraw.Draw(im)
    y = y0 + int(H*0.045) if top else H-band+int(band*0.45)
    for i, t in enumerate(lines):
        f = font(sizes[0] if i == 0 else sizes[1])
        center_text(d, y, t, f, (255, 255, 255) if i == 0 else YEL, W)
        y += (sizes[0] if i == 0 else sizes[1]) + 34
    return im

def footer(im, txt='สตาร์เทคสตีล · STARTECH STEEL'):
    W, H = im.size; d = ImageDraw.Draw(im); f = font(30)
    tw = d.textlength(txt, font=f)
    d.rectangle((0, H-62, W, H), fill=NAVY)
    d.text(((W-tw)/2, H-54), txt, font=f, fill=(255, 255, 255))
    return im

def subtitle(im, text, y_frac=0.70):
    W, H = im.size; d = ImageDraw.Draw(im)
    lines = text.split('\n')
    sz = 58
    while max(d.textlength(t, font=font(sz)) for t in lines) > W-140: sz -= 2
    f = font(sz)
    lh = 82; total = lh*len(lines)+40
    y0 = int(H*y_frac)
    box = Image.new('RGBA', (W-80, total), (0, 0, 0, 170))
    im.paste(box, (40, y0), box)
    y = y0+20
    for t in lines:
        center_text(d, y, t, f, (255, 255, 255), W); y += lh
    return im

def save(im, rel):
    p = OUT + rel; os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=92); return p

def video(segments, rel, top_label):
    """segments: list of (PIL image, subtitle, seconds)"""
    parts = []
    for i, (im, sub, sec) in enumerate(segments):
        fr = fit_on_blur(im, 1080, 1920) if im is not None else Image.new('RGB', (1080, 1920), NAVY)
        if top_label:
            d = ImageDraw.Draw(fr); f = font(44)
            d.rectangle((0, 150, 1080, 230), fill=NAVY)
            center_text(d, 160, top_label, f, YEL, 1080)
        subtitle(fr, sub)
        fp = TMP + f'{os.path.basename(rel)}_{i}.png'; fr.save(fp)
        seg = TMP + f'{os.path.basename(rel)}_{i}.mp4'
        n = int(sec*30)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', fp, '-vf',
            f"scale=2160:3840,zoompan=z='min(zoom+0.0006,1.08)':d={n}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30",
            '-frames:v', str(n), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30', seg], check=True)
        parts.append(seg)
    lst = TMP + 'list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    out = OUT + rel; os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', '-movflags', '+faststart', out], check=True)

S = 'site/2026-12-06-batch1/'
P = 'from-presentation/'

# ---- 1 FB Mon: S01
im = cover(Image.open(A+S+'S01-cellular-warehouse.jpg').convert('RGB'), 1080, 1350, 0.4)
save(footer(headline(im, ['คานมีรู แต่ไม่อ่อน', 'Cellular beam คานรังผึ้ง'])), '01-จ7ธค-Facebook/ภาพ.jpg')

# ---- 2 TikTok EP1
L2 = 'Roof Knowledge EP.1'
video([
    (Image.open(A+S+'S15-cellular-warehouse.jpg').convert('RGB'), 'คานเจาะรูแบบนี้\nทำไมยังแข็งแรง?', 3),
    (crop_frac('from-cellular-leaflet/page-2.jpg', (0.52, 0.235, 0.975, 0.415)), 'เริ่มจาก H-Beam ตัดตามแบบวิศวกร\nแล้วเชื่อมกลับเป็นคานใหม่', 7),
    (Image.open(A+S+'S01-cellular-warehouse.jpg').convert('RGB'), 'ได้คานรังผึ้งที่เบาลง แต่ยังรับน้ำหนักได้ดี\nเดินท่อผ่านรูได้ด้วย', 7),
    (Image.open(A+S+'S02-cellular-warehouse.jpg').convert('RGB'), 'จะสร้างโกดัง\nทักถามสตาร์เทคสตีลทาง LINE ได้เลย', 7),
], '02-อ8ธค-TikTok-EP1/คลิป-ภาพนิ่ง-24วิ.mp4', L2)
im = cover(Image.open(A+S+'S15-cellular-warehouse.jpg').convert('RGB'), 1080, 1920)
save(headline(im, ['คานเจาะรู', 'ทำไมยังแข็งแรง?'], sizes=(110, 80)), '02-อ8ธค-TikTok-EP1/ปก.jpg')

# ---- 3 FB Wed: real cross-sections (instead of AI)
a = crop_frac(P+'slide-11.jpg', (0.505, 0.07, 0.97, 0.56))   # PU sheets stacked
b = crop_frac(P+'slide-13.jpg', (0.60, 0.60, 0.97, 0.88))    # sandwich cross-sections
im = Image.new('RGB', (1080, 1350), NAVY)
im.paste(cover(a, 1080, 640), (0, 330)); im.paste(cover(b, 1080, 380), (0, 970))
d = ImageDraw.Draw(im)
center_text(d, 40, 'โกดังร้อน แก้ที่หลังคา', font(86), (255, 255, 255), 1080)
center_text(d, 160, 'เปล่า · PU · แซนด์วิช', font(62), YEL, 1080)
save(footer(im), '03-พ9ธค-Facebook/ภาพ.jpg')

# ---- 4 TikTok EP2 (hook = text card until real rust photo arrives)
video([
    (None, 'หลังคาโกดังบางหลัง\nไม่กี่ปีสนิมก็ขึ้น\nเพราะอะไร?', 3),
    (crop_frac('from-brochure/page-2.jpg', (0.06, 0.53, 0.70, 0.95)), 'เพราะเหล็กหลังคาไม่ได้เหมือนกันหมด\nต้องดูชั้นเคลือบที่อยู่ใต้สี', 7),
    (crop_frac(P+'slide-09.jpg', (0.405, 0.07, 0.97, 0.93)), 'เหล็กอลูซิงค์ ZINCALUME® ข้อมูลจากบลูสโคป\nทนการกัดกร่อนได้นานถึง 4 เท่า\nของเหล็กเคลือบสังกะสี', 7),
    (crop_frac(P+'slide-09.jpg', (0.03, 0.07, 0.205, 0.42)), 'ก่อนสั่งหลังคา ถามให้ชัดว่าใช้เหล็กม้วนแบรนด์ไหน\nชั้นเคลือบอะไร · ทักถามเราทาง LINE', 7),
], '04-พฤ10ธค-TikTok-EP2/คลิป-ภาพนิ่ง-24วิ.mp4', 'Roof Knowledge EP.2')
im = Image.new('RGB', (1080, 1920), NAVY)
save(headline(im, ['หลังคาสนิมเร็ว', 'ดูที่ชั้นเคลือบ'], sizes=(110, 80)), '04-พฤ10ธค-TikTok-EP2/ปก.jpg')

# ---- 5 LINE Fri: S04 + S09 pair, square
im = Image.new('RGB', (1040, 1040), NAVY)
im.paste(cover(Image.open(A+S+'S04-cellular-warehouse.jpg').convert('RGB'), 518, 760), (0, 280))
im.paste(cover(Image.open(A+S+'S09-pipe-truss-curved.jpg').convert('RGB'), 518, 760), (522, 280))
d = ImageDraw.Draw(im)
center_text(d, 40, 'โกดังของคุณ', font(80), (255, 255, 255), 1040)
center_text(d, 150, 'เหมาะกับโครงแบบไหน?', font(66), YEL, 1040)
save(im, '05-ศ11ธค-LINE/ภาพ.jpg')

# ---- 6 FB album Sat
order = ['S02', 'S12', 'S15', 'S13', 'S01']
for i, s in enumerate(order, 1):
    f = [x for x in os.listdir(A+S) if x.startswith(s)][0]
    im = cover(Image.open(A+S+f).convert('RGB'), 1080, 1350, 0.4)
    if i == 1: im = footer(headline(im, ['งานจริง', 'จากหน้างานจริง']))
    save(im, f'06-ส12ธค-Facebook-อัลบั้ม/{i}-{s}.jpg')

# ---- 7 TikTok EP3
video([
    (crop_frac(P+'slide-13.jpg', (0.60, 0.60, 0.97, 0.88)), 'โฟมใต้หลังคาโกดัง\nปลอดภัยเรื่องไฟแค่ไหน?', 3),
    (crop_frac(P+'slide-13.jpg', (0.365, 0.65, 0.59, 0.93)), 'โฟมพียูเกิดจากน้ำยาสองตัวผสมกัน\nแล้วฟูขึ้นเป็นฉนวน', 7),
    (crop_frac(P+'slide-13.jpg', (0.03, 0.65, 0.35, 0.93)), 'น้ำยา ICON STAR ที่เราใช้\nผ่านมาตรฐาน DIN4102 Class B2\nก่อนเลือกฉนวน ถามผลทดสอบทุกครั้ง', 7),
    (crop_frac(P+'slide-19.jpg', (0.0, 0.17, 0.52, 0.72)), 'อยากได้หลังคาฉนวนสำหรับโกดัง\nทักถามเราทาง LINE ได้', 7),
], '07-ส12ธค-TikTok-EP3/คลิป-ภาพนิ่ง-24วิ.mp4', 'Roof Knowledge EP.3')
im = cover(crop_frac(P+'slide-13.jpg', (0.03, 0.07, 0.59, 0.60)), 1080, 1920)
save(headline(im, ['ฉนวนใต้หลังคา', 'เรื่องไฟต้องถาม'], sizes=(110, 80)), '07-ส12ธค-TikTok-EP3/ปก.jpg')

# ---- 8 LINE Sun: brochure p4 color table
t = crop_frac('from-brochure/page-4.jpg', (0.0, 0.0, 1.0, 1.0))
t.save(TMP + 'p4.jpg')
print('done')

t = crop_frac('from-brochure/page-4.jpg', (0.0, 0.495, 1.0, 0.93))
im = Image.new('RGB', (1040, 1040), NAVY)
im.paste(cover(t, 1040, 800, 0.0), (0, 240))
d = ImageDraw.Draw(im)
center_text(d, 40, 'สีเดียวกัน', font(80), (255, 255, 255), 1040)
center_text(d, 140, 'รับประกันไม่เท่ากัน', font(66), YEL, 1040)
save(im, '08-อา13ธค-LINE/ภาพ.jpg')
