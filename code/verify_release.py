"""Verify the frozen companion inventory and SHA-256 checksums before regeneration."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
m=json.loads((R/'outputs/release_manifest.json').read_text());paths=set()
for x in m['files']:
 p=R/x['path'];assert p.is_file() and p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['path'];paths.add(x['path'])
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
 sha,path=line.split('  ',1);assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha,path
assert paths=={p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS.txt','release_manifest.json') and '__pycache__' not in p.parts and '.git' not in p.relative_to(R).parts and p.relative_to(R).as_posix() != '.gitignore'},'Unexpected or missing files'
print(f'PASS: {len(paths)} payload files, manifest and SHA-256 inventory.')
