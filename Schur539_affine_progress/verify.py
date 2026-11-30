"""Run with Python 3.8+ and a C++17 compiler. No third-party Python packages."""
import gzip
import hashlib
import os
import shlex
import subprocess
import tempfile
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = 539
DIGESTS = {
    "schur-7-lower-1696.txt": "6d4794df0f86e60e60aa3f8b33af2ba5a989bd03fdeea2c39637c4f735b54650",
    "schur-7-lower-1778.txt": "440a63c4c66a0ff919e8094e1235d5fcb1caa444eef56ede46c2358ed5335211",
    "evolved_words.txt.gz": "bbcb8f39937278c34426caed972274493f410021d0bf40f78e0730ebe0936d19",
    "A.word": "9e149c007b778655afd199685ebcc76260604a44f4c322d8aa9a1d96afb71d20",
    "B.word": "00824bdd056da8543aa66878d3e1a86b123c7a814c701978e8d3c169226c4f58",
    "affine538.word": "6fd31ebb7ccda7010e33e0c11503368057a18f62b8878105f8f72582c765faad",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def group_masks(word, labels):
    return [sum(1 << x for x,c in enumerate(word,1) if c == label) for label in labels]

def sum_free(mask):
    rest = mask
    while rest:
        bit = rest & -rest
        x = bit.bit_length() - 1
        if (mask >> x) & mask:
            return False
        rest -= bit
    return True

def verify_words():
    for name, digest in DIGESTS.items():
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name)
    with gzip.open(ROOT/'evolved_words.txt.gz', 'rt') as data:
        words = [''.join(str(int(c)+1) for c in line.split()[2])
                 for line in data if not line.startswith('#') and line.split()[1]=='538']
    require(len(words)==1021, 'public sample count')
    for name in ('A.word','B.word','affine538.word'):
        words.append((ROOT/name).read_text().strip())
    for word in words:
        require(len(word)==538 and set(word)==set('123456'), 'invalid six-colour word')
        require(all(map(sum_free, group_masks(word, '123456'))), 'monochromatic sum')
    sources = {n: ''.join((ROOT/f'schur-7-lower-{n}.txt').read_text().split())
               for n in (1696,1778)}
    for n,w in sources.items():
        require(len(w)==n and set(w)==set('0123456') and
                all(map(sum_free,group_masks(w,'0123456'))), 'invalid source')
    example = words[-1]
    # Original labels 0 and 4 have empty classes in this window. The mapping
    # is injective even including those two labels.
    rename={'0':'2','1':'4','2':'1','3':'3','4':'5'}
    block=sources[1778][620:620+538]
    pins=[x for x,old in enumerate(block,1) if old in rename]
    require(pins==[1,4,10,529,535,538], 'affine pin locations')
    require(all(example[x-1]==rename[block[x-1]] for x in pins), 'affine inclusion')
    return words,sources

def partition_branches(scanner, sources):
    text=subprocess.check_output([scanner],cwd=ROOT,text=True)
    pairs=[tuple(map(int,line.split())) for line in text.splitlines()]
    require(len(set(pairs))==len(pairs)==1080, 'incorrect starting list')
    branches=defaultdict(set)
    for n,step,offset in pairs:
        word=''.join(sources[n][(offset+step*x)%(n+1)-1] for x in range(1,N+1))
        groups=group_masks(word,'0123456')
        for fixed in combinations([m for m in groups if sum_free(m)],5):
            key=tuple(sorted((0,*fixed)))
            branches[key].add((n,step,offset))
    return branches

def to_pins(masks):
    result=['0']*N
    for c,group in enumerate(masks,1):
        while group:
            bit=group & -group
            result[bit.bit_length()-2]=str(c)
            group-=bit
    return ''.join(result)

def prefix(word):
    labels={}
    return ''.join(str(labels.setdefault(c,len(labels)+1)) for c in word[:166])+'0'*(N-166)

def replay(stem, jobs, checker, temp):
    proof=temp/(stem+'.proof')
    with gzip.open(ROOT/(stem+'.trees.gz'),'rb') as compressed:
        proof.write_bytes(compressed.read())
    records=[]
    with proof.open() as inp:
        for line in inp:
            records.append(int(line.split(maxsplit=1)[0]))
    require(records==sorted(set(records)), 'proof ids not increasing')
    positions=temp/(stem+'.positions')
    with positions.open('w') as out:
        for i in records:
            require(0<=i<len(jobs),'out-of-range proof identifier')
            out.write(f'{i} {jobs[i]}\n')
    subprocess.run([checker,positions,proof],check=True)
    return set(records)

def main():
    words,sources=verify_words()
    compiler=shlex.split(os.environ.get('CXX','c++'))
    with tempfile.TemporaryDirectory() as folder:
        temp=Path(folder)
        for name in ('scan','check_tree','edit_distance'):
            subprocess.run(compiler+['-O2','-std=c++17',str(ROOT/(name+'.cpp')),'-o',str(temp/name)],check=True)
        branches=partition_branches(temp/'scan',sources)
        keys=sorted(branches,key=lambda k:(sum(bin(m).count('1') for m in k),k))
        require(len(keys)==2902,'distinct partial assignments')
        proven=replay('affine',[to_pins(k) for k in keys],temp/'check_tree',temp)
        pending=set().union(*(branches[k] for i,k in enumerate(keys) if i not in proven))
        expected={tuple(map(int,line.split())) for line in
                  (ROOT/'remaining.tsv').read_text().splitlines()[1:]}
        require(pending==expected and len(pending)==626,'remaining parameter list')
        print('539 entries: 454 of 1080 parameter pairs excluded. Remaining by source:',
              dict(Counter(p[0] for p in pending)),flush=True)
        prefixes=sorted(set(prefix(w) for w in words[:-1]))
        if prefix(words[-1]) not in prefixes:
            prefixes.append(prefix(words[-1]))
        require(len(prefixes)==784,'unexpected prefix collection')
        checked=replay('prefix',prefixes,temp/'check_tree',temp)
        require(checked==set(range(len(prefixes))),'missing prefix proof')
        result=subprocess.check_output([temp/'edit_distance'],input='\n'.join(words)+'\n',text=True)
        rows=[list(map(int,line.split())) for line in result.splitlines()]
        require(len(rows)==1024 and all(len(row)==6 for row in rows),'distance results missing')
        require(min(map(min,rows))==39 and rows[-1]==[67,59,43,44,44,84],'distance results differ')
        histogram={39:15, 40:195, 41:322, 42:166, 43:102, 44:106, 45:99, 46:19}
        require(dict(Counter(map(min, rows)))==histogram, 'unexpected bound distribution')
        require(rows[-3:-1]==[[75,53,39,41,39,76],[75,57,41,43,41,68]], 'A or B bounds differ')
        def pair_only(word):
            count=Counter(word[x-1] for x in range(1,270) if word[x-1]==word[N-x-1])
            return min(count[c] for c in '123456')
        require(min(map(pair_only,words))==28, 'direct pair bounds differ')
        print('All 1024 length-538 input colourings and the shifted construction verified.')
        print('All require at least 39 old positions to change, including one in the first 166.')
        print('The supplied shifted construction requires at least 43 old positions to change.')

if __name__=='__main__':
    main()
