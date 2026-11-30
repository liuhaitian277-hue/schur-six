"""Retrieve the pinned Chen–Zhu–Long input for the certificate checks."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
NAME = 'evolved_words.txt.gz'
SOURCE = (
    'https://raw.githubusercontent.com/jeffchen006/Schur-Number-6/'
    '5148494527df1e61e199bad21018e9a0bebbf0e0/evolve538/' + NAME
)
SHA256 = 'bbcb8f39937278c34426caed972274493f410021d0bf40f78e0730ebe0936d19'


def main():
    target = ROOT / 'Schur539_affine_progress' / NAME
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == SHA256:
        print(f'Input already verified: {NAME}')
        return

    with urlopen(SOURCE, timeout=30) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError(f'Unexpected SHA-256 digest for {NAME}')
    target.write_bytes(payload)
    print(f'Downloaded and verified: {NAME}')


if __name__ == '__main__':
    main()
