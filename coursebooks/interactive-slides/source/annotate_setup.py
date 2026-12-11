"""Draw orange boxes on the RStudio screenshots and save web-sized copies for the setup page."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
BOX = json.loads(pathlib.Path('/tmp/rs/boxes.json').read_text())
OUT = pathlib.Path('web/setup'); OUT.mkdir(exist_ok=True)
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
# name -> crop box (x0, y0, x1, y1) in screenshot pixels, or None for the full window
CROP = {'s00-panes': None, 's01-about': (360, 150, 1080, 760), 's02-console': (0, 530, 780, 900), 's03-file-menu': (0, 0, 640, 560), 's04-new-directory': (300, 120, 1140, 760),
        's05-quarto-project': (300, 120, 1140, 760), 's06-project-form': (300, 120, 1140, 760), 's07-new-file': (0, 0, 820, 560), 's08-new-presentation': (300, 100, 1140, 800),
        's09-empty-document': (0, 60, 780, 560), 's10-pasted': (0, 60, 780, 900), 's11-save': (300, 100, 1140, 800), 's12-gear': (0, 60, 780, 560), 's13-render': (0, 60, 780, 560),
        's14-viewer': None, 's15-slider': (780, 360, 1440, 900), 's16-open-project': (0, 0, 640, 560)}
for name, crop in CROP.items():
    src = pathlib.Path(f'/tmp/rs/{name}.png')
    if not src.exists(): print('missing', name); continue
    im = Image.open(src).convert('RGB'); d = ImageDraw.Draw(im)
    for k, (x, y, w, h) in enumerate(BOX.get(name, [])):
        pad = 5
        for t in range(4): d.rounded_rectangle([x - pad - t, y - pad - t, x + w + pad + t, y + h + pad + t], radius=8, outline=(232, 113, 10))
        if len(BOX.get(name, [])) > 1:
            cx, cy = x - pad - 16, y + h / 2
            d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(232, 113, 10)); d.text((cx, cy), str(k + 1), fill='white', font=FONT, anchor='mm')
    if crop: im = im.crop(crop)
    im.save(OUT / f'{name}.webp', quality=88, method=6); print(name, im.size)
