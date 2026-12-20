"""Fetch pinned official sources. Existing modified vendor checkouts are preserved."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTF8 = 'utf-8'
REPOSITORIES = [
    ('OpenPLC_v3', 'https://github.com/thiagoralves/OpenPLC_v3.git', 'b5d41356dab4aeadca0dd7ca64ba542f870b595d'),
    ('OpenPLC_Editor', 'https://github.com/thiagoralves/OpenPLC_Editor.git', '2b4add40ec9bdb84d0768503ce26a6b7517268ba'),
]


def git(path, *args, capture=False):
    return subprocess.run(['git', '-C', str(path), *args], check=True, text=True, encoding=UTF8,
                          stdout=subprocess.PIPE if capture else None).stdout


def main():
    (ROOT / 'vendor').mkdir(exist_ok=True)
    for name, url, revision in REPOSITORIES:
        path = ROOT / 'vendor' / name
        if not path.exists():
            subprocess.run(['git', 'clone', '--no-checkout', url, str(path)], check=True)
            git(path, 'checkout', '--detach', revision)
        else:
            actual = git(path, 'rev-parse', 'HEAD', capture=True).strip()
            dirty = git(path, 'status', '--porcelain', '--', '.', ':(exclude)**/.DS_Store',
                        ':(exclude).DS_Store', capture=True).strip()
            if actual != revision or dirty:
                raise SystemExit(f'{path}: revision mismatch or local changes; preserve and inspect manually')
        if name == 'OpenPLC_Editor':
            git(path, 'submodule', 'update', '--init', '--depth', '1')
    print('Pinned sources ready')


if __name__ == '__main__':
    main()
