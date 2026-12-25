# Proje özeti: Enjeksiyon kalıplamada soğuma simülasyonu ve çevrim süresi optimizasyonu (iPP ve PC)

ME455, Konu 3.3. Tüm sayılar modelden hesaplanmıştır, aksi belirtilmedikçe. Kaynak ve değer kontrolleri: kontrol_listesi.md.

## 1. Amaç
Kalıp içindeki plastik parçanın soğumasını sayısal olarak modellemek; kalınlık, eriyik sıcaklığı, kalıp sıcaklığı ve malzeme özelliklerinin soğuma süresine etkisini bulmak; çevrim süresini kısaltan koşulları belirlemek; sonuçların morfoloji ve kaliteye etkisini hesaplanan sonuçlardan ayrı olarak tartışmak.
Malzemeler: yarı-kristal iPP (kristalleşme gizli ısısı var) ve amorf PC (gizli ısı yok).

## 2. Model (Faz 1–3)
- Geometri: simetrik ince plaka, s = 2H = 2 mm, ısı sadece kalınlık yönünde (1D). Faz 9'da 2D kaburga.
- Varsayımlar: anında dolum, akış yok (kütle dengesi → ρ sabit), basınç etkisi ihmal, kalıp duvarı sabit sıcaklıkta.
- Denklem (BSL enerji denkleminden sadeleştirildi): ρ c_p,eff(T) ∂T/∂t = ∂/∂x[k(T) ∂T/∂x], c_p,eff = c_p + ΔH_c |dX/dT|
- Başlangıç: T = T_melt. Sınır: ortada simetri; duvarda (A) T = T_w (ana), (B) temas direnci h_c (duyarlılık).
- Çıkarma: merkez T ≤ T_eject (ana), ortalama T (ek); iPP için X ≥ 0.99.
- Model dizisi: M0 analitik seri, M1 sayısal sabit özellik, M2 c_p(T), k(T), M3 = M2 + gizli ısı, M0′ eşdeğer sabit c_p.
- Sayısal yöntem: korunumlu sonlu fark, harmonik k, açık zaman adımı, entalpi yöntemi, Fo_Δ = 0.45.
- Veriler (Faz 2): iPP 230/40/90 °C, PC 300/90/130 °C (T_melt/T_w/T_eject); iPP ΔH_c = 9.3×10⁴ J/kg, T_c = 115 °C; PC T_g = 147 °C.

## 3. Doğrulama (Faz 4, 9)
| Test | Sonuç |
|---|---|
| M1 vs analitik M0 | fark < %0.03 |
| Izgara yakınsaması | mertebe 2.00 (M1), ~1.7 (M3) |
| Zaman adımı | fark %0.02 |
| Enerji dengesi | hata ~10⁻¹⁵ |
| c_p,eff vs entalpi | c_p,eff gizli ısının %0.1–0.4'ünü kaybediyor; entalpi tam korunumlu |
| Kararlılık | Fo_Δ = 0.55'te patlıyor (gizli tablo kesme hatası bulundu, düzeltildi) |
| Temas direnci vs analitik (Bi = 5) | fark −%0.003; ζ₁ = 1.3138 (Incropera Tablo 5.1) |
| 2D (kaburgasız) vs 1D | fark ≤ %0.13 |

## 4. Ana sonuçlar
### 4.1 Temel durum (Faz 5), merkez t_eject
| | M1 | M2 | M3 | M0′ |
|---|---|---|---|---|
| iPP | 6.80 s | 6.43 s | **8.49 s** | 8.17 s |
| PC | 7.10 s | **7.13 s** | – | – |
- Gizli ısı iPP'nin süresini +2.06 s (+%32) uzatıyor; sıcaklığa bağlı özellikler iPP'de −%5.5, PC'de +%0.4.
- Sıralama tersine dönüyor: sabit özellikle iPP daha hızlı, tam modelle iPP PC'den %19 daha yavaş.
- Merkezde ~115–120 °C'de kristalleşme platosu; kristalleşme cephesi 0.9H'de 0.2 s, merkezde 7.1 s.
- T_c'deki soğuma hızı: merkez 6.4 °C/s, 0.9H 175 °C/s (DSC'nin ~40–1000 katı).

### 4.2 Parametrik taramalar (Faz 6)
| Parametre | Etki (merkez t_eject) |
|---|---|
| Kalınlık | t ∝ s² (üs 2.000); 2 → 1.5 mm: −%44 |
| Temas direnci h_c = 1000 W/m²K | +%44 |
| k ±%10 (veri belirsizliği) | ∓%10 (t ∝ 1/k) |
| T_w −10 °C | −%9 |
| T_melt −15 °C | −%4–5 |
| iPP T_c 115 → 95 °C | +%14; merkez çıkarmada tam kristalleşmemiş (X = 0.93) |

### 4.3 Optimizasyon (Faz 7), çevrim süresi (soğuma çevrimin %70'i varsayımıyla)
| Senaryo | iPP | PC |
|---|---|---|
| Taban | 12.1 s | 10.2 s |
| En iyi işlem (min T_melt, min T_w) | −%18 | −%10 |
| + s = 1.5 mm | −%41 | −%36 |
| Gerçekçi temas (h_c = 1000) | +%31 | +%31 |
- Tasarım (kalınlık) işlem parametrelerinden 2–3 kat güçlü; PC'de süreyi pratikte T_w belirliyor.

### 4.4 2D kaburga (Faz 9)
| b/s | iPP | PC |
|---|---|---|
| 0.6 (tasarım kuralı) | +%15 | +%14 |
| 1.0 | +%50 | +%46 |
- En son soğuyan yer kaburga–plaka bağlantısı → çöküntü izi riski.

## 5. Niteliksel yorumlar (Faz 8, hesaplanmadı)
- iPP: hızlı soğuyan deride küçük sferülit/düşük kristallik (mezomorfik faz olası), çekirdekte büyük sferülit → deri–çekirdek yapısı.
- PC: deri 0.4 s'de camsılaşıp yönlenmeyi donduruyor.
- Artık gerilme: yüzeyde basma, çekirdekte çekme; düşük T_w ile artar.
- Çekme: iPP > PC; erken çıkarma kalıp dışı çekmeyi artırır.
- Çarpılma: kalıp yarıları arası sıcaklık farkı ve kalınlık değişimi; 1D model öngöremez.

## 6. Sınırlamalar
Kristalleşme hızdan bağımsız (T_c sabit, X_∞ sabit); basınç/pvT yok; akış ve kayma ısınması yok; kalıp sıcaklığı sabit (çevrimsel salınım yok); h_c sabit (gerçekte parça çektikçe düşer); malzeme verileri literatür değerleri, ±%10 belirsizlik.

## 7. Dosyalar
code/ (materials.py, solver.py, solver2d.py, step1–step9), results/ (CSV), figures/ (T2, T6, F1–F10), notes/ (malzeme_verileri.md, faz8_niteliksel_yorum.md, kontrol_listesi.md)
