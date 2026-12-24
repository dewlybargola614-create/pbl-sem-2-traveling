"""Run before every push that changes a .css or .js file: python3 tools/release.py

Stamps a new version on index.html and version.txt, so browsers load the new files at once instead of a saved old copy.
"""
import hashlib, pathlib, re

root = pathlib.Path(__file__).parent.parent
files = sorted([*root.glob('*.js'), *root.glob('*.css')])
v = hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()[:10]
page = root / 'index.html'
html = page.read_text('utf8')
html = re.sub(r'((?:src|href)="[\w.]+\.(?:js|css))(?:\?v=\w*)?"', rf'\1?v={v}"', html)
html = re.sub(r"const V='\w*'", f"const V='{v}'", html)
page.write_text(html, 'utf8')
(root / 'version.txt').write_text(v + '\n')
print(v)
