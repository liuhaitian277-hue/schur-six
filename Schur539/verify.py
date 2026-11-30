"""Verify 40 restricted Schur-colouring impossibility certificates. Python 3.8+, no packages."""
import hashlib
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIGESTS = {
    "A": "9e149c007b778655afd199685ebcc76260604a44f4c322d8aa9a1d96afb71d20",
    "B": "00824bdd056da8543aa66878d3e1a86b123c7a814c701978e8d3c169226c4f58",
}
N = 539

def demand(condition, message):
    if not condition:
        raise ValueError(message)

def read_word(name):
    raw = (ROOT / (name + ".word")).read_bytes()
    demand(hashlib.sha256(raw).hexdigest() == DIGESTS[name], "incorrect source word")
    word = [0] + list(map(int, raw.strip().decode("ascii")))
    demand(len(word) == N and set(word[1:]) == set(range(1, 7)), "invalid six-colouring")
    for z in range(2, N):
        for x in range(1, z//2 + 1):
            demand(not (word[x] == word[z-x] == word[z]), "invalid source colouring")
    return word

def blocked(word, v, colour):
    """Can old points of this frozen colour forbid assigning it to v?"""
    if 2*v < N and word[2*v] == colour:
        return True
    for a in range(1, v//2 + 1):
        if word[a] == word[v-a] == colour:
            return True
    return any(word[a] == word[a+v] == colour for a in range(1, N-v))

def formula(word, frozen):
    # If all old members of each frozen class retain their colour, points in
    # vertices must use one of the other three colours. Other points can be ignored.
    vertices = [v for v in range(1, N+1)
                if (v == N or word[v] not in frozen) and all(blocked(word,v,c) for c in frozen)]
    location = {v: i for i,v in enumerate(vertices)}
    triples = [(x,y,x+y) for x in vertices for y in vertices if x <= y and x+y in location]
    degree = dict.fromkeys(vertices, 0)
    def var(x, colour):
        return 3*location[x] + colour + 1
    clauses = [[var(v,c) for c in range(3)] for v in vertices]
    for v in vertices:
        for c,d in combinations(range(3), 2):
            clauses.append([-var(v,c), -var(v,d)])
    for triple in triples:
        for v in triple:
            degree[v] += 1
        for c in range(3):
            clauses.append(list(dict.fromkeys(-var(v,c) for v in triple)))
    # Permute the three names so that the first vertex has colour 0 and the
    # second has colour 0 or 1. This restriction preserves existence.
    priority = sorted(vertices, key=lambda v: -degree[v])
    for j,v in enumerate(priority[:2]):
        for c in range(j+1,3):
            clauses.append([-var(v,c)])
    return vertices, clauses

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

def main():
    total = 0
    for name in ("A","B"):
        word = read_word(name)
        for frozen in combinations(range(1,7), 3):
            key = name + "".join(map(str,frozen))
            vertices, clauses = formula(word, frozen)
            steps = verify_trace(clauses, ROOT / "proofs" / (key + ".lrat"))
            print(f"{key}: {len(vertices)} forced to three colours; {steps} verified deductions")
            total += 1
    demand(total == 40, "incomplete family")
    print("All 40 local exclusions verified. No unrestricted upper bound of 538 follows.")

if __name__ == "__main__":
    main()
