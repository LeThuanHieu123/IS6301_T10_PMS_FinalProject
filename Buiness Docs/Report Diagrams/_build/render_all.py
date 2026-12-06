"""Render mọi .drawio trong các thư mục con ra PNG cùng tên. Tham số: thư mục con (vd use-case) hoặc tên file chứa chuỗi."""
import sys, glob, os
sys.path.insert(0, r'C:/Users/Admin/Downloads/Advanced BA course/_build_scripts')
from render import render_many
root = os.path.dirname(os.path.abspath(__file__)) + '/..'
pat = sys.argv[1] if len(sys.argv) > 1 else ''
pairs = [(f, f[:-7] + '.png') for f in glob.glob(root + '/*/*.drawio') if pat in f]
render_many(pairs, scale=float(sys.argv[2]) if len(sys.argv) > 2 else 1.6)
