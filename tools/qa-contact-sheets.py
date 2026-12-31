"""Create labelled review sheets while retaining every full-resolution screenshot."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import json

root = Path('output/qa')
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 15)
small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 12)
for phase in ('before', 'after'):
    folder = root / phase
    sheets = folder / 'sheets'
    sheets.mkdir(exist_ok=True)
    pages = {}
    for file in folder.glob('*.jpg'):
        slug, width = file.stem.rsplit('-', 1)
        if width.isdigit(): pages.setdefault(slug, []).append((int(width), file))
    for slug, files in pages.items():
        files.sort()
        sheet = Image.new('RGB', (5*330, 2*950+40), '#e8edf2')
        draw = ImageDraw.Draw(sheet)
        draw.text((10,8), f'{phase.upper()} / {slug} / first 900px of every viewport (full images retained)', font=font, fill='black')
        for index, (width, file) in enumerate(files):
            x=(index%5)*330+5; y=(index//5)*950+40
            draw.text((x+5,y),str(width)+'px',font=font,fill='black')
            image=Image.open(file)
            image=image.crop((0,0,width,min(900,image.height)))
            image.thumbnail((320,900),Image.Resampling.LANCZOS)
            sheet.paste(image,(x,y+25))
        sheet.save(sheets/(slug+'.jpg'),quality=88)
    print(phase, len(pages), 'route contact sheets')

# A browsable review index links every captured page and viewport.
links=[]
for phase in ('before','after'):
    for file in sorted((root/phase).glob('*.jpg')):
        links.append(f'<li><a href="{phase}/{file.name}">{phase}: {file.stem}</a></li>')
(root/'screenshots.html').write_text('<!doctype html><meta charset="utf-8"><title>Responsive screenshot review</title><h1>Website QA screenshots</h1><p>Full-page captures at all ten requested widths.</p><ul>'+''.join(links)+'</ul>',encoding='utf-8')
