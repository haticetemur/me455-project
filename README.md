# Numerical Simulation of Cooling Behavior and Cycle-Time Optimization in Injection Molding (iPP vs PC)

**ME455 Manufacturing of Polymeric Structures, Fall 2026–27, Final Project (Topic 3.3)**

| | |
|---|---|
| Group number | **[GROUP NUMBER]** |
| Group members | **[FULL NAME 1], [FULL NAME 2], [FULL NAME 3]** |

A transient heat-conduction model of a thermoplastic part cooling inside an injection mold. It computes the temperature field, the ejection time and the cooling rates, and studies how wall thickness, melt temperature, mold temperature, thermal properties and mold–part contact resistance change the cooling time. A semi-crystalline polymer (**isotactic polypropylene, iPP**, with crystallization latent heat) is compared with an amorphous polymer (**polycarbonate, PC**). A 2D extension shows the effect of a rib (T-junction).

---

## 1. Quick start: reproduce one example

```bash
pip install -r requirements.txt        # Python 3.10+; numpy, matplotlib
python code/demo.py                    # iPP vs PC, 2 mm wall, default process conditions
```

Expected output (≈3 s):

```
case                                         t_eject centre [s] t_eject mean [s]
iPP M3, s=2 mm, Tm=230, Tw=40 °C                           8.49             5.95
PC M2, s=2 mm, Tm=300, Tw=90 °C                            7.13             5.64
figure saved: figures/demo_comparison.png
```

More two-case comparisons for the live demonstration:

```bash
python code/demo.py --material iPP --thickness 2 3     # wall thickness: 8.49 s -> 19.11 s (t ∝ s²)
python code/demo.py --material iPP --Tw 20 40 60       # mold temperature
python code/demo.py --material iPP --model M1 M3       # constant properties vs full model (latent heat)
python code/demo.py --material PC --hc 1000            # contact resistance instead of isothermal wall
python code/demo.py --interactive                      # sliders: thickness, ΔT_melt, ΔT_w
```

---

## 2. Physical model

**Geometry.** Symmetric flat plate of thickness *s = 2H* (default 2 mm), length and width ≫ *s*: heat flows only through the thickness (1D), half-plate 0 ≤ *x* ≤ *H* solved. `solver2d.py` adds a 2D rib/T-junction.

**Governing equation** (energy balance, reduced from the general form in Bird–Stewart–Lightfoot, Sec. 11.2, with no flow and no pressure work; Fourier's law, Incropera Sec. 2.1–2.3):

$$\rho\,c_{p,\mathrm{eff}}(T)\,\frac{\partial T}{\partial t}=\frac{\partial}{\partial x}\left[k(T)\,\frac{\partial T}{\partial x}\right],\qquad c_{p,\mathrm{eff}}=c_p(T)+\Delta H_c\left|\frac{dX}{dT}\right|$$

Crystallization of iPP is a Gaussian peak in *dX/dT* centred at *T_c* = 115 °C (cooling scan), so the latent heat ΔH_c = 0.45 × 207 J/g is carried by an effective heat capacity. PC has no latent heat, only a smooth *c_p* step at *T_g* = 147 °C.

**Initial and boundary conditions**

| | |
|---|---|
| Initial | *T(x,0) = T_melt* (instant fill) |
| Mid-plane *x = 0* | symmetry, ∂T/∂x = 0 |
| Mold wall *x = H*, case (A) — baseline | isothermal, *T = T_w* |
| Mold wall *x = H*, case (B) — sensitivity | contact resistance, −k ∂T/∂x = h_c (T − T_w), h_c ≈ 1000 W/m²K |

**Ejection criterion.** Centre temperature ≤ *T_eject* (main); thickness-averaged temperature also reported; for iPP the centre must also be fully crystallized (X ≥ 0.99). In 2D: the hottest point of the part.

**Dimensionless groups.** Fo = αt/H² (t ∝ H²/α); Bi = h_c H/k ≈ 5 for h_c = 1000 W/m²K, H = 1 mm (so contact resistance matters); Stefan number Ste = c_p(T_melt − T_w)/ΔH_c ≈ 4.8 for iPP.

**Model hierarchy** (to separate the effects)

| Model | Properties | Purpose |
|---|---|---|
| M0 | constant, analytical Fourier series | reference (Incropera Sec. 5.5) |
| M0′ | constant, latent heat smeared into *c_p* | common shortcut |
| M1 | constant (integral mean over [T_w, T_melt]), numerical | code verification |
| M2 | *c_p(T)*, *k(T)* | effect of T-dependence |
| M3 | M2 + crystallization latent heat (iPP) | full model |

### Assumptions
1. Instant filling; cooling starts at *t* = 0 with uniform melt temperature.
2. No melt flow during cooling (conduction only); by mass balance density is constant.
3. Pressure effects on properties neglected (properties at ~1 bar).
4. Constant density (mean of solid and melt), temperature-dependent *c_p* and *k*.
5. Crystallization depends on temperature only (rate-independent, fixed *T_c* and final crystallinity).
6. Constant mold wall temperature (steel mold, cooled); contact conductance constant in case (B).

### Limitations
No crystallization kinetics (cooling rates in the part are 40–1000× the DSC rate; studied by shifting *T_c*), no pvT/packing, no filling or shear heating, no cyclic mold temperature, constant *h_c*, literature property data (≈ ±10 % uncertainty → ≈ ±10 % in *t_eject*).

### Numerical method
Conservative finite-volume/finite-difference discretization, harmonic-mean conductivity at faces, half cells at boundaries, **explicit time stepping of the enthalpy form** (ρ ∂h/∂t = ∇·(k∇T), *T = T(h)* by table lookup) so the narrow crystallization peak cannot be skipped and energy is conserved exactly. Stability: Fo_Δ = αΔt/Δx² = 0.45 ≤ ½ (1D), ≤ ¼ in 2D (Incropera Sec. 5.10).

---

## 3. Verification (all reproducible with the scripts below)

| Test | Result |
|---|---|
| M1 vs analytical M0 | difference < 0.03 % |
| Grid convergence | observed order 2.00 (M1), ≈ 1.7 (M3) |
| Time-step independence | 0.02 % |
| Global energy balance | relative error ~10⁻¹⁵ |
| Stability limit | Fo_Δ = 0.55 diverges, 0.45 stable |
| BC (B) vs analytical Robin series, Bi = 5 | −0.003 %; ζ₁ = 1.3138 (Incropera Table 5.1) |
| 2D without rib vs 1D | ≤ 0.13 % |

## 4. Main results (s = 2 mm)

| | M1 | M2 | M3 (full) |
|---|---|---|---|
| iPP, *t_eject* centre | 6.80 s | 6.43 s | **8.49 s** |
| PC, *t_eject* centre | 7.10 s | **7.13 s** | – |

- Latent heat lengthens iPP cooling by **+32 %**; with constant properties iPP looks faster than PC, with the full model it is 19 % slower.
- Sensitivity: thickness *t ∝ s²* (2 → 1.5 mm: −44 %); contact resistance h_c = 1000 W/m²K: +44 %; *k* ±10 %: ∓10 %; *T_w* −10 °C: −9 %; *T_melt* −15 °C: −4 to −5 %.
- Optimization within process windows: cycle time −18 % (iPP), −10 % (PC); with a 1.5 mm wall −41 % / −36 %.
- 2D rib: rib/wall ratio 0.6 → +15 % (iPP), +14 % (PC); ratio 1.0 → +50 % / +46 %; the junction is the hot spot.
- Qualitative implications (skin–core morphology, residual stress, shrinkage, warpage) are discussed separately in `docs/faz8_niteliksel_yorum.md`, labelled [S] computed vs [Y] interpretation.

---

## 5. Repository contents

```
code/
  materials.py          material models, cp(T), k(T), enthalpy tables (reads data/materials.json)
  solver.py             1D explicit enthalpy solver, BC (A) and (B)
  solver2d.py           2D rib/T-junction solver
  plotstyle.py          common figure style
  demo.py               live demonstration (CLI and --interactive)
  step1_m0_m1.py        T1: analytical M0 vs numerical M1
  step2_convergence.py  T2, T3: grid and time-step convergence
  step3_enthalpy_tests.py  T4, T5: energy balance, cp_eff vs enthalpy, M3 grid convergence
  step4_stability_bcB.py   T6, T7: stability limit, contact resistance vs analytical
  step5_baseline.py     baseline runs, figures F1–F4
  step6_sweeps.py       parametric sweeps, figures F5–F6
  step7_optimization.py process-window optimization, figures F7–F8
  step9a_verify2d.py    T8: 2D vs 1D
  step9b_rib.py         2D rib study, figures F9–F10 (`conv` mode takes ~3 min)
data/materials.json     editable material property data (iPP, PC)
results/                CSV outputs (baseline, sweeps, optimization grid, 2D rib)
figures/                all figures (PNG, 300 dpi)
docs/                   project summary, material data notes, qualitative discussion, source-check list (Turkish)
```

Run any study from the repository root, e.g. `python code/step5_baseline.py`; outputs are written to `results/` and `figures/`.

## 6. Main references
- F. P. Incropera, D. P. DeWitt et al., *Fundamentals of Heat and Mass Transfer* (Ch. 2, 5).
- R. B. Bird, W. E. Stewart, E. N. Lightfoot, *Transport Phenomena*, 2nd ed. (Ch. 3, 11).
- Z. Tadmor, C. G. Gogos, *Principles of Polymer Processing*, 2nd ed.
- T. A. Osswald, *Understanding Polymer Processing* (injection molding).
- R. A. Malloy, *Plastic Part Design for Injection Molding* (rib design).
- J. M. Mercado-Colmenero et al., Int. J. Adv. Manuf. Technol. (2018), cycle-time calculation.
- B. B. Kanbur et al., Int. J. Adv. Manuf. Technol. 106 (2020) 3253–3271, conformal cooling review.
- Applied Thermal Engineering 238 (2024) 121988 (polymer–steel contact resistance).
- S. V. Patankar, *Numerical Heat Transfer and Fluid Flow* (1980).
