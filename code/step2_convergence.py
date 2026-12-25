"""
Faz 4, Adım 2: Test T2 (ızgara yakınsaması) ve T3 (zaman adımı bağımsızlığı)
Referans: M0 analitik seri (hata = |M1 - M0|)
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from step1_m0_m1 import solve_M1, t_eject_M0, C2K

H = 1.0e-3
m = dict(rho=830, cp=2448, k=0.1908, Tm=230, Tw=40, Te=90)   # iPP, M1 sabitleri
alpha = m["k"] / (m["rho"] * m["cp"])
Tm, Tw, Te = m["Tm"] + C2K, m["Tw"] + C2K, m["Te"] + C2K
t_ref = t_eject_M0(H, alpha, Tm, Tw, Te, "center")

print("T2: ızgara yakınsaması (Fo_d = 0.45 sabit)")
print(f"{'N':>5s} {'dx [um]':>8s} {'dt [ms]':>9s} {'t_eject [s]':>12s} {'hata [s]':>10s} {'mertebe p':>10s}")
Ns = [10, 20, 40, 80, 160]
errs = []
for N in Ns:
    tc, _, dt = solve_M1(H, alpha, Tm, Tw, Te, N=N, Fo_d=0.45)
    errs.append(abs(tc - t_ref))
    p = "" if len(errs) == 1 else f"{np.log2(errs[-2]/errs[-1]):10.2f}"
    print(f"{N:5d} {1e6*H/N:8.1f} {1e3*dt:9.3f} {tc:12.5f} {errs[-1]:10.2e} {p:>10s}")
print(f"  M0 referans: {t_ref:.5f} s")

print("\nT3: zaman adımı bağımsızlığı (N = 50)")
print(f"{'Fo_d':>6s} {'dt [ms]':>9s} {'t_eject [s]':>12s} {'hata [s]':>10s}")
for Fo in [0.45, 0.25, 0.10]:
    tc, _, dt = solve_M1(H, alpha, Tm, Tw, Te, N=50, Fo_d=Fo)
    print(f"{Fo:6.2f} {1e3*dt:9.3f} {tc:12.5f} {abs(tc-t_ref):10.2e}")

# log-log grafik
dx = np.array([H/N for N in Ns]) * 1e6
fig, ax = plt.subplots(figsize=(4.5, 3.5), dpi=200)
ax.loglog(dx, errs, "o-", color="#1f4e79", label="M1 hatası (iPP, merkez)")
ax.loglog(dx, errs[0]*(dx/dx[0])**2, "--", color="0.5", label=r"eğim 2: $\mathcal{O}(\Delta x^2)$")
ax.set_xlabel(r"$\Delta x$ [$\mu$m]")
ax.set_ylabel(r"$|t_{eject}^{M1} - t_{eject}^{M0}|$ [s]")
ax.set_title("T2: ızgara yakınsaması")
ax.grid(True, which="both", lw=0.3)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("../figures/T2_grid_convergence.png")
print("\nGrafik: figures/T2_grid_convergence.png")
