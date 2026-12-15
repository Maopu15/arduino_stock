"""Fetch the pinned Gecko SDK subset and verify each upstream Git blob ID."""
import concurrent.futures, hashlib, subprocess
from pathlib import Path

revision = "59d2160fe448b13730a91c0f019a8b4c53c43eb2"
def fetch(line):
    sha, name = line.split()
    dest = Path('sdk') / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        url = f'https://raw.githubusercontent.com/SiliconLabs/gecko_sdk/{revision}/{name}'
        data = subprocess.check_output(['curl','-fsSL','--retry','3',url])
    else:
        data = dest.read_bytes()
    if hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest() != sha:
        raise ValueError(f'Unexpected file contents: {name}')
    if not dest.exists():
        dest.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    list(pool.map(fetch, Path('sdk-files.txt').read_text().splitlines()))
