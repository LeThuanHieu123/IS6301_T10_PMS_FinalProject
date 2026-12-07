"""Ghép nhiều PNG thành một ảnh để soát nhanh (không phải hình nộp). Dùng: python montage.py out.png a.png b.png ... [--w 1800]"""
import sys
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
W = int(sys.argv[sys.argv.index('--w') + 1]) if '--w' in sys.argv else 1800
out, files = args[0], [a for a in args[1:] if not a.isdigit()]
ims = [Image.open(f).convert('RGB') for f in files]
cols = 2
cw = W // cols
rows = []
for i in range(0, len(ims), cols):
    row = [im.resize((cw, int(im.height * cw / im.width))) for im in ims[i:i + cols]]
    rows.append(row)
H = sum(max(r.height for r in row) + 10 for row in rows)
canvas = Image.new('RGB', (W, H), 'white')
y = 0
for row in rows:
    x = 0
    for im in row:
        canvas.paste(im, (x, y)); x += cw
    y += max(r.height for r in row) + 10
canvas.save(out)
print(out, canvas.size)
