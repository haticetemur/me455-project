"""
Material models (see docs/material_data.md). SI units, T in kelvin.
For each model: rho, cp_eff(T), k(T) and the enthalpy table h(T).
"""
import numpy as np
from math import erf, sqrt

C2K = 273.15
_erf = np.vectorize(erf)

def _line(p1, p2):
    """Straight line v = a + b*T[K] through (T1[°C], v1) and (T2[°C], v2)."""
    (T1, v1), (T2, v2) = p1, p2
    b = (v2 - v1) / (T2 - T1)
    return lambda T: v1 + b * (T - (T1 + C2K))

import json, os
_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "materials.json")
with open(_DATA_FILE, encoding="utf-8") as _f:
    DATA = {k: v for k, v in json.load(_f).items() if not k.startswith("_")}

class Material:
    def __init__(self, name, model="M3", Ttr_shift=0.0, Tm=None, Tw=None, Te=None, k_scale=1.0):
        d = dict(DATA[name])
        if Tm is not None: d["Tm"] = Tm
        if Tw is not None: d["Tw"] = Tw
        if Te is not None: d["Te"] = Te
        self.name, self.model = name, model
        self.rho = d["rho"]
        self.T_melt, self.T_w, self.T_eject = d["Tm"] + C2K, d["Tw"] + C2K, d["Te"] + C2K
        self.Ttr = d["Ttr"] + C2K + Ttr_shift
        self.width, self.kind, self.dH = d["width"], d["kind"], d["dH"]
        self._cps, self._cpl = _line(*d["cps"]), _line(*d["cpl"])
        ks, kl = _line(*d["ks"]), _line(*d["kl"])
        self._ks = lambda T: k_scale * ks(T)
        self._kl = lambda T: k_scale * kl(T)

        # constant values: integral mean over [T_w, T_melt]
        Tg = np.linspace(self.T_w, self.T_melt, 20001)
        L = self.T_melt - self.T_w
        self.cp_bar = np.trapezoid(self._cp_var(Tg), Tg) / L
        self.k_bar  = np.trapezoid(self._k_var(Tg),  Tg) / L
        self.cp_eq  = self.cp_bar + self.dH / L          # for M0'

        # enthalpy table h(T), T_ref = 250 K
        self.T_tab = np.arange(250.0, self.T_melt + 30.0, 0.01)
        self.h_tab = self._build_h(self.T_tab)

    # --- helpers ----------------------------------------------------
    def X(self, T):
        """Relative crystallinity (iPP). 0 in the melt, 1 in the solid."""
        return 0.5 * (1 - _erf((T - self.Ttr) / (self.width * sqrt(2))))

    def w(self, T):
        """Melt weight: 1 - X(T) for iPP, tanh step for PC."""
        if self.kind == "X":
            return 1 - self.X(T)
        return 0.5 * (1 + np.tanh((T - self.Ttr) / self.width))

    def _cp_var(self, T):
        w = self.w(T); return (1 - w) * self._cps(T) + w * self._cpl(T)

    def _k_var(self, T):
        w = self.w(T); return (1 - w) * self._ks(T) + w * self._kl(T)

    # --- properties by model -------------------------------------------
    def k(self, T):
        T = np.asarray(T, float)
        return self._k_var(T) if self.model in ("M2", "M3") else np.full_like(T, self.k_bar)

    def cp_eff(self, T):
        T = np.asarray(T, float)
        if self.model == "M1":  return np.full_like(T, self.cp_bar)
        if self.model == "M0p": return np.full_like(T, self.cp_eq)
        cp = self._cp_var(T)
        if self.model == "M3" and self.dH > 0:
            g = np.exp(-(T - self.Ttr)**2 / (2 * self.width**2)) / (self.width * sqrt(2*np.pi))
            cp = cp + self.dH * g                       # dH |dX/dT|
        return cp

    def _build_h(self, T):
        """h(T) = ∫ c_p dT  (+ dH (1 - X) in M3). The latent heat term is analytical."""
        if self.model == "M1":  return self.cp_bar * (T - T[0])
        if self.model == "M0p": return self.cp_eq * (T - T[0])
        cp = self._cp_var(T)
        h = np.concatenate([[0.0], np.cumsum(0.5 * (cp[1:] + cp[:-1]) * np.diff(T))])
        if self.model == "M3" and self.dH > 0:
            h = h + self.dH * (1 - self.X(T))
        return h

    def h_of_T(self, T):  return np.interp(T, self.T_tab, self.h_tab)
    def T_of_h(self, h):  return np.interp(h, self.h_tab, self.T_tab)

    def alpha_max(self):
        Tg = np.linspace(self.T_w, self.T_melt, 2001)
        if self.model in ("M1", "M0p"):
            return self.k_bar / (self.rho * self.cp_eff(Tg)[0])
        return np.max(self._k_var(Tg) / (self.rho * self._cp_var(Tg)))  # largest alpha outside the peak
