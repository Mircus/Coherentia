"""Run with Python 3. Exhaustive checks of the finite models, not of AIM."""
from itertools import product
from collections import Counter
def verify(k, r):
    signatures = set()
    count_summary = {}
    collision = False
    for x in product((0,1), repeat=k):
        # Columns are indexed by (named query or original brief, future count).
        base = tuple(int(sum(x)+t == k) for t in range(k+1))
        row = (base,) + tuple(base if b else (0,)*(k+1) for b in x[:r])
        signatures.add(row)
        collision |= count_summary.setdefault(sum(x),row) != row
    assert len(signatures)==2**r*(k-r+1)
    assert collision == (r>0 and k>1)
    return len(signatures)
if __name__=='__main__':
    checks = Counter()
    for k in range(1,13):
        for r in range(k+1):
            n = verify(k,r)
            checks['cases'] += 1
            checks['histories across cases'] += 2**k
            if k==12 and r in (0,3,6,12):
                print('k, r, states, bits:', k,r,n,(n-1).bit_length())
    print(dict(checks))
    universe=set(product((0,1),repeat=3))
    good={x for x in universe if sum(x)==2}
    joined=universe.copy()
    for i,j in [(0,1),(1,2),(0,2)]:
        seen={(x[i],x[j]) for x in good}
        joined &= {x for x in universe if (x[i],x[j]) in seen}
    assert joined-good=={(1,1,1)}
    assert 40+8<=50 and 40+8+8-50==6
    print('All checks passed.')

def replay(k, m):
    # Before the question: read an accessible prefix, transmit the suffix.
    # Each prefix fixes a clique of mutually distinguishable suffixes.
    groups = {}
    for x in product((0, 1), repeat=k):
        prefix, msg = x[:m], x[m:]
        signature = (sum(x), x)
        groups.setdefault(prefix, set()).add(signature)
        assert prefix + msg == x
        for j in range(k):
            assert (sum(x), x[j]) == (sum(prefix+msg), (prefix+msg)[j])
    assert max(map(len,groups.values())) == 2**(k-m)

def timeline():
    # Intervals have inclusive starts and exclusive ends.
    starts = (12, 38, 67)
    n = lambda t: sum(s<t for s in starts)
    assert (n(60), n(32)) == (2,1)
    for a in range(81):
        for b in range(a,81):
            assert n(b)-n(a) == sum(a<=s<b for s in starts)
    return 81*82//2

if __name__ == '__main__':
    for k in range(1,13):
        for m in range(k+1):
            replay(k,m)
    print('Replay: 90 fixed-prefix cases passed.')
    print('Timing:',timeline(),'boundary pairs passed.')

def named(k):
    answers = {}
    for x in product((0,1), repeat=k):
        c = sum(x)
        msg = c % k
        for j,bit in enumerate(x):
            total = k if msg==0 and bit else msg
            assert (total,bit) == (c,x[j])
            answers.setdefault((j,bit),set()).add(c)
    assert len(answers[0,0])==k

if __name__ == '__main__':
    for k in range(1,13):
        named(k)
    print('Named lookup checked for k=1 through 12.')
