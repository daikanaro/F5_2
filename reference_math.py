"""Reference implementation: Black-Scholes Greeks + position-sizing Monte Carlo.

Used to cross-check the JavaScript in the interactive artifact.
"""
import math
import random
import statistics


# ---------- Black-Scholes ----------

def norm_cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def norm_pdf(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def bs(S, K, T, sigma, r=0.04, q=0.0, kind="call"):
    """Returns dict of price and Greeks. T in years. Theta per calendar day."""
    if T <= 0:
        intrinsic = max(S - K, 0.0) if kind == "call" else max(K - S, 0.0)
        return dict(price=intrinsic, delta=0.0, gamma=0.0, theta=0.0, vega=0.0)
    sqT = math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / (sigma * sqT)
    d2 = d1 - sigma * sqT
    disc_r = math.exp(-r * T)
    disc_q = math.exp(-q * T)
    if kind == "call":
        price = S * disc_q * norm_cdf(d1) - K * disc_r * norm_cdf(d2)
        delta = disc_q * norm_cdf(d1)
        theta_y = (-S * disc_q * norm_pdf(d1) * sigma / (2 * sqT)
                   - r * K * disc_r * norm_cdf(d2) + q * S * disc_q * norm_cdf(d1))
    else:
        price = K * disc_r * norm_cdf(-d2) - S * disc_q * norm_cdf(-d1)
        delta = -disc_q * norm_cdf(-d1)
        theta_y = (-S * disc_q * norm_pdf(d1) * sigma / (2 * sqT)
                   + r * K * disc_r * norm_cdf(-d2) - q * S * disc_q * norm_cdf(-d1))
    gamma = disc_q * norm_pdf(d1) / (S * sigma * sqT)
    vega = S * disc_q * norm_pdf(d1) * sqT / 100.0  # per 1 vol point
    return dict(price=price, delta=delta, gamma=gamma, theta=theta_y / 365.0, vega=vega)


print("=== ATM call, S=100 K=100 IV=20% r=4%, by DTE ===")
for dte in (45, 21, 7, 1):
    g = bs(100, 100, dte / 365, 0.20)
    print(f"{dte:>3} DTE  price={g['price']:.3f} delta={g['delta']:.3f} "
          f"gamma={g['gamma']:.4f} theta/day={g['theta']:.4f} vega={g['vega']:.4f}")

print("\n=== 5% OTM call (K=105), same ===")
for dte in (45, 21, 7, 1):
    g = bs(100, 105, dte / 365, 0.20)
    print(f"{dte:>3} DTE  price={g['price']:.3f} delta={g['delta']:.3f} "
          f"gamma={g['gamma']:.4f} theta/day={g['theta']:.4f} vega={g['vega']:.4f}")

# IV crush example: earnings straddle, IV 60% -> 28% overnight, 7 DTE -> 6 DTE
print("\n=== Earnings straddle S=100, K=100, 7DTE@IV60 -> 6DTE@IV28 ===")
pre = bs(100, 100, 7 / 365, 0.60)["price"] + bs(100, 100, 7 / 365, 0.60, kind="put")["price"]
for move in (0, 2, 4, 6, 8):
    S2 = 100 * (1 + move / 100)
    post = bs(S2, 100, 6 / 365, 0.28)["price"] + bs(S2, 100, 6 / 365, 0.28, kind="put")["price"]
    print(f"move +{move}%  paid={pre:.2f} now={post:.2f} P&L={post - pre:+.2f} ({(post/pre-1)*100:+.0f}%)")


# ---------- Monte Carlo: position sizing ----------

def simulate(p_win, win_mult, loss_mult, risk_frac, n_trades=200, n_paths=4000, seed=7):
    rng = random.Random(seed)
    terminals, halved, doubled, below_start = [], 0, 0, 0
    for _ in range(n_paths):
        eq, peak, hit_half = 1.0, 1.0, False
        for _ in range(n_trades):
            stake = eq * risk_frac
            eq += stake * win_mult if rng.random() < p_win else -stake * loss_mult
            if eq <= 0.5:
                hit_half = True
            peak = max(peak, eq)
        terminals.append(eq)
        halved += hit_half
        doubled += eq >= 2.0
        below_start += eq < 1.0
    med = statistics.median(terminals)
    return med, halved / n_paths, doubled / n_paths, below_start / n_paths


PROFILES = {
    "disciplined spread trader (p=40%, +150%/-55% of risk)": (0.40, 1.5, 0.55),
    "0DTE lottery buyer (p=24%, +300%/-100%)": (0.24, 3.0, 1.0),
    "premium seller (p=85%, +25%/-100%)": (0.85, 0.25, 1.0),
}

for name, (p, w, l) in PROFILES.items():
    ev = p * w - (1 - p) * l
    print(f"\n=== {name}  EV/trade = {ev:+.3f} per unit risked ===")
    print(f"{'risk':>6} {'median terminal':>16} {'P(halved)':>10} {'P(>=2x)':>8} {'P(loss)':>8}")
    for f in (0.01, 0.02, 0.05, 0.10, 0.25):
        med, ph, pd, pl = simulate(p, w, l, f)
        print(f"{f*100:>5.0f}% {med:>15.2f}x {ph:>9.1%} {pd:>7.1%} {pl:>7.1%}")
