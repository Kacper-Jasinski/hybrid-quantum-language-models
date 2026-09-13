# hybrid-quantum-language-models/analysis/test_jonckheere.py
#
# Checks jonckheere.py against results computed independently in the same run,
# rather than against numbers copied from a table. The two that carry the most
# weight are the SciPy cross-check (validates the tie correction against foreign
# code) and the permutation moments (validates E[J] and Var[J] exhaustively).
#
# Run: .venv/bin/python analysis/test_jonckheere.py   (or pytest)

import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jonckheere import jonckheere_terpstra


def brute_force_J(groups):
    """Triple-loop pair count — the reference for the statistic."""

    J = 0.0
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            for a in groups[i]:
                for b in groups[j]:
                    if b > a:
                        J += 1.0
                    elif b == a:
                        J += 0.5
    return J


def test_statistic_matches_brute_force():
    rng = np.random.default_rng(20260913)

    for trial in range(200):
        k = int(rng.integers(2, 5))
        if trial % 2 == 0:
            groups = [rng.normal(size=int(rng.integers(2, 8))) for _ in range(k)]
        else:
            # Small integers force repeats, so half the trials carry ties
            groups = [rng.integers(0, 4, size=int(rng.integers(2, 8))).astype(float) for _ in range(k)]
        got = jonckheere_terpstra(groups).statistic
        expected = brute_force_J(groups)
        assert got == expected, f"J={got} != {expected}"

    print("OK  statistic matches the direct count (200 trials, with and without ties)")


def test_hand_worked_examples():
    # [1,2] < [3,4]: all 4 pairs increasing -> J = 4; N=4, E = (16-8)/4 = 2
    r = jonckheere_terpstra([[1, 2], [3, 4]])
    assert r.statistic == 4.0 and r.expectation == 2.0, (r.statistic, r.expectation)

    # three singleton groups in order: 3 pairs -> J = 3; E = (9-3)/4 = 1.5
    r = jonckheere_terpstra([[1], [2], [3]])
    assert r.statistic == 3.0 and r.expectation == 1.5, (r.statistic, r.expectation)

    # partial tie: a in {5,5}, b in {5,6} -> 0.5 + 1 per a, so J = 3
    r = jonckheere_terpstra([[5, 5], [5, 6]])
    assert r.statistic == 3.0 and r.expectation == 2.0, (r.statistic, r.expectation)

    print("OK  three hand-worked examples: J = 4, 3, 3")


def test_degenerate_sample_raises():
    """All values equal -> zero variance, so z is undefined and must not pass silently."""

    try:
        jonckheere_terpstra([[5, 5], [5, 5]])
    except ValueError:
        print("OK  zero-variance sample rejected with an exception, not silently")
        return
    raise AssertionError("expected ValueError for a degenerate sample")


def test_matches_mann_whitney_for_two_groups():
    rng = np.random.default_rng(7)

    for trial in range(200):
        n1, n2 = int(rng.integers(2, 12)), int(rng.integers(2, 12))
        if trial % 2 == 0:
            g1, g2 = rng.normal(size=n1), rng.normal(size=n2)
        else:
            g1 = rng.integers(0, 5, size=n1).astype(float)
            g2 = rng.integers(0, 5, size=n2).astype(float)
        J = jonckheere_terpstra([g1, g2]).statistic
        # J counts (b > a) for b in the second group, i.e. U with x=g2, y=g1
        U = stats.mannwhitneyu(g2, g1, alternative="greater", method="asymptotic").statistic
        assert J == U, f"J={J} != U={U}"

    print("OK  for k=2 J equals SciPy's U statistic (200 trials, ties included)")


def test_variance_matches_scipy_for_two_groups():
    rng = np.random.default_rng(99)

    for trial in range(200):
        n1, n2 = int(rng.integers(3, 12)), int(rng.integers(3, 12))
        if trial % 2 == 0:
            g1, g2 = rng.normal(size=n1), rng.normal(size=n2)
        else:
            g1 = rng.integers(0, 5, size=n1).astype(float)
            g2 = rng.integers(0, 5, size=n2).astype(float)
        if len(np.unique(np.concatenate([g1, g2]))) == 1:
            continue

        r = jonckheere_terpstra([g1, g2], alternative="increasing")
        # Asymptotic, no continuity correction, so the two are directly comparable
        sp = stats.mannwhitneyu(g2, g1, alternative="greater",
                                method="asymptotic", use_continuity=False)
        z_scipy = stats.norm.isf(sp.pvalue)
        assert np.isclose(r.z, z_scipy, rtol=1e-10, atol=1e-10), (r.z, z_scipy)
        assert np.isclose(r.pvalue, sp.pvalue, rtol=1e-10, atol=1e-12), (r.pvalue, sp.pvalue)

    print("OK  for k=2 z and p agree with SciPy to 1e-10 (ties included)")


def test_moments_match_permutation_distribution():
    """E[J] and Var[J] against a full enumeration of all N! assignments."""

    for pooled, sizes in [
        ([1.0, 1.0, 2.0, 2.0, 3.0, 3.0], (2, 2, 2)),   # ties
        ([1.0, 2.0, 3.0, 4.0, 5.0], (2, 2, 1)),        # no ties, unequal groups
        ([0.0, 0.0, 0.0, 1.0, 1.0], (3, 2)),           # heavy ties, k=2
    ]:
        Js = []
        for perm in itertools.permutations(range(len(pooled))):
            values = [pooled[i] for i in perm]
            groups, offset = [], 0
            for s in sizes:
                groups.append(values[offset:offset + s])
                offset += s
            Js.append(brute_force_J(groups))
        Js = np.asarray(Js)

        observed = [pooled[sum(sizes[:i]):sum(sizes[:i + 1])] for i in range(len(sizes))]
        r = jonckheere_terpstra(observed)
        assert np.isclose(r.expectation, Js.mean(), atol=1e-9), (r.expectation, Js.mean())
        assert np.isclose(r.variance, Js.var(ddof=0), atol=1e-9), (r.variance, Js.var(ddof=0))

    print("OK  E[J] and Var[J] equal the exact permutation moments (3 layouts)")


def test_variance_reduces_without_ties():
    rng = np.random.default_rng(4242)

    for _ in range(100):
        sizes = rng.integers(2, 9, size=int(rng.integers(2, 5)))
        values = rng.permutation(np.arange(float(sizes.sum())))   # distinct by construction
        groups, offset = [], 0
        for s in sizes:
            groups.append(values[offset:offset + s])
            offset += s

        r = jonckheere_terpstra(groups)
        n = sizes.astype(float)
        N = n.sum()
        textbook = (N**2 * (2 * N + 3) - np.sum(n**2 * (2 * n + 3))) / 72.0
        assert np.isclose(r.variance, textbook, rtol=1e-12), (r.variance, textbook)

    print("OK  without ties the variance equals the textbook form (100 trials)")


def test_alternatives_are_complementary():
    increasing = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    up = jonckheere_terpstra(increasing, alternative="increasing")
    down = jonckheere_terpstra(increasing, alternative="decreasing")
    assert up.pvalue < 0.01 and down.pvalue > 0.99, (up.pvalue, down.pvalue)
    assert np.isclose(up.pvalue + down.pvalue, 1.0, atol=1e-12)

    # Reversing the group order should mirror the result
    decreasing = [[7, 8, 9], [4, 5, 6], [1, 2, 3]]
    mirrored = jonckheere_terpstra(decreasing, alternative="decreasing")
    assert mirrored.pvalue < 0.01, mirrored.pvalue
    assert np.isclose(mirrored.pvalue, up.pvalue, atol=1e-12)

    print("OK  the two alternatives sum to 1 and reversing the order mirrors the result")


if __name__ == "__main__":
    test_statistic_matches_brute_force()
    test_hand_worked_examples()
    test_degenerate_sample_raises()
    test_matches_mann_whitney_for_two_groups()
    test_variance_matches_scipy_for_two_groups()
    test_moments_match_permutation_distribution()
    test_variance_reduces_without_ties()
    test_alternatives_are_complementary()
    print("\nall unit tests passed")
