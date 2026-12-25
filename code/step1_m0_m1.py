"""
Faz 4, Adım 1: M0 (analitik) ve M1 (sayısal, sabit özellik) karşılaştırması -> Test T1
Tüm birimler SI. Sıcaklıklar kelvin.
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np

C2K = 273.15  # °C -> K

# ---------------------------------------------------------------
# M0: Analitik çözüm (Incropera Bölüm 5.5.1, Fourier serisi)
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
    D = 8 / ((2*n + 1)**2 * np.pi**2)          # ortalama için katsayı
    return np.sum(D * np.exp(-lam**2 * Fo))

def fo_where(theta_fun, theta_target):
    """theta(Fo) = theta_target olan Fo'yu ikiye bölme (bisection) ile bul."""
    lo, hi = 1e-6, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if theta_fun(mid) > theta_target:   # henüz yeterince soğumadı
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def t_eject_M0(H, alpha, T_melt, T_w, T_eject, criterion="center"):
    theta_e = (T_eject - T_w) / (T_melt - T_w)
    f = theta_center_series if criterion == "center" else theta_avg_series
    return fo_where(f, theta_e) * H**2 / alpha

def t_eject_M0_oneterm(H, alpha, T_melt, T_w, T_eject, criterion="center"):
    """Klasik formül (tek terim), s = 2H. Mercado-Colmenero 2018 Eq. 17 = 'center'."""
    s = 2 * H
    coef = 4/np.pi if criterion == "center" else 8/np.pi**2
    return s**2 / (np.pi**2 * alpha) * np.log(coef * (T_melt - T_w) / (T_eject - T_w))

# ---------------------------------------------------------------
# M1: Açık sonlu fark, sabit özellik, duvar (A): T_N = T_w
#   iç düğüm:   T_i^{n+1} = T_i + Fo_d (T_{i+1} - 2T_i + T_{i-1})
#   simetri:    T_0^{n+1} = T_0 + 2 Fo_d (T_1 - T_0)      (yarım hacim)
# ---------------------------------------------------------------
def solve_M1(H, alpha, T_melt, T_w, T_eject, N=50, Fo_d=0.45):
    dx = H / N
    dt = Fo_d * dx**2 / alpha
    T = np.full(N + 1, T_melt)       # başlangıç koşulu
    T[-1] = T_w                      # duvar (A)
    w = np.ones(N + 1); w[0] = w[-1] = 0.5   # ortalama için trapez ağırlıkları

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
        # iki adım arasında lineer interpolasyon ile t_eject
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
    H = 1.0e-3   # yarı kalınlık [m] -> s = 2 mm
    mats = {     # malzeme_verileri.md, M1 sabitleri
        "iPP": dict(rho=830,  cp=2448, k=0.1908, Tm=230, Tw=40, Te=90),
        "PC":  dict(rho=1130, cp=1785, k=0.2186, Tm=300, Tw=90, Te=130),
    }
    print(f"{'':4s} {'kriter':7s} {'M0 seri [s]':>12s} {'M0 1-terim [s]':>15s} {'M1 FDM [s]':>11s} {'fark M1-M0':>11s}")
    for name, m in mats.items():
        alpha = m["k"] / (m["rho"] * m["cp"])
        Tm, Tw, Te = m["Tm"] + C2K, m["Tw"] + C2K, m["Te"] + C2K
        tc_fd, ta_fd, dt = solve_M1(H, alpha, Tm, Tw, Te)
        for crit, t_fd in (("merkez", tc_fd), ("ort", ta_fd)):
            key = "center" if crit == "merkez" else "avg"
            t0 = t_eject_M0(H, alpha, Tm, Tw, Te, key)
            t1 = t_eject_M0_oneterm(H, alpha, Tm, Tw, Te, key)
            print(f"{name:4s} {crit:7s} {t0:12.3f} {t1:15.3f} {t_fd:11.3f} {100*(t_fd-t0)/t0:10.3f}%")
        print(f"     alpha = {alpha:.3e} m2/s, dt = {dt:.2e} s, N = 50")
