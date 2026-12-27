"""
Test T1: M0 (analytical) vs M1 (numerical, constant properties)
All units SI. Temperatures in kelvin.
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np

C2K = 273.15  # °C -> K

# ---------------------------------------------------------------
# M0: analytical solution (Incropera Sec. 5.5.1, Fourier series)
#   theta(xi, Fo) = sum C_n cos(lam_n xi) exp(-lam_n^2 Fo)
#   lam_n = (2n+1) pi / 2 ,  C_n = 4 (-1)^n / ((2n+1) pi)
# ---------------------------------------------------------------
def theta_center_series(Fo, n_terms=200):
    n = np.arange(n_terms)
    lam = (2*n + 1) * np.pi / 2
    C = 4 * (-1)**n / ((2*n + 1) * np.pi)
    return np.sum(C * np.exp(-lam**2 * Fo))

def theta_avg_series(Fo, n_terms=200):
    n = np.arange(n_terms)
    lam = (2*n + 1) * np.pi / 2
    D = 8 / ((2*n + 1)**2 * np.pi**2)          # coefficient for the mean
    return np.sum(D * np.exp(-lam**2 * Fo))

def fo_where(theta_fun, theta_target):
    """Find Fo where theta(Fo) = theta_target by bisection."""
    lo, hi = 1e-6, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if theta_fun(mid) > theta_target:   # not cool enough yet
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def t_eject_M0(H, alpha, T_melt, T_w, T_eject, criterion="center"):
    theta_e = (T_eject - T_w) / (T_melt - T_w)
    f = theta_center_series if criterion == "center" else theta_avg_series
    return fo_where(f, theta_e) * H**2 / alpha

def t_eject_M0_oneterm(H, alpha, T_melt, T_w, T_eject, criterion="center"):
    """Classical one-term formula, s = 2H. Mercado-Colmenero 2018 Eq. 17 = 'center'."""
    s = 2 * H
    coef = 4/np.pi if criterion == "center" else 8/np.pi**2
    return s**2 / (np.pi**2 * alpha) * np.log(coef * (T_melt - T_w) / (T_eject - T_w))

# ---------------------------------------------------------------
# M1: explicit finite differences, constant properties, wall (A): T_N = T_w
#   interior:   T_i^{n+1} = T_i + Fo_d (T_{i+1} - 2T_i + T_{i-1})
#   symmetry:   T_0^{n+1} = T_0 + 2 Fo_d (T_1 - T_0)      (half cell)
# ---------------------------------------------------------------
def solve_M1(H, alpha, T_melt, T_w, T_eject, N=50, Fo_d=0.45):
    dx = H / N
    dt = Fo_d * dx**2 / alpha
    T = np.full(N + 1, T_melt)       # initial condition
    T[-1] = T_w                      # wall (A)
    w = np.ones(N + 1); w[0] = w[-1] = 0.5   # trapezoid weights for the mean

    def Tavg(T): return np.sum(w * T) * dx / H

    t = 0.0
    t_c = t_a = None
    Tc_old, Ta_old = T[0], Tavg(T)
    while t_c is None or t_a is None:
        Tn = T.copy()
        Tn[1:-1] = T[1:-1] + Fo_d * (T[2:] - 2*T[1:-1] + T[:-2])
        Tn[0]    = T[0]    + 2*Fo_d * (T[1] - T[0])
        Tn[-1]   = T_w
        T = Tn; t += dt
        Tc, Ta = T[0], Tavg(T)
        # t_eject by linear interpolation between two steps
        if t_c is None and Tc <= T_eject:
            t_c = t - dt + dt * (Tc_old - T_eject) / (Tc_old - Tc)
        if t_a is None and Ta <= T_eject:
            t_a = t - dt + dt * (Ta_old - T_eject) / (Ta_old - Ta)
        Tc_old, Ta_old = Tc, Ta
    return t_c, t_a, dt

# ---------------------------------------------------------------
# Test T1
# ---------------------------------------------------------------
if __name__ == "__main__":
    H = 1.0e-3   # half thickness [m] -> s = 2 mm
    mats = {     # M1 constants, see docs/material_data.md
        "iPP": dict(rho=830,  cp=2448, k=0.1908, Tm=230, Tw=40, Te=90),
        "PC":  dict(rho=1130, cp=1785, k=0.2186, Tm=300, Tw=90, Te=130),
    }
    print(f"{'':4s} {'criterion':7s} {'M0 seri [s]':>12s} {'M0 1-terim [s]':>15s} {'M1 FDM [s]':>11s} {'M1-M0':>11s}")
    for name, m in mats.items():
        alpha = m["k"] / (m["rho"] * m["cp"])
        Tm, Tw, Te = m["Tm"] + C2K, m["Tw"] + C2K, m["Te"] + C2K
        tc_fd, ta_fd, dt = solve_M1(H, alpha, Tm, Tw, Te)
        for crit, t_fd in (("centre", tc_fd), ("mean", ta_fd)):
            key = "center" if crit == "centre" else "avg"
            t0 = t_eject_M0(H, alpha, Tm, Tw, Te, key)
            t1 = t_eject_M0_oneterm(H, alpha, Tm, Tw, Te, key)
            print(f"{name:4s} {crit:9s} {t0:12.3f} {t1:15.3f} {t_fd:11.3f} {100*(t_fd-t0)/t0:10.3f}%")
        print(f"     alpha = {alpha:.3e} m2/s, dt = {dt:.2e} s, N = 50")
