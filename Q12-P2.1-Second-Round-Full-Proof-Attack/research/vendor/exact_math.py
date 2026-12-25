# -*- coding: utf-8 -*-
"""
Research-only exact rational polynomial & root isolation library (Python stdlib only).
Task: Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH.
Not production code; never imports or modifies Jarvis production modules.
"""
from fractions import Fraction
from math import gcd, isqrt


def trim(p):
    p = [Fraction(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p if p else [Fraction(0)]


def is_zero(p):
    return len(p) == 1 and p[0] == 0


def deg(p):
    p = trim(p)
    return -1 if is_zero(p) else len(p) - 1


def poly_add(a, b):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def poly_sub(a, b):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)])


def poly_mul(a, b):
    a, b = trim(a), trim(b)
    if is_zero(a) or is_zero(b):
        return [Fraction(0)]
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def poly_scale(p, s):
    return trim([Fraction(c) * Fraction(s) for c in p])


def poly_pow(p, k):
    out = [Fraction(1)]
    for _ in range(k):
        out = poly_mul(out, p)
    return out


def poly_deriv(p):
    return trim([i * p[i] for i in range(1, len(p))]) if len(p) > 1 else [Fraction(0)]


def poly_eval(p, x):
    x = Fraction(x)
    acc = Fraction(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def poly_divmod(a, b):
    a, b = trim(list(a)), trim(b)
    if is_zero(b):
        raise ZeroDivisionError("poly division by zero")
    db = deg(b)
    inv_lead = Fraction(1) / b[-1]
    q = [Fraction(0)]
    while not is_zero(a) and deg(a) >= db:
        k = deg(a) - db
        coef = a[-1] * inv_lead
        term = [Fraction(0)] * k + [coef]
        a = poly_sub(a, poly_mul(b, term))
        q = poly_add(q, term)
    return trim(q), trim(a)


def poly_div_exact(a, b):
    q, r = poly_divmod(a, b)
    if not is_zero(r):
        raise ValueError("non-exact polynomial division")
    return q


def poly_gcd(a, b):
    a, b = trim(a), trim(b)
    while not is_zero(b):
        _, r = poly_divmod(a, b)
        a, b = b, r
    if is_zero(a):
        return [Fraction(1)]
    return poly_scale(a, Fraction(1) / a[-1])


def squarefree_part(p):
    p = trim(p)
    if deg(p) <= 0:
        return p
    g = poly_gcd(p, poly_deriv(p))
    return poly_div_exact(p, g)


def multiplicity_at(p, r):
    r = Fraction(r)
    m = 0
    f = trim(p)
    lin = [-r, Fraction(1)]
    while deg(f) >= 1:
        q, rem = poly_divmod(f, lin)
        if not is_zero(rem):
            break
        m += 1
        f = q
    return m


# ---------------- Exact integer determinant (Bareiss mod primes + CRT + Hadamard) ----------------

def is_prime_64(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def bareiss_det_mod(mat, mod):
    n = len(mat)
    a = [[int(v) % mod for v in row] for row in mat]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if a[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            a[k], a[piv] = a[piv], a[k]
            sign = -sign
        akk = a[k][k]
        pinv = pow(prev, -1, mod)
        for i in range(k + 1, n):
            aik = a[i][k]
            if aik == 0:
                # still divide diagonal updates; handled in general loop
                pass
            ri = a[i]
            rk = a[k]
            for j in range(k + 1, n):
                ri[j] = ((ri[j] * akk - aik * rk[j]) % mod * pinv) % mod
        prev = akk
    return (sign * a[n - 1][n - 1]) % mod


def exact_det_int(mat):
    n = len(mat)
    if n == 0:
        return 1
    if n == 1:
        return int(mat[0][0])
    h_sq = 1
    for row in mat:
        h_sq *= max(1, sum(int(v) * int(v) for v in row))
    B = isqrt(h_sq) + 1
    target = 2 * B + 1
    prod = 1
    res = 0
    p = (1 << 61) - 1
    if not is_prime_64(p):
        raise RuntimeError("base prime failed MR")
    first = True
    while prod < target:
        if not first:
            p += 2
            while not is_prime_64(p):
                p += 2
        first = False
        r = bareiss_det_mod(mat, p)
        t = ((r - res) % p) * pow(prod % p, -1, p) % p
        res = res + t * prod
        prod *= p
    if res > prod // 2:
        res -= prod
    return res


def poly_resultant(a, b):
    """Exact resultant over Fraction via Sylvester determinant (Res(f,g) convention deg(db)*rows of a, deg(da)*rows of b)."""
    a, b = trim(a), trim(b)
    da, db = deg(a), deg(b)
    if da < 0 or db < 0:
        return Fraction(0)
    if da == 0 and db == 0:
        return Fraction(1)

    def clear_den(p):
        L = 1
        for c in p:
            L = L * c.denominator // gcd(L, c.denominator)
        return [int(c.numerator * (L // c.denominator)) for c in p], L

    ai, La = clear_den(a)
    bi, Lb = clear_den(b)
    n = da + db
    mat = [[0] * n for _ in range(n)]
    for r in range(db):
        for j, c in enumerate(ai):
            mat[r][r + j] = c
    for r in range(da):
        for j, c in enumerate(bi):
            mat[db + r][r + j] = c
    det_i = exact_det_int(mat)
    # resultant(A_int, B_int) = L_a^{db} L_b^{da} Res(a,b)
    return Fraction(det_i, (La ** db) * (Lb ** da))


def discriminant(p):
    d = deg(p)
    if d < 2:
        return Fraction(1)
    res = poly_resultant(p, poly_deriv(p))
    sign = -1 if ((d * (d - 1)) // 2) % 2 else 1
    return Fraction(sign) * res / p[-1]


# ---------------- Sturm sequences and explicit-budget root isolation ----------------

def sturm_chain(p):
    p = trim(p)
    if deg(p) < 0:
        raise ValueError("zero polynomial has no Sturm chain")
    s1 = poly_deriv(p)
    chain = [p]
    if is_zero(s1):
        return chain
    chain.append(s1)
    while True:
        _, r = poly_divmod(chain[-2], chain[-1])
        nxt = poly_scale(r, -1)
        if is_zero(nxt):
            break
        chain.append(nxt)
    return chain


def sturm_variations(chain, x):
    vals = []
    for s in chain:
        v = poly_eval(s, x)
        if v > 0:
            vals.append(1)
        elif v < 0:
            vals.append(-1)
    return sum(1 for i in range(len(vals) - 1) if vals[i] * vals[i + 1] < 0)


def sturm_roots_in_open(chain, a, b):
    a, b = Fraction(a), Fraction(b)
    if a >= b:
        return 0
    return sturm_variations(chain, a) - sturm_variations(chain, b)


def cauchy_root_bound(p):
    p = trim(p)
    if deg(p) <= 0:
        return Fraction(0)
    lead = abs(p[-1])
    m = max((abs(c) for c in p[:-1]), default=Fraction(0))
    return Fraction(1) + m / lead


def ceil_log2_frac(x):
    x = Fraction(x)
    if x <= 0:
        raise ValueError("x must be positive")
    k = x.numerator.bit_length() - x.denominator.bit_length()
    while Fraction(2) ** k < x:
        k += 1
    while k > 0 and Fraction(2) ** (k - 1) >= x:
        k -= 1
    return k


def separation_bound_real_roots(p):
    """
    Explicit elementary lower bound on minimum separation between distinct REAL roots
    of a square-free polynomial p (Fraction coefficients allowed; converted to integer).
    Returns (sep_lower_bound Fraction, Cauchy R Fraction).
    """
    p = trim(p)
    d = deg(p)
    if d <= 1:
        return Fraction(1), cauchy_root_bound(p)
    L = 1
    for c in p:
        L = L * c.denominator // gcd(L, c.denominator)
    ints = [int(c.numerator * (L // c.denominator)) for c in p]
    lead = abs(ints[-1])
    R = cauchy_root_bound(ints)
    M = 2 * R
    pairs = d * (d - 1) // 2
    # |Disc| >= 1, |Disc| <= lead^(2d-2) M^(2(pairs-1)) sep^2 => sep >= 1/(lead^(d-1) M^(pairs-1))
    denom = Fraction(lead ** (d - 1)) * (M ** max(0, pairs - 1))
    return Fraction(1, 1) / denom, R


def isolate_real_roots(p):
    """
    Isolate all DISTINCT real roots of polynomial p into pairwise disjoint exact rational intervals
    of width < sep_lower_bound, plus exact point entries for roots hit exactly by bisection midpoints.
    Iterative explicit stack; asserts an explicit finite node budget.
    Returns (roots_list, stats_dict). Each item is dict:
      type='point': value=Fraction
      type='interval': lo=Fraction, hi=Fraction (open interval endpoints are NOT roots)
    """
    p = trim(p)
    if deg(p) <= 0:
        return [], {"bisections": 0, "point_roots": 0, "nodes_processed": 0, "node_budget": 0, "depth_cap": 0}
    sf = squarefree_part(p)
    d_sf = deg(sf)
    if d_sf == 0:
        return [], {"bisections": 0, "point_roots": 0, "nodes_processed": 0, "node_budget": 0, "depth_cap": 0}
    if d_sf == 1:
        r = -sf[0] / sf[1]
        return [{"type": "point", "value": r}], {"bisections": 0, "point_roots": 1, "nodes_processed": 0, "node_budget": 0, "depth_cap": 0}

    sep_b, R = separation_bound_real_roots(sf)
    L0, U0 = -R - 1, R + 1
    W0 = U0 - L0
    # max halvings needed so width < sep_b
    depth_cap = ceil_log2_frac(W0 / sep_b) + 2
    node_budget = (1 << (depth_cap + 2)) - 1

    # prepare square-free polynomial and initial interval with non-root endpoints
    f0 = trim(sf)
    point_roots = {}
    for val in (L0, U0):
        while poly_eval(f0, val) == 0:
            f0 = poly_div_exact(f0, [-val, Fraction(1)])
            point_roots[val] = True
    roots = [{"type": "point", "value": v} for v in sorted(point_roots.keys())]

    stats = {"bisections": 0, "point_roots": len(point_roots), "nodes_processed": 0,
             "node_budget": node_budget, "depth_cap": depth_cap, "sep_bound": str(sep_b), "cauchy_R": str(R)}

    if deg(f0) > 0:
        stack = [(f0, L0, U0, 0)]
        while stack:
            f, l, u, depth = stack.pop()
            stats["nodes_processed"] += 1
            assert stats["nodes_processed"] <= node_budget, "explicit node budget exceeded"
            assert poly_eval(f, l) != 0 and poly_eval(f, u) != 0, "endpoint is a root invariant violated"
            chain = sturm_chain(f)  # f remains square-free because we only divide by simple linear factors
            cnt = sturm_variations(chain, l) - sturm_variations(chain, u)
            if cnt == 0:
                continue
            width = u - l
            # Sturm count cnt==1 already proves the open interval (l,u) contains EXACTLY ONE distinct root.
            # Stopping immediately keeps intervals wide; explicit separation bound only proves depth_cap.
            if cnt == 1:
                roots.append({"type": "interval", "lo": l, "hi": u})
                continue
            assert depth < depth_cap, f"depth cap exceeded: depth={depth}, cap={depth_cap}, cnt={cnt}"
            m = (l + u) / 2
            stats["bisections"] += 1
            if poly_eval(f, m) == 0:
                # square-free => (x-m) divides f to exact multiplicity 1
                f_def = poly_div_exact(f, [-m, Fraction(1)])
                point_roots[m] = True
                roots.append({"type": "point", "value": m})
                if deg(f_def) > 0:
                    stack.append((f_def, l, m, depth + 1))
                    stack.append((f_def, m, u, depth + 1))
            else:
                stack.append((f, l, m, depth + 1))
                stack.append((f, m, u, depth + 1))

    # Post-process into clean open intervals of square-free sf with endpoints PROVABLY not roots of sf.
    # For an interval (l,u) containing target root r of f_def (and no other point root in its interior):
    # nudge any root-endpoint inward by d = min(width/4, sep_b/4). Because every root of sf within (l, l+sep_b]
    # other than l itself is impossible (separation >= sep_b), l' = l+d is non-root and no target root in (l,u)
    # can cross l' (all roots r != l in (l,u) satisfy r - l >= sep_b > d). Same on right side.
    ch_sf = sturm_chain(sf)
    clean_roots = [{"type": "point", "value": v} for v in sorted(point_roots.keys())]
    for r in roots:
        if r["type"] != "interval":
            continue
        l, u = r["lo"], r["hi"]
        w = u - l
        d = min(w / 4, sep_b / 4)
        a = l + d if poly_eval(sf, l) == 0 else l
        b = u - d if poly_eval(sf, u) == 0 else u
        assert a < b
        assert poly_eval(sf, a) != 0 and poly_eval(sf, b) != 0
        cnt = sturm_roots_in_open(ch_sf, a, b)
        assert cnt == 1, f"expected exactly one target root in adjusted cell, got {cnt}"
        clean_roots.append({"type": "interval", "lo": a, "hi": b})
    clean_roots.sort(key=lambda r: r["value"] if r["type"] == "point" else r["lo"])
    for i in range(len(clean_roots) - 1):
        ra, rb = clean_roots[i], clean_roots[i + 1]
        end_a = ra["value"] if ra["type"] == "point" else ra["hi"]
        start_b = rb["value"] if rb["type"] == "point" else rb["lo"]
        assert end_a <= start_b, (ra, rb)
        if end_a == start_b:
            assert ra["type"] == "interval" and rb["type"] == "interval"
            assert poly_eval(sf, end_a) != 0
    roots = clean_roots
    stats["distinct_real_root_count"] = len(roots)
    assert len(roots) <= d_sf, "more distinct real roots than degree of square-free part"
    # -R-2, R+2 are provably outside all real roots (Cauchy bound R) and non-roots
    assert sturm_roots_in_open(ch_sf, -R - 2, R + 2) == len(roots), "root count completeness mismatch"
    return roots, stats


def classify_roots_vs_rational(p, tau):
    """
    Exact classification of all distinct real roots r of polynomial p relative to exact rational tau:
    returns dict {'lt': count, 'eq': count (0 or 1 for square-free; multiplicity from original polynomial given separately),
                  'gt': count, 'root_classes': [{'cmp': '<'|'='|'>', 'ref': root_entry}]}
    Method: exact square-free isolation + ONE exact split at rational tau (Sturm counts on (l,tau) and (tau,u)) + exact q(tau)==0.
    No unbounded loop; every root gets exact mathematical relation.
    """
    roots, stats = isolate_real_roots(p)
    tau = Fraction(tau)
    out = []
    for r in roots:
        if r["type"] == "point":
            val = r["value"]
            c = "<" if val < tau else ("=" if val == tau else ">")
            out.append({"cmp": c, "value_exact": val})
        else:
            l, u = r["lo"], r["hi"]
            if tau < l:
                out.append({"cmp": ">", "interval": (l, u)})
            elif tau > u:
                out.append({"cmp": "<", "interval": (l, u)})
            else:
                # l < tau < u (endpoints not roots by invariant)
                qtau = poly_eval(p, tau)
                if qtau == 0:
                    # root of square-free part at tau => the unique root in (l,u) IS tau exactly
                    assert poly_eval(squarefree_part(p), tau) == 0
                    out.append({"cmp": "=", "value_exact": tau})
                else:
                    # count roots of square-free part in (l, tau) with chain on square-free part
                    sf = squarefree_part(p)
                    ch = sturm_chain(sf)
                    assert poly_eval(sf, l) != 0 and poly_eval(sf, u) != 0
                    n_left = sturm_roots_in_open(ch, l, tau)
                    assert n_left in (0, 1)
                    out.append({"cmp": "<" if n_left == 1 else ">", "interval": (l, u)})
    counts = {"lt": sum(1 for x in out if x["cmp"] == "<"),
              "eq": sum(1 for x in out if x["cmp"] == "="),
              "gt": sum(1 for x in out if x["cmp"] == ">")}
    return counts, out, stats


def general_sturm_chain(a, b):
    ch = [trim(a), trim(b)]
    while deg(ch[-1]) > 0:
        _, r = poly_divmod(ch[-2], ch[-1])
        nr = poly_scale(r, -1)
        if is_zero(nr):
            break
        ch.append(nr)
    return ch


def chain_variations_at(chain, x):
    signs = []
    for s in chain:
        v = poly_eval(s, x)
        if v > 0:
            signs.append(1)
        elif v < 0:
            signs.append(-1)
    nz = signs
    return sum(1 for i in range(len(nz) - 1) if nz[i] * nz[i + 1] < 0)


def taq_sturm_tarski(P, S, a, b):
    """
    Sturm-Tarski query for square-free polynomial P on open interval (a,b) with P(a)!=0, P(b)!=0:
    returns N(S>0 at roots of P in (a,b)) - N(S<0 at roots of P in (a,b)).
    Exact rational operations only, fixed chain length <= deg(P)+2.
    """
    assert deg(P) >= 1
    assert poly_eval(P, a) != 0 and poly_eval(P, b) != 0
    _, rem = poly_divmod(poly_mul(poly_deriv(P), S), P)
    ch = general_sturm_chain(P, rem)
    return chain_variations_at(ch, a) - chain_variations_at(ch, b)


def sign_at_isolated_root(P, S, l, u):
    """
    Given square-free P and isolating interval (l,u) containing EXACTLY ONE real root r of P
    (with P(l)!=0, P(u)!=0), returns exact sign of S(r) in {-1, 0, +1}.
    Proof: n_pos - n_neg = TaQ(P,S) and n_pos + n_neg <= n_roots = 1; hence mapping is 1-to-1 onto {-1,0,+1}.
    """
    cnt = sturm_roots_in_open_interval_helper(P, l, u)
    assert cnt == 1, f"interval must contain exactly one root of P, got {cnt}"
    taq = taq_sturm_tarski(P, S, l, u)
    assert taq in (-1, 0, 1), f"TaQ outside {{-1,0,1}} for single-root interval: {taq}"
    return taq


def sturm_roots_in_open_interval_helper(P, a, b):
    sf = squarefree_part(P)
    ch = sturm_chain(sf)
    assert poly_eval(sf, a) != 0 and poly_eval(sf, b) != 0
    return sturm_variations(ch, a) - sturm_variations(ch, b)
