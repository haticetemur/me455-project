"""
Faz 4, Adım 4:
  T6: kararlılık testi -> Fo_d = 0.45 (kararlı) ve 0.55 (kararsız), M1 iPP
  T7: (B) temas direnci sınır koşulu
      a) h_c çok büyük -> (A)'ya yakınsamalı
      b) Bi = 5: Incropera Eq. 5.39 genel seri çözümü ile karşılaştırma
         theta = sum C_n exp(-zeta_n^2 Fo) cos(zeta_n xi),
         zeta_n tan(zeta_n) = Bi,  C_n = 4 sin(zeta_n) / (2 zeta_n + sin(2 zeta_n))
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from materials import Material
from solver import solve

H = 1.0e-3
m = Material("iPP", "M1")
alpha = m.k_bar / (m.rho * m.cp_bar)

# ---------------- T6 ----------------
print("T6: kararlılık (M1 iPP, N = 20, t = 2 s)")
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), dpi=200, sharey=False)
for ax, Fo in zip(axes, (0.45, 0.55)):
    r = solve(m, H=H, N=20, Fo_d=Fo, t_end=2.0, method="cpeff")
    re = solve(m, H=H, N=20, Fo_d=Fo, t_end=2.0)
    x = np.linspace(0, H, 21) * 1e3
    T = r["T"] - 273.15
    status = "patladı" if "blew_up_at_step" in r else "kararlı"
    print(f"  Fo_d = {Fo}: T-formu {r['steps']} adım, max|T| = {np.max(np.abs(T)):.3g} °C -> {status}"
          f" | entalpi formu: {'tablo dışına çıktı, durduruldu (adım ' + str(re['blew_up_at_step']) + ')' if re.get('out_of_table') else 'kararlı'}")
    ax.plot(x, np.clip(T,-1e4,1e4) if Fo>0.5 else T, "o-", ms=3, color="#1f4e79" if Fo < 0.5 else "#b22222")
    ax.set_title(rf"$\mathrm{{Fo}}_\Delta = {Fo}$ ({status})", fontsize=10)
    ax.set_xlabel(r"$x$ [mm] (0 = orta, 1 = duvar)")
    ax.grid(lw=0.3)
axes[0].set_ylabel(r"$T$ [°C]")
fig.suptitle("T6: açık yöntemde kararlılık sınırı (iPP, M1, t = 2 s)", fontsize=10)
fig.tight_layout()
fig.savefig("../figures/T6_stability.png")

# ---------------- T7a ----------------
print("\nT7a: h_c büyüdükçe (B) -> (A) (M1 iPP, N = 50)")
rA = solve(m, H=H, N=50)
print(f"  (A) sabit duvar      : t_merkez = {rA['t_center']:.4f} s")
for hc in (1e3, 1e4, 1e5, 1e6):
    r = solve(m, H=H, N=50, bc="B", h_c=hc)
    Bi = hc * H / m.k_bar
    print(f"  (B) h_c = {hc:8.0e}, Bi = {Bi:8.1f}: t_merkez = {r['t_center']:.4f} s "
          f"({100*(r['t_center']-rA['t_center'])/rA['t_center']:+.2f}%)")

# ---------------- T7b ----------------
def zetas(Bi, n):
    z = []
    for j in range(n):
        lo, hi = j*np.pi + 1e-12, j*np.pi + np.pi/2 - 1e-12
        for _ in range(200):
            mid = 0.5*(lo+hi)
            if mid*np.tan(mid) - Bi < 0: lo = mid
            else: hi = mid
        z.append(0.5*(lo+hi))
    return np.array(z)

def theta_center_robin(Fo, Bi, n=200):
    z = zetas(Bi, n)
    C = 4*np.sin(z) / (2*z + np.sin(2*z))
    return np.sum(C*np.exp(-z**2*Fo))

Bi = 5.0
hc = Bi * m.k_bar / H
z1 = zetas(Bi, 1)[0]
print(f"\nT7b: Bi = {Bi} (h_c = {hc:.0f} W/m2K)")
print(f"  zeta_1 (zeta tan zeta = Bi çözümü) = {z1:.4f}   [Incropera Tablo 5.1: 1.3138]")
theta_e = (m.T_eject - m.T_w) / (m.T_melt - m.T_w)
lo, hi = 1e-4, 20.0
for _ in range(200):
    mid = 0.5*(lo+hi)
    if theta_center_robin(mid, Bi) > theta_e: lo = mid
    else: hi = mid
t_an = 0.5*(lo+hi) * H**2 / alpha
for N in (50, 100):
    r = solve(m, H=H, N=N, bc="B", h_c=hc)
    print(f"  N = {N:3d}: FDM t_merkez = {r['t_center']:.4f} s, analitik = {t_an:.4f} s, "
          f"fark = {100*(r['t_center']-t_an)/t_an:+.3f}%, enerji hatası = {r['energy_error']:+.1e}")
print(f"  (A) ile oran: {t_an/rA['t_center']:.3f}  (Faz 1 tahmini (pi/2 / zeta_1)^2 = {(np.pi/2/z1)**2:.3f})")
print("\nGrafik: figures/T6_stability.png")
