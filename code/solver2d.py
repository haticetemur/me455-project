"""
Faz 9: 2D açık entalpi yöntemi, hücre merkezli sonlu hacim, düzgün kare ızgara (Δx = Δy = d).
Geometri: kaburgalı plaka (T-bağlantı), x = 0 kaburga ortası (simetri), x = L plaka devamı (adyabatik).
  plaka:   0 <= x <= L,       0 <= y <= s
  kaburga: 0 <= x <= b/2,     s <= y <= s + h_r
Polimer olmayan her komşu = kalıp çeliği (T = T_w, duvar (A)), hücre merkezinden d/2 uzakta.
"""
import numpy as np

def make_geometry(s=2e-3, b=1.2e-3, h_r=6e-3, L=10e-3, d=5e-5):
    nx = int(round(L / d)); ny = int(round((s + (h_r if b > 0 else 0)) / d))
    xc = (np.arange(nx) + 0.5) * d; yc = (np.arange(ny) + 0.5) * d
    X, Y = np.meshgrid(xc, yc, indexing="xy")          # şekil (ny, nx)
    mask = (Y <= s) | ((X <= b / 2) & (Y <= s + h_r))
    return dict(mask=mask, d=d, xc=xc, yc=yc, s=s, b=b, h_r=h_r, L=L)

def solve2d(mat, geo, Fo_d=0.45, t_end=60.0, save_times=(), crit="max"):
    mask, d = geo["mask"], geo["d"]
    ny, nx = mask.shape
    rho, Tw = mat.rho, mat.T_w
    # hızlı özellik tabloları (her adımda erf çağırmamak için)
    Tt = mat.T_tab
    k_tab = mat.k(Tt)
    k_of = lambda T: np.interp(T, Tt, k_tab)
    dt = Fo_d / 2 * d**2 / mat.alpha_max()              # 2D kararlılık: Fo_Δ <= 1/4 (iç); duvar hücresi daha sıkı
    dt *= 2 / 3                                          # duvar hücresi (d/2 mesafe) için ek pay
    T = np.where(mask, mat.T_melt, Tw)
    h = mat.h_of_T(T)

    # komşu tipleri: 1 = polimer, 0 = kalıp (Dirichlet), -1 = adyabatik (simetri / plaka devamı)
    def nb(shift_axis, direction):
        m = np.roll(mask, -direction, axis=shift_axis).astype(int)
        if shift_axis == 1:   # x yönü
            if direction == -1: m[:, 0] = -1                 # x = 0 simetri
            else:               m[:, -1] = -1                # x = L adyabatik
        else:                 # y yönü
            if direction == -1: m[0, :] = 0                  # y = 0 kalıp
            else:               m[-1, :] = 0                 # en üst: kalıp (kaburga ucu)
        return m
    NB = {(1, -1): nb(1, -1), (1, 1): nb(1, 1), (0, -1): nb(0, -1), (0, 1): nb(0, 1)}

    t, n = 0.0, 0
    out = dict(dt=dt, saved={}, t_eject=None, hot=[])
    save_times = sorted(save_times)
    Tcrit_old = mat.T_melt
    E0 = rho * np.sum(h[mask]) * d * d; Q = 0.0
    while t < t_end:
        k = k_of(T)
        div = np.zeros_like(T); qw = 0.0
        for (ax, dr), m in NB.items():
            Tn = np.roll(T, -dr, axis=ax); kn = np.roll(k, -dr, axis=ax)
            kf = 2 * k * kn / (k + kn)
            f_int = kf * (Tn - T) / d                         # polimer-polimer
            f_wall = k * (Tw - T) / (d / 2)                   # polimer-kalıp
            f = np.where(m == 1, f_int, np.where(m == 0, f_wall, 0.0))
            div += f / d
            qw += -np.sum(f_wall[mask & (m == 0)]) * d
        h = np.where(mask, h + dt / rho * div, h)
        if h[mask].min() < mat.h_tab[0] or h[mask].max() > mat.h_tab[-1]:
            out["blew_up"] = True; break
        T = np.where(mask, mat.T_of_h(h), Tw)
        Q += qw * dt
        t += dt; n += 1
        Tcrit = T[mask].max() if crit == "max" else None
        if out["t_eject"] is None and Tcrit <= mat.T_eject:
            out["t_eject"] = t - dt + dt * (Tcrit_old - mat.T_eject) / (Tcrit_old - Tcrit)
            iy, ix = np.unravel_index(np.argmax(np.where(mask, T, -1)), T.shape)
            out["hot_xy_mm"] = (geo["xc"][ix] * 1e3, geo["yc"][iy] * 1e3)
            if not save_times: break
        Tcrit_old = Tcrit
        while save_times and t >= save_times[0]:
            out["saved"][save_times.pop(0)] = T.copy()
        if out["t_eject"] is not None and not save_times: break
    E = rho * np.sum(h[mask]) * d * d
    out.update(T=T, t=t, steps=n, energy_error=(E0 - E - Q) / E0)
    return out
