# Faz 2: Malzeme verileri özeti (iPP ve PC)

Tüm değerler önerilen literatür değerleridir ve projenin sonunda kontrol edilecek (bkz. kontrol_listesi.md). Doğrusal katsayılarda T kelvin cinsindendir.

## İşlem koşulları
| | iPP | PC |
|---|---|---|
| T_melt | 230 °C = 503.15 K | 300 °C = 573.15 K |
| T_w | 40 °C = 313.15 K | 90 °C = 363.15 K |
| T_eject | 90 °C = 363.15 K | 130 °C = 403.15 K |
| ρ (sabit, katı+eriyik ortalaması) | 830 kg/m³ | 1130 kg/m³ |

## Geçiş
| | iPP | PC |
|---|---|---|
| Geçiş | Kristalleşme, T_c = 115 °C (388.15 K) | Camsı geçiş, T_g = 147 °C (420.15 K) |
| Geçiş fonksiyonu w(T) | 1 − X(T), X = ½[1 − erf((T−T_c)/(σ√2))], σ = 3.4 K | ½[1 + tanh((T−T_g)/ΔT)], ΔT = 3 K |
| Gizli ısı ΔH_c | 0.45 × 207 J/g ≈ 9.3×10⁴ J/kg | 0 |

## Destek noktaları ve doğrusal katsayılar (c_p [J/kg·K], k [W/m·K])
| | iPP noktalar | iPP a + b·T | PC noktalar | PC a + b·T |
|---|---|---|---|---|
| c_p katı | 1900 (40 °C), 2300 (115 °C) | 229.9 + 5.333·T | 1400 (90 °C), 1550 (147 °C) | 444.3 + 2.632·T |
| c_p eriyik | 2550 (115 °C), 2800 (230 °C) | 1706.2 + 2.174·T | 1800 (147 °C), 2000 (300 °C) | 1250.8 + 1.307·T |
| k katı | 0.22 (40 °C), 0.21 (115 °C) | 0.2618 − 1.33×10⁻⁴·T | 0.21 (90 °C), 0.22 (147 °C) | 0.1463 + 1.75×10⁻⁴·T |
| k eriyik | 0.18 (115 °C), 0.17 (230 °C) | 0.2138 − 8.7×10⁻⁵·T | 0.22 (147 °C), 0.22 (300 °C) | 0.22 |

## M0 / M1 sabit değerleri ([T_w, T_melt] aralığında integral ortalama, gizli ısısız)
| | iPP | PC |
|---|---|---|
| c̄_p | 2448 J/kg·K | 1785 J/kg·K |
| k̄ | 0.191 W/m·K | 0.219 W/m·K |
| ᾱ = k̄/(ρ c̄_p) | 9.39×10⁻⁸ m²/s | 1.08×10⁻⁷ m²/s |
| Alternatif (M0′): gizli ısı dahil eşdeğer c_p = c̄_p + ΔH_c/(T_melt − T_w) | 2938 J/kg·K → α = 7.83×10⁻⁸ m²/s | aynı |
