import os, json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
root = Path('.').resolve()
lib_dir = root / 'assets' / 'visual_library'

print('=' * 60)
print('DISCOVERED TOPIC LIBRARY DIRECTORIES:')
print('=' * 60)
if lib_dir.exists():
    for d in sorted(lib_dir.iterdir()):
        if d.is_dir():
            files = list(d.glob('*.*'))
            print(f'  Branch: {d.name:<24} | Path: {d.relative_to(root)} | Assets: {len(files)}')
            for f in files[:4]:
                print(f'    - {f.name} ({f.stat().st_size} bytes)')
            if len(files) > 4:
                print(f'    ... and {len(files)-4} more')
    manifest_p = lib_dir / 'manifest.json'
    if manifest_p.exists():
        mf = json.loads(manifest_p.read_text(encoding='utf-8'))
        print(f'\nManifest: total_assets={mf.get("total_assets")}, domains={list(mf.get("domains", {}).keys())}')
else:
    print('No visual_library directory found!')

print('\n' + '=' * 60)
print('DETECTED API KEYS IN .ENV:')
print('=' * 60)
env_file = root / '.env'
if env_file.exists():
    for line in env_file.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            k = k.strip()
            v = v.strip()
            masked = v[:4] + '...' + v[-4:] if len(v) > 8 else ('[SET]' if v else '[EMPTY]')
            print(f'  {k:<24} = {masked}')
print('=' * 60)
