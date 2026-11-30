"""Replay the calculations and the checked certificates from the archive."""
from math import isqrt
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    for name in ('verify_schur6.py', 'Schur539/verify.py', 'Schur6_536_limit/verify.py',
                 'Schur539_affine_progress/verify.py'):
        print(f'\nChecking {name}', flush=True)
        subprocess.run([sys.executable, str(ROOT / name)], cwd=ROOT, check=True)
    prime = 1777
    if any(prime % d == 0 for d in range(2, isqrt(prime) + 1)):
        raise ValueError('incorrect primality assumption')
    if pow(2, 37, prime) != prime - 1:
        raise ValueError('incorrect modular exponent')
    print('All proof certificates and endpoint arithmetic verified.')


if __name__ == '__main__':
    main()
