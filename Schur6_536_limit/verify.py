"""Verify restrictions on six-colour Schur partitions. Python 3.8+, standard library."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = 537
BOARD = (1 << (N + 1)) - 2
SOURCE_DIGESTS = {1696: '6d4794df0f86e60e60aa3f8b33af2ba5a989bd03fdeea2c39637c4f735b54650', 1778: '440a63c4c66a0ff919e8094e1235d5fcb1caa444eef56ede46c2358ed5335211'}


def numbers(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask -= low


def forbidden(mask):
    """All positions incompatible with one currently fixed colour class."""
    result = 0
    for a in numbers(mask):
        result |= (mask << a) | (mask >> a)
        if a % 2 == 0:
            result |= 1 << (a // 2)
    return result & BOARD


def find_triple(mask):
    for x in numbers(mask):
        ys = (mask >> x) & mask
        if ys:
            y = (ys & -ys).bit_length() - 1
            return x, y, x + y
    return None


def source_word(length):
    path = ROOT / f"schur-7-lower-{length}.txt"
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_DIGESTS[length]:
        raise ValueError("input digest mismatch")
    word = bytes(map(int, b"".join(raw.split()).decode("ascii")))
    if len(word) != length or set(word) != set(range(7)):
        raise ValueError("invalid seven-colour input")
    for z in range(2, length + 1):
        for x in range(1, z // 2 + 1):
            if word[x-1] == word[z-x-1] == word[z-1]:
                raise ValueError("the input has a monochromatic sum")
    return word


def residual_formula(word, kept, excluded):
    """Exactly encode six-colour completions of the five fixed classes."""
    domains = {}
    movable = set()
    for x, label in enumerate(word, 1):
        if label in kept:
            domains[x] = {kept.index(label)}
        else:
            movable.add(x)
            domains[x] = {5} | {i for i, label in enumerate(kept)
                                 if not ((excluded[label] >> x) & 1)}

    def variable(x, colour):
        return 6 * (x - 1) + colour + 1

    clauses = []
    for x in sorted(movable):
        colours = sorted(domains[x])
        clauses.append([variable(x, c) for c in colours])
        for c, d in combinations(colours, 2):
            clauses.append([-variable(x, c), -variable(x, d)])
    for z in range(2, N+1):
        for x in range(1, z//2 + 1):
            y = z - x
            for c in sorted(domains[x] & domains[y] & domains[z]):
                clauses.append([-variable(a, c) for a in dict.fromkeys((x, y, z))
                                if a in movable])
    return clauses


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def verify_trace(clauses, filename):
    """Check the RUP-only fragment of LRAT by explicit unit propagation."""
    known = dict(enumerate(clauses, 1))
    previous = len(known)
    additions = 0
    with filename.open(encoding="ascii") as handle:
        for line in handle:
            fields = line.split()
            demand(fields[-1] == "0", "unterminated line")
            if fields[1] == "d":
                # Retaining a previously derived consequence is sound.
                continue
            index = int(fields[0])
            demand(index > previous, "non-increasing clause number")
            previous = index
            split = fields.index("0", 1)
            learnt = list(map(int, fields[1:split]))
            hints = list(map(int, fields[split+1:-1]))
            demand(hints and all(h > 0 and h in known for h in hints), "invalid RUP hints")
            # Under the negation of learnt, each hinted clause must force its
            # last unassigned literal, or end the chain with a contradiction.
            true = {-s for s in learnt}
            demand(all(-s not in true for s in true), "tautology in trace")
            conflict = False
            for h in hints:
                clause = known[h]
                pending = [s for s in clause if -s not in true]
                if not pending:
                    conflict = True
                    break
                demand(len(pending) == 1 and pending[0] not in true, "hint is not a unit")
                true.add(pending[0])
            demand(conflict, "no contradiction under the negated clause")
            known[index] = learnt
            additions += 1
            if not learnt:
                return additions
    raise ValueError("proof never derived the empty clause")

def check(length):
    source = source_word(length)
    demand(len(set(source[:536])) == 6, "missing lower witness at 536")
    modulus = length + 1
    seen = set()
    stats = Counter()
    for step in range(1, modulus):
        if modulus // gcd(step, modulus) <= N:
            continue
        stats["steps"] += 1
        word = bytes(source[step * x % modulus - 1] for x in range(1, N+1))
        if word in seen:
            continue
        seen.add(word)
        classes = [sum(1 << x for x, label in enumerate(word, 1) if label == c)
                   for c in range(7)]
        excluded = [forbidden(group) for group in classes]
        for kept in combinations(range(7), 5):
            forced = BOARD
            for c in kept:
                forced &= excluded[c] & ~classes[c]
            if find_triple(forced):
                stats["forced triple"] += 1
                continue
            clauses = residual_formula(word, kept, excluded)
            stem = f"{length}_{step}_" + "".join(map(str, kept))
            verify_trace(clauses, ROOT / "proofs" / (stem + ".lrat"))
            stats["LRAT"] += 1
    return len(seen), dict(stats)


if __name__ == "__main__":
    expected = {1696: (848, 1696, 17774, 34), 1778: (888, 1776, 18621, 27)}
    for length in SOURCE_DIGESTS:
        count, stats = check(length)
        actual = count, stats["steps"], stats["forced triple"], stats["LRAT"]
        demand(actual == expected[length], f"unexpected counts {actual}")
        print(f"{length} terms: {count} samplings; {stats}", flush=True)
    print("Verified: each restricted construction attains 536 and cannot attain 537.")
