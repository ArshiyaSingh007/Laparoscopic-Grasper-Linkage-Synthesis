"""
Freudenstein synthesis of a laparoscopic grasper modelled as a Watt II six-bar.

Stage 1 four-bar O2-A-B-O4 : trigger angle theta  -> rocker angle psi
Stage 2 four-bar O4-C-D-O6 : rocker angle psi     -> jaw angle phi
Overall target: jaw closing angle = 2 x trigger rotation (linear), 0..30 deg -> 0..60 deg.

Convention (loop closure, output link alone on the right-hand side):
    a e^{i th} + b e^{i beta} - d = c e^{i ph}
eliminating beta gives Freudenstein's equation
    K1 cos(ph) - K2 cos(th) + K3 = cos(th - ph)
    K1 = d/a,  K2 = d/c,  K3 = (a^2 - b^2 + c^2 + d^2) / (2 a c)
All angles are measured counter-clockwise from the ground line O2->O4->O6.
"""
import numpy as np

deg, rad = np.degrees, np.radians

# ---------------- design specification ----------------
D_TH = 30.0      # trigger stroke (deg)
D_PSI = 45.0     # intermediate rocker swing (deg), free design choice
D_PHI = 60.0     # jaw closing (deg)
D1, D2 = 40.0, 25.0   # ground link lengths of stage 1 and stage 2 (mm)
MU_MIN = 40.0    # minimum acceptable transmission angle (deg)
ERR_MAX = 0.5    # largest acceptable structural error per stage (deg)


def chebyshev(x0, x1, n=3):
    j = np.arange(1, n + 1)
    return (x0 + x1) / 2 - (x1 - x0) / 2 * np.cos((2 * j - 1) * np.pi / (2 * n))


def freudenstein_solve(th, ph):
    """Solve K1 cos ph - K2 cos th + K3 = cos(th - ph) at three precision points."""
    A = np.column_stack([np.cos(ph), -np.cos(th), np.ones_like(th)])
    rhs = np.cos(th - ph)
    return np.linalg.solve(A, rhs), A, rhs


def lengths_from_K(K, d):
    K1, K2, K3 = K
    a, c = d / K1, d / K2
    b2 = a * a + c * c + d * d - 2 * a * c * K3
    return a, (np.sqrt(b2) if b2 > 0 else np.nan), c


def output_angle(a, b, c, d, th, branch):
    """Closed-form position analysis (Norton's form of Freudenstein)."""
    K1, K2, K3 = d / a, d / c, (a * a - b * b + c * c + d * d) / (2 * a * c)
    A = np.cos(th) - K1 - K2 * np.cos(th) + K3
    B = -2 * np.sin(th)
    C = K1 - (K2 + 1) * np.cos(th) + K3
    disc = B * B - 4 * A * C
    ph = 2 * np.arctan2(-B + branch * np.sqrt(np.clip(disc, 0, None)), 2 * A)
    return ph, disc


def transmission_angle(a, b, c, d, th):
    """Angle between coupler and output link, folded to 0..90 (90 is ideal)."""
    z2 = a * a + d * d - 2 * a * d * np.cos(th)          # |A O4|^2
    mu = deg(np.arccos(np.clip((b * b + c * c - z2) / (2 * b * c), -1, 1)))
    return mu


def grashof(L):
    s, p, q, l = sorted(L)
    return ("Grashof" if s + l < p + q else "non-Grashof" if s + l > p + q else "change-point"), s + l, p + q


def stage(th0, ph0, d, dx, dy):
    """Synthesize one four-bar: input th0..th0+dx -> output ph0..ph0+dy, linear."""
    x = chebyshev(0, dx)
    y = dy / dx * x
    th, ph = rad(th0 + x), rad(ph0 + y)
    K, A, rhs = freudenstein_solve(th, ph)
    a, b, c = lengths_from_K(K, d)
    return dict(th0=th0, ph0=ph0, d=d, x=x, y=y, th=th, ph=ph, K=K, A=A, rhs=rhs, a=a, b=b, c=c)


def evaluate(s, dx, dy, n=301):
    """Check a synthesized stage over the whole input range."""
    a, b, c, d = s["a"], s["b"], s["c"], s["d"]
    if not np.isfinite(b) or min(a, b, c) <= 0:
        return None
    # pick the assembly branch that reproduces the precision points
    for br in (+1, -1):
        ph_pp, disc = output_angle(a, b, c, d, s["th"], br)
        if np.all(disc >= 0) and np.allclose(np.cos(ph_pp - s["ph"]), 1, atol=1e-6):
            break
    else:
        return None
    xs = np.linspace(0, dx, n)
    th = rad(s["th0"] + xs)
    ph, disc = output_angle(a, b, c, d, th, br)
    if np.any(disc < 0):
        return None                                   # cannot assemble somewhere in the stroke
    out = deg(np.unwrap(ph)) - s["ph0"]
    if np.any(np.abs(np.diff(out)) > 2):
        return None                                   # branch jump
    mu = transmission_angle(a, b, c, d, th)
    mu_eff = np.minimum(mu, 180 - mu)
    return dict(branch=br, xs=xs, out=out, err=out - dy / dx * xs, mu=mu, mu_min=mu_eff.min())


def search(d, dx, dy, max_ratio=3.0, max_len_factor=1.75):
    best = None
    for th0 in range(-175, 180, 5):
        for ph0 in range(-175, 180, 5):
            s = stage(th0, ph0, d, dx, dy)
            e = evaluate(s, dx, dy, n=61)
            if e is None:
                continue
            L = [s["a"], s["b"], s["c"], d]
            if max(L) / min(L) > max_ratio or max(L) > max_len_factor * d or e["mu_min"] < MU_MIN:
                continue
            err = np.max(np.abs(e["err"]))
            if err > ERR_MAX:
                continue
            score = (-round(e["mu_min"], 1), err)    # best transmission first, then accuracy
            if best is None or score < best[0]:
                best = (score, th0, ph0)
    return best


def report_stage(name, s, e, dx, dy):
    print(f"\n=== {name} ===")
    print(f"start angles: input {s['th0']} deg, output {s['ph0']} deg, ground d = {s['d']} mm")
    print("precision points (Chebyshev):")
    for xi, yi, t, p in zip(s["x"], s["y"], s["th"], s["ph"]):
        print(f"  dx = {xi:7.3f}  dy = {yi:7.3f}   th = {deg(t):8.3f}  ph = {deg(p):8.3f}")
    print("linear system  [cos ph, -cos th, 1] K = cos(th - ph):")
    for row, r in zip(s["A"], s["rhs"]):
        print("  [" + "  ".join(f"{v:8.5f}" for v in row) + f" ] = {r:8.5f}")
    print("K1, K2, K3 =", "  ".join(f"{k:.5f}" for k in s["K"]))
    print(f"a = {s['a']:.2f} mm  b = {s['b']:.2f} mm  c = {s['c']:.2f} mm  d = {s['d']:.2f} mm")
    g = grashof([s["a"], s["b"], s["c"], s["d"]])
    print(f"Grashof check: s+l = {g[1]:.2f}, p+q = {g[2]:.2f} -> {g[0]}")
    print(f"branch {e['branch']:+d}; max structural error {np.max(np.abs(e['err'])):.3f} deg; "
          f"transmission angle {e['mu'].min():.1f}..{e['mu'].max():.1f} deg")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--search", action="store_true", help="grid-search the start angles")
    args = ap.parse_args()

    if args.search:
        print("stage 1 best:", search(D1, D_TH, D_PSI))
        print("stage 2 best:", search(D2, D_PSI, D_PHI))
    else:
        from design import S1, S2   # chosen start angles
        s1 = stage(*S1, D1, D_TH, D_PSI); e1 = evaluate(s1, D_TH, D_PSI)
        s2 = stage(*S2, D2, D_PSI, D_PHI); e2 = evaluate(s2, D_PSI, D_PHI)
        report_stage("Stage 1 (trigger -> rocker)", s1, e1, D_TH, D_PSI)
        report_stage("Stage 2 (rocker -> jaw)", s2, e2, D_PSI, D_PHI)
