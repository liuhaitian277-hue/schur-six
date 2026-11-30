"""Independently verify the 538 lower bound for S(6) and two local obstructions at 539.

Run with Python 3.8+ (standard library only). The two published colour words
are from Adam McKenna, "The sixth Schur number is at least 538" (2026),
https://doi.org/10.5281/zenodo.23937655 and
https://github.com/mysticflounder/schur-538 (CC BY 4.0).
A and B reproduce schur6-538.word and schur6-538-b.word, with line wrapping.
The local obstruction certificates below were constructed for this check.

Colours are numbered 1..6. An old position changes if its new colour differs
from its colour in the reference word. All bounds here are necessary
conditions on extensions: the two local tests say nothing about existence of
an unrestricted valid colouring on 1..539.
"""
from hashlib import sha256
from itertools import combinations

N = 538
NEW = N + 1
COLOURS = range(1, 7)

WORDS = {
    "A": (
        "121453215141545522141213122344215141343523151244122541313532"
        "251514131223342131425552231312345221442151335313141552443221"
        "312243221515143533214121614245321514154551214121636214121614"
        "564151616162666614131656465161416662661616162666616661666666"
        "666666663661616666666666666666666666666666666666636666666166"
        "666616166666626166666626661666656465613141666626161615646541"
        "612141263612141215645141512354241612141233514151512234221312"
        "234425514131352315124412254321313225552413124332213141515223"
        "5313145221442151325343141512443221312141225545141512354121"
    ),
    "B": (
        "121453215141545522141213122344215141343523151244122541313532"
        "251514131223342131425552231312345221442151335313141552443221"
        "312243221515143533214121614245321514154651214121636214121614"
        "524151616162666614131656465161666662661666162666416665666666"
        "166666663665666666636666666666666661666666166666636666666166"
        "566656165466626161616626661415152465613541666626151615142545"
        "612141263612141215545141512354241612141233534151512234323312"
        "234425554131353315124412254321313225552413124332213141515223"
        "5313145221442151325343145512443221312141225545143512354121"
    ),
}
HASHES = {
    "A": "9e149c007b778655afd199685ebcc76260604a44f4c322d8aa9a1d96afb71d20",
    "B": "00824bdd056da8543aa66878d3e1a86b123c7a814c701978e8d3c169226c4f58",
}

# Keys give the four frozen colours. Values are sets of positions which
# those four colours cannot occupy and which admit no binary Schur colouring.
CORES = {'A': {'1234': [5, 262, 267, 272, 277, 534, 539],
       '1235': [11, 253, 264, 275, 286, 528, 539],
       '1236': [4, 5, 9, 11, 20, 29, 40, 519, 525, 526, 528, 530, 534, 535, 539],
       '1245': [37, 214, 251, 288, 325, 502, 539],
       '1246': [9, 13, 15, 24, 28, 37, 487, 502, 511, 515, 524, 530, 539],
       '1256': [4, 20, 24, 28, 491, 511, 515, 519, 535, 539],
       '1345': [17, 244, 261, 278, 295, 522, 539],
       '1346': [2, 13, 15, 17, 26, 41, 498, 522, 524, 526, 537, 539],
       '1356': [2, 4, 14, 18, 20, 517, 519, 521, 525, 535, 537, 539],
       '1456': [2, 22, 24, 26, 511, 513, 515, 517, 537, 539],
       '2345': [3, 263, 266, 267, 268, 270, 271, 272, 273, 276, 536, 538, 539],
       '2346': [1, 3, 9, 12, 13, 514, 523, 524, 526, 527, 530, 536, 538, 539],
       '2356': [3, 11, 14, 25, 503, 514, 525, 528, 536, 539],
       '2456': [3, 6, 12, 24, 36, 500, 503, 515, 527, 536, 539],
       '3456': [1, 2, 17, 19, 503, 520, 522, 536, 537, 538, 539]},
 'B': {'1234': [5, 262, 267, 272, 277, 534, 539],
       '1235': [11, 253, 264, 275, 286, 528, 539],
       '1236': [4, 5, 9, 11, 20, 29, 40, 519, 525, 526, 528, 530, 534, 535, 539],
       '1245': [37, 214, 251, 288, 325, 502, 539],
       '1246': [9, 13, 15, 24, 28, 37, 487, 502, 511, 515, 524, 530, 539],
       '1256': [4, 20, 24, 28, 491, 511, 515, 519, 535, 539],
       '1345': [7, 259, 266, 273, 280, 532, 539],
       '1346': [2, 5, 7, 9, 16, 18, 530, 532, 534, 537, 539],
       '1356': [4, 7, 11, 517, 521, 525, 528, 532, 539],
       '1456': [2, 22, 24, 26, 511, 513, 515, 517, 537, 539],
       '2345': [1, 268, 269, 270, 271, 538, 539],
       '2346': [1, 3, 9, 12, 13, 514, 523, 524, 526, 527, 530, 536, 538, 539],
       '2356': [3, 11, 14, 25, 503, 514, 525, 528, 536, 539],
       '2456': [3, 6, 12, 24, 36, 500, 503, 515, 527, 536, 539],
       '3456': [1, 2, 17, 19, 503, 520, 522, 536, 537, 538, 539]}}

def require(condition, message):
    if not condition:
        raise ValueError(message)


def positions(word):
    require(len(word) == N and set(word) == set("123456"), "incorrect alphabet or length")
    return [0] + list(map(int, word))


def check_word(word, expected_hash):
    require(sha256((word + "\n").encode("ascii")).hexdigest() == expected_hash, "hash mismatch")
    old = positions(word)
    pairs = 0
    for x in range(1, N // 2 + 1):
        for y in range(x, N - x + 1):
            require(not (old[x] == old[y] == old[x+y]), f"monochromatic triple {(x,y,x+y)}")
            pairs += 1
    require(pairs == 72361, "unexpected number of tested pairs")
    return old


def blocking_sets(old, v, colour):
    """Each yielded set must lose at least one old colour if v receives colour."""
    if 2*v <= N and old[2*v] == colour:
        yield (2*v,)  # v + v = 2v
    if v % 2 == 0 and old[v//2] == colour:
        yield (v//2,)  # v/2 + v/2 = v
    for a in range(1, (v+1)//2):
        b = v - a
        if old[a] == old[b] == colour:
            yield (a, b)  # a + b = v, distinct summands
    for a in range(1, N-v+1):
        if old[a] == old[a+v] == colour:
            yield (a, a+v)  # a + v = a+v


def disjoint_block_count(old, v, colour):
    used = set()
    count = 0
    for block in blocking_sets(old, v, colour):
        if used.isdisjoint(block):
            used.update(block)
            count += 1
    return count


def distance_bound(old, last_colour):
    # Each disjoint pair here forces a change to an old last_colour position.
    pairs = [(a, NEW-a) for a in range(1, NEW//2+1)
             if old[a] == old[NEW-a] == last_colour]
    extra = 0
    for pair in pairs:
        # At least one endpoint v changes to some other colour d. A disjoint
        # family of obstructions among the old d positions costs more changes,
        # all outside the old last_colour, so the two counts add.
        extra_for_pair = min(disjoint_block_count(old,v,d)
                             for v in pair for d in COLOURS if d != last_colour)
        extra = max(extra, extra_for_pair)
    return len(pairs), extra


def check_frozen_colours(old, frozen, core):
    # Every point of core is forbidden each frozen colour by a Schur triple
    # whose other positions would retain that colour. Only two colours remain.
    require(NEW in core and len(core) == len(set(core)), "bad core")
    for v in core:
        require(1 <= v <= NEW, "bad index")
        require(v == NEW or old[v] not in frozen, "unexpected frozen point")
        for colour in frozen:
            require(next(blocking_sets(old, v, colour), None) is not None,
                    "a proposed forbidden colour has no witness")
    # Exhaust every binary colouring of this small induced subproblem, up to
    # swapping the two colours. Bits set to 1 give the first colour.
    bit = {v: 1 << i for i,v in enumerate(core)}
    edges = {bit[a] | bit[b] | bit[a+b] for a in core for b in core
             if a <= b and a+b in bit}
    for red in range(0, 1 << len(core), 2):
        require(any((red & edge) in (0, edge) for edge in edges), "core is two-colourable")


def main():
    expected = {"A": [75,53,39,41,39,76], "B": [75,57,41,43,41,68]}
    for name, word in WORDS.items():
        old = check_word(word, HASHES[name])
        print(f"{name}: all 72,361 Schur pairs checked, zero violations")
        bounds = []
        for c in COLOURS:
            base, extra = distance_bound(old, c)
            bounds.append(base + extra)
            print(f"  colour(539)={c}: at least {base} + {extra} = {base+extra} changes")
        require(bounds == expected[name], "distance result differs")
        for frozen in combinations(COLOURS, 4):
            key = "".join(map(str, frozen))
            check_frozen_colours(old, frozen, CORES[name][key])
        print(f"  all 15 choices of four frozen colour classes ruled out; "
              f"at least {min(bounds)} of the original positions must change")
    print("Certified lower bound: S(6) >= 538. The exact value remains open.")


if __name__ == "__main__":
    main()
