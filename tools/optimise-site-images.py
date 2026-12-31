"""Build responsive assets; retains existing photographs and brand originals."""
from pathlib import Path
from PIL import Image, ImageOps
import json

root = Path(__file__).resolve().parents[1]
images = root / 'backend/core/static/core/images'
records = []
for folder in ('programmes', 'screenshots'):
    directory = images / folder
    directory.mkdir(exist_ok=True)
    for source in directory.glob('*.webp'):
        if source.stem.rsplit('-', 1)[-1].isdigit():
            continue
        original = ImageOps.exif_transpose(Image.open(source)).convert('RGB')
        for width in (480, 768, 1024, 1536):
            target = directory / f'{source.stem}-{width}.webp'
            size = (width, round(original.height * width / original.width))
            original.resize(size, Image.Resampling.LANCZOS).save(target, 'WEBP', quality=83, method=6)
            records.append({'file': str(target.relative_to(root)), 'width': width, 'bytes': target.stat().st_size})

logo = Image.open(images / 'edtech-hub-logo-mark.png')
for width in (96, 192):
    logo.resize((width,width), Image.Resampling.LANCZOS).save(images / f'edtech-hub-logo-mark-{width}.webp', 'WEBP', quality=95, method=6)
logo.resize((32,32), Image.Resampling.LANCZOS).save(images / 'favicon-32.png', optimize=True)
(root / 'output/qa/image-sizes.json').write_text(json.dumps(records, indent=2))
print(f'Built {len(records)} responsive image variants. Header logo:', (images/'edtech-hub-logo-mark-96.webp').stat().st_size, 'bytes')
