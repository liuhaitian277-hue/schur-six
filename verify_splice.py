"""Exhaust the published-word splices described in the paper."""
from multiprocessing import Pool
from pathlib import Path
from Schur539_affine_progress.verify import verify_words

N = 539
CUTS = (269, 270, 271, 275, 280, 290, 300, 320, 350, 400, 450, 500)
EXPECTED = (994009, 994009, 994009, 991018, 991018, 990021,
            990021, 977060, 837480, 754729, 693912, 37886)


def group_masks(word):
    groups = dict.fromkeys('123456', 0)
    for position, colour in enumerate(word, 1):
        groups[colour] |= 1 << position
    return groups.values()


def positions(mask):
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask -= lowest


def prefix_profile(word, cut):
    profile = []
    for group in group_masks(word[:cut]):
        sums = 0
        for position in positions(group):
            sums |= group << position
        profile.append((group, sums))
    return tuple(sorted(profile))


def suffix_profile(word, cut):
    profile = []
    # Reverse a valid prefix. This maps its positions to [cut+1, 539].
    for group in group_masks(word[:N-cut][::-1]):
        differences = 0
        for position in positions(group):
            differences |= group >> position
        profile.append((group << cut, differences))
    return tuple(sorted(profile))


def has_matching(prefix, suffix):
    options = []
    for group, differences in suffix:
        compatible = 0
        for i, (first, sums) in enumerate(prefix):
            if not (group & sums or first & differences):
                compatible |= 1 << i
        if not compatible:
            return False
        options.append(compatible)
    options.sort(key=lambda mask: bin(mask).count('1'))

    def search(row, used):
        if row == 6:
            return True
        for i in positions(options[row] & ~used):
            if search(row + 1, used | (1 << i)):
                return True
        return False

    return search(0, 0)


def replay_cut(task):
    cut, words = task
    prefixes = {prefix_profile(word, cut) for word in words}
    suffixes = {suffix_profile(word, cut) for word in words}
    for prefix in prefixes:
        for suffix in suffixes:
            if has_matching(prefix, suffix):
                raise ValueError(f'valid splice at cut {cut}')
    return len(prefixes) * len(suffixes)


def main():
    words, _ = verify_words()
    with Pool(3) as processes:
        counts = tuple(processes.map(replay_cut, [(cut, words[:-1]) for cut in CUTS]))
    if counts != EXPECTED or sum(counts) != 10245172:
        raise ValueError(f'incorrect splice counts: {counts}')
    print('Checked 10,245,172 word-splice pairs across 12 cuts.')


if __name__ == '__main__':
    main()
