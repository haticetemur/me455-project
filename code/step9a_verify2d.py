"""T8: does 2D without a rib (plate) give the 1D result? (centre = hottest point for a plate)"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import time
from materials import Material
from solver import solve
from solver2d import make_geometry, solve2d
for mat, mdl in (("iPP", "M3"), ("PC", "M2")):
    m = Material(mat, mdl)
    t1 = solve(m, N=100)["t_center"]
    for d in (1e-4, 5e-5):
        geo = make_geometry(b=0.0, L=2e-3, d=d)   # narrow strip, adiabatic x ends -> 1D
        t0 = time.time(); r = solve2d(m, geo)
        print(f"{mat}: d={d*1e6:.0f} um  2D t_eject={r['t_eject']:.3f} s  1D={t1:.3f} s  "
              f"difference={100*(r['t_eject']-t1)/t1:+.2f}%  energy error={r['energy_error']:+.1e}  ({time.time()-t0:.1f} s)")
