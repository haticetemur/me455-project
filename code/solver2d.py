"""
2D explicit enthalpy method, cell-centred finite volumes, uniform square grid (dx = dy = d).
Geometry: plate with a rib (T-junction); x = 0 rib centre (symmetry), x = L plate continues (adiabatic).
  plate:   0 <= x <= L,       0 <= y <= s
  rib:     0 <= x <= b/2,     s <= y <= s + h_r
Every non-polymer neighbour is mold steel (T = T_w, wall (A)), d/2 from the cell centre.
"""
import numpy as np

def make_geometry(s=2e-3, b=1.2e-3, h_r=6e-3, L=10e-3, d=5e-5):
    nx = int(round(L / d)); ny = int(round((s + (h_r if b > 0 else 0)) / d))
    xc = (np.arange(nx) + 0.5) * d; yc = (np.arange(ny) + 0.5) * d
    X, Y = np.meshgrid(xc, yc, indexing="xy")          # shape (ny, nx)
    mask = (Y <= s) | ((X <= b / 2) & (Y <= s + h_r))
    return dict(mask=mask, d=d, xc=xc, yc=yc, s=s, b=b, h_r=h_r, L=L)

def solve2d(mat, geo, Fo_d=0.45, t_end=60.0, save_times=(), crit="max"):
    mask, d = geo["mask"], geo["d"]
    ny, nx = mask.shape
    rho, Tw = mat.rho, mat.T_w
    # property tables (avoid calling erf at every step)
    Tt = mat.T_tab
    k_tab = mat.k(Tt)
    k_of = lambda T: np.interp(T, Tt, k_tab)
    dt = Fo_d / 2 * d**2 / mat.alpha_max()              # 2D stability: Fo_d <= 1/4 (interior); wall cells are stricter
    dt *= 2 / 3                                          # extra margin for wall cells (distance d/2)
    T = np.where(mask, mat.T_melt, Tw)
    h = mat.h_of_T(T)

    # neighbour types: 1 = polymer, 0 = mold (Dirichlet), -1 = adiabatic (symmetry / plate continues)
    def nb(shift_axis, direction):
        m = np.roll(mask, -direction, axis=shift_axis).astype(int)
        if shift_axis == 1:   # x direction
            if direction == -1: m[:, 0] = -1                 # x = 0 symmetry
            else:               m[:, -1] = -1                # x = L adiabatic
        else:                 # y direction
            if direction == -1: m[0, :] = 0                  # y = 0 mold
            else:               m[-1, :] = 0                 # top: mold (rib tip)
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
            f_int = kf * (Tn - T) / d                         # polymer-polymer
            f_wall = k * (Tw - T) / (d / 2)                   # polymer-mold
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
