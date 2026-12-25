"""
Açık (explicit) entalpi yöntemi, korunumlu sonlu fark (Faz 3).
  rho dh/dt = d/dx( k dT/dx ),  T = T(h)
Duvar: bc="A" -> T_N = T_w ;  bc="B" -> temas direnci h_c
"""
import numpy as np

def harmonic(a, b):
    return 2 * a * b / (a + b)

def solve(mat, H=1.0e-3, N=50, Fo_d=0.45, bc="A", h_c=1000.0,
          method="enthalpy", t_end=None, save_times=()):
    dx = H / N
    rho = mat.rho
    a_max = mat.alpha_max()
    Bi_d = 0.0 if bc == "A" else h_c * dx / np.min(mat.k(np.array([mat.T_w, mat.T_melt])))
    dt = Fo_d * dx**2 / (a_max * (1 + Bi_d))

    T = np.full(N + 1, mat.T_melt)
    if bc == "A":
        T[-1] = mat.T_w
    h = mat.h_of_T(T)
    wgt = np.ones(N + 1); wgt[0] = wgt[-1] = 0.5          # yarım hacimler

    E0 = rho * np.sum(wgt * h) * dx                         # başlangıç enerjisi [J/m2]
    Q_out = 0.0                                             # duvardan çıkan toplam ısı [J/m2]
    t, n = 0.0, 0
    res = dict(dt=dt, dx=dx, t_center=None, t_avg=None, saved={})
    save_times = sorted(save_times)
    Tavg = lambda T: np.sum(wgt * T) * dx / H
    Tc_old, Ta_old = T[0], Tavg(T)

    while True:
        kf = harmonic(mat.k(T[:-1]), mat.k(T[1:]))         # arayüz iletkenlikleri k_{i+1/2}
        F = kf * (T[1:] - T[:-1]) / dx                      # arayüz akıları (+x yönüne değil, i+1 -> i)
        div = np.zeros(N + 1)
        div[1:-1] = (F[1:] - F[:-1]) / dx                   # iç düğümler
        div[0] = 2 * F[0] / dx                              # simetri (yarım hacim)
        if bc == "A":
            q_wall = -F[-1]                                 # N-1 -> N geçen akı = duvardan çıkan
        else:
            q_wall = h_c * (T[-1] - mat.T_w)
            div[-1] = 2 * (-F[-1] - q_wall) / dx            # yarım hacim, temas direnci

        if method == "enthalpy":
            h = h + dt / rho * div
            if bc == "A":
                h[-1] = mat.h_of_T(mat.T_w)
            if h.min() < mat.h_tab[0] or h.max() > mat.h_tab[-1]:
                # tablo dışı: np.interp sessizce sınırda keser ve kararsızlığı GİZLER
                res["blew_up_at_step"] = n + 1
                res["out_of_table"] = True
                T = mat.T_of_h(h)
                break
            T = mat.T_of_h(h)
        else:   # "cpeff": T formunda, cp_eff eski sıcaklıkta (T5 karşılaştırması için)
            T = T + dt / (rho * mat.cp_eff(T)) * div
            if bc == "A":
                T[-1] = mat.T_w
            h = mat.h_of_T(T)

        Q_out += q_wall * dt
        t += dt; n += 1

        Tc, Ta = T[0], Tavg(T)
        if res["t_center"] is None and Tc <= mat.T_eject:
            res["t_center"] = t - dt + dt * (Tc_old - mat.T_eject) / (Tc_old - Tc)
        if res["t_avg"] is None and Ta <= mat.T_eject:
            res["t_avg"] = t - dt + dt * (Ta_old - mat.T_eject) / (Ta_old - Ta)
        Tc_old, Ta_old = Tc, Ta

        while save_times and t >= save_times[0]:
            res["saved"][save_times.pop(0)] = T.copy()

        if not np.all(np.isfinite(T)) or np.max(np.abs(T)) > 1e4:
            res["blew_up_at_step"] = n
            break
        if t_end is not None:
            if t >= t_end: break
        elif res["t_center"] is not None and res["t_avg"] is not None:
            break

    E = rho * np.sum(wgt * h) * dx
    res.update(T=T, t=t, steps=n, E0=E0, E=E, Q_out=Q_out,
               energy_error=(E0 - E - Q_out) / E0)
    return res
