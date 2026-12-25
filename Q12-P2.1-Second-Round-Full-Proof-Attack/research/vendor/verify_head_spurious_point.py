# -*- coding: utf-8 -*-
"""
Offline exact certificate (NOT production code):
Verifies J(jy) exact factorization J(jy) = (3/2 - jy)*(128*jy^2 + 336*jy + 408)/625,
quadratic factor strictly positive on R (discriminant < 0 and positive leading coeff),
unique real root jy=3/2, and that bare {P_head <= 0} contains the isolated spurious point
P_spur = (0, 111/100, 1/100) which is outside the true head closed domain Omega_HEAD.
"""
import json
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    J = [F(x) for x in ("612/625", "96/625", "-144/625", "-128/625")]
    quad = [F(408, 625), F(336, 625), F(128, 625)]  # 408 + 336 jy + 128 jy^2 over 625
    lin = [F(3, 2), F(-1)]  # (3/2 - jy)
    prod = em.poly_mul(lin, quad)
    factor_exact = em.trim(prod) == em.trim(J)
    disc_quad_num = 336 ** 2 - 4 * 128 * 408  # over 625^2
    # Positive definiteness of quadratic 128 jy^2 + 336 jy + 408: disc < 0 and lead 128 > 0
    quad_posdef = (disc_quad_num < 0) and (128 > 0)

    def G_lower(jy):
        return em.poly_eval(J, jy) ** 2 * (1 - jy * jy)

    cx, cy, cz = F(0), F(9, 10), F(1, 100)
    rx, ry = F(49, 400), F(7, 50)
    p_spur = (F(0), F(111, 100), F(1, 100))
    jy_spur = (p_spur[1] - cy) / ry
    xp2 = (p_spur[0] - cx) ** 2 / rx ** 2
    zp2 = (p_spur[2] - cz) ** 2 / rx ** 2
    P_head_spur = xp2 + zp2 - G_lower(jy_spur)

    # True head domain check at P_spur: jy = 3/2 > 1 => outside [-1,1] (headContains L158 returns false)
    in_box_jy = (F(-1) <= jy_spur <= F(1))
    in_true_omega = in_box_jy and (P_head_spur <= 0)

    # Neighbourhood positivity: at dy small, P_head along axis > 0; exact symbolic leading coefficient of (jy-3/2)^2 in -G:
    Jp = em.poly_deriv(J)
    Jp_at = em.poly_eval(Jp, F(3, 2))
    G_second_over_2 = Jp_at ** 2 * (1 - F(3, 2) ** 2)  # coefficient of (jy-3/2)^2 in G (since J(3/2)=0)
    P_second_over_2 = -G_second_over_2  # positive coefficient in P_head

    out = {
        "kind": "head-bare-zero-set-spurious-point-certificate/v1",
        "J_coeffs_asc": [str(c) for c in J],
        "factorization_J_equals_(3/2-jy)*(128jy^2+336jy+408)/625": factor_exact,
        "quadratic_discriminant_numerator": disc_quad_num,
        "quadratic_strictly_positive_everywhere": quad_posdef,
        "unique_real_root_of_J": "3/2 (exact rational, simple multiplicity 1)",
        "P_spur_exact": [str(v) for v in p_spur],
        "jy_at_P_spur": str(jy_spur),
        "P_head_at_P_spur": str(P_head_spur),
        "P_head_le_0_at_P_spur": P_head_spur <= 0,
        "in_box_jy_minus1_le_le_1_at_P_spur": in_box_jy,
        "in_true_Omega_HEAD_at_P_spur": in_true_omega,
        "axis_neighbourhood_quadratic_coeff_of_P_head": str(P_second_over_2),
        "axis_neighbourhood_locally_strictly_positive_except_at_P_spur": P_second_over_2 > 0,
        "conclusion": "Bare {P_head <= 0} without -1<=jy<=1 contains the exact isolated spurious point (0, 111/100, 1/100) above the head top pole y=26/25=1.04; correct domain is {-1<=jy<=1 and P_head<=0}.",
        "all_ok": factor_exact and quad_posdef and P_head_spur == 0 and not in_true_omega and P_second_over_2 > 0,
    }
    path = os.path.join(ROOT, "research-data", "head-spurious-point-certificate.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"all_ok": out["all_ok"], "P_spur": out["P_spur_exact"], "y_approx": float(p_spur[1])}))


if __name__ == "__main__":
    main()
