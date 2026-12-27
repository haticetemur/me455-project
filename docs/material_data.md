# Material data (iPP and PC)

All values are typical literature values for general-purpose grades. They are stored in `data/materials.json`. Temperatures in the linear fits are in kelvin.

## Process conditions
| | iPP | PC |
|---|---|---|
| Melt temperature T_melt | 230 °C | 300 °C |
| Mold wall temperature T_w | 40 °C | 90 °C |
| Ejection temperature T_eject | 90 °C | 130 °C |
| Density ρ (constant, mean of solid and melt) | 830 kg/m³ | 1130 kg/m³ |

## Transition
| | iPP | PC |
|---|---|---|
| Transition | crystallization, T_c = 115 °C (cooling scan) | glass transition, T_g = 147 °C |
| Melt weight w(T) | 1 − X(T), X = ½[1 − erf((T − T_c)/(σ√2))], σ = 3.4 K | ½[1 + tanh((T − T_g)/ΔT)], ΔT = 3 K |
| Latent heat ΔH_c | 0.45 × 207 J/g ≈ 9.3×10⁴ J/kg | 0 |

## Heat capacity and conductivity (straight lines between two points)
| | iPP points | PC points |
|---|---|---|
| c_p solid [J/kg·K] | 1900 (40 °C), 2300 (115 °C) | 1400 (90 °C), 1550 (147 °C) |
| c_p melt [J/kg·K] | 2550 (115 °C), 2800 (230 °C) | 1800 (147 °C), 2000 (300 °C) |
| k solid [W/m·K] | 0.22 (40 °C), 0.21 (115 °C) | 0.21 (90 °C), 0.22 (147 °C) |
| k melt [W/m·K] | 0.18 (115 °C), 0.17 (230 °C) | 0.22 (147 °C), 0.22 (300 °C) |

Between solid and melt the property is c = (1 − w) c_solid + w c_melt.

## Constant values for M0 and M1
Integral mean over [T_w, T_melt], without latent heat.

| | iPP | PC |
|---|---|---|
| mean c_p | 2448 J/kg·K | 1785 J/kg·K |
| mean k | 0.191 W/m·K | 0.219 W/m·K |
| α = k/(ρ c_p) | 9.39×10⁻⁸ m²/s | 1.08×10⁻⁷ m²/s |
| M0′: c_p + ΔH_c/(T_melt − T_w) | 2938 J/kg·K (α = 7.83×10⁻⁸ m²/s) | same as M1 |

Uncertainty: about ±10 % for k and c_p; since t_eject ∝ 1/α, this gives about ±10 % in the cooling time.
