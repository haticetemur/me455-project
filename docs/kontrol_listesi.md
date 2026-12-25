# Kontrol listesi (projenin sonunda birlikte bakılacak)

Durum: ☐ kontrol edilecek · ✅ proje PDF'lerinden doğrulandı

## A. Ders kitabı atıfları (bölüm / denklem numaraları baskıya göre değişebilir)
- ☐ Incropera, *Fundamentals of Heat and Mass Transfer* (6./7. baskı):
  - Bölüm 2.1 Fourier yasası; Bölüm 2.3 ısı yayınım denklemi (Eq. 2.17?)
  - Tablo 2.2 sınır koşulları: durum 1 (sabit T), durum 2 (akı / yalıtım, simetri), durum 3 (konveksiyon)
  - Bölüm 3.1.4 temas direnci
  - Bölüm 5.2 Biot sayısı (Eq. 5.10?); Bölüm 5.4 Fourier sayısı (Eq. 5.12?)
  - Tablo 5.1: düz plaka, Bi = 5 için ζ₁ ≈ 1.314 (✅ ζ tan ζ = Bi denklemi sayısal çözülerek 1.3138 bulundu; tablo değeriyle karşılaştır)
- ☐ Bird, Stewart & Lightfoot, *Transport Phenomena* (2. baskı): süreklilik denklemi Eq. 3.1-4; sıcaklık cinsinden enerji denklemi Eq. 11.2-5; kabuk enerji dengeleri Bölüm 10. (Enerji denklemindeki $\dot S$ terimini biz ekledik.)
- ☐ Dantzig & Tucker, *Modeling in Materials Processing*: Stefan sayısı ve etkin ısı kapasitesi yöntemi (katılaşma bölümü, bölüm no?)
- ☐ Tadmor & Gogos, *Principles of Polymer Processing* (2. baskı): Bölüm 5 (Erime, Stefan problemi), Bölüm 13 (Kalıplama, soğuma)
- ☐ Osswald ve Menges, *How to Make Injection Molds*: klasik soğuma süresi formülü (merkez için 4/π, ortalama için 8/π² katsayısı). **Osswald PDF'i projede 0 bayt, tekrar yüklenmeli.**
- ☐ van Krevelen, *Properties of Polymers*: c_p (kalorimetrik özellikler bölümü), k, yoğunluk
- ☐ Mark (ed.), *Physical Properties of Polymers Handbook*: yoğunluk

## B. Yüklenen makalelerden alınanlar
- ✅ Mercado-Colmenero ve ark. 2018: 1D ısı denklemi (Eq. 13), plaka soğuma süresi (Eq. 14, 17; Eq. 17 = merkez formülü, ln içinde 4/π), "soğuma çevrimin %70'inden fazlası"
- ✅ Applied Thermal Engineering 238 (2024) 121988: c_p sabit alınmış (Bölüm 3.4.2); temas direnci 10⁻³ m²K/W; sabit özelliği hata kaynağı sayıyor
- ✅ Tang ve ark. 2006: ABS için sabit özellikler (Tablo 2)
- ✅ Kanbur ve ark. 2020: gizli ısı i_p içeren enerji dengesi (Eq. 6)

## C. Sayısal değerler ve tahminler
- ☐ Sıkıştırma ısınmasının birkaç K mertebesinde olduğu (A3 gerekçesi), mertebe tahmini
- ☐ Polimer k ≈ 0.2 W/m·K, çelik k ≈ 50 W/m·K
- ☐ iPP: T_m ≈ 160–165 °C (ısıtma), T_c ≈ 110–120 °C (soğuma), T_g ≈ −10 °C
- ☐ PC: T_g ≈ 145–150 °C
- ☐ Ste ≈ 5 kaba tahmini (c_p ~ 2500 J/kg·K, ΔT ~ 200 K, ΔH_c ~ 100 kJ/kg, ~%50 kristallik)
- ✅ Bi ≈ 5 tahmini: T7 ile hesaplandı, h_c = 1000 W/m²K için M1 iPP merkez süresi +%38.7
- ☐ **Faz 2a** işlem sıcaklıkları: iPP T_melt 230 °C, T_w 40 °C, T_eject 90 °C; PC 300 / 90 / 130 °C
- ☐ **Faz 2a** yoğunluklar: iPP katı 900–910, eriyik 730–760; PC katı 1190–1200, eriyik 1050–1070 kg/m³; kullanılan ortalama ρ (iPP ~830, PC ~1130)
- ☐ **Faz 2b** c_p değerleri: iPP katı (40 °C) ≈ 1.9, eriyik (230 °C) ≈ 2.8 kJ/kg·K; PC camsı (90 °C) ≈ 1.4, Tg'de basamak ≈ +0.25, eriyik (300 °C) ≈ 2.0 kJ/kg·K
- ☐ **Faz 2b** kaynak: van Krevelen, *Properties of Polymers*, kalorimetrik özellikler bölümü (Bölüm 5?); Wunderlich ATHAS veri bankası
- ☐ **Faz 2c** k değerleri: iPP katı (40 °C) ≈ 0.22, eriyik (230 °C) ≈ 0.17 W/m·K; PC camsı (90 °C) ≈ 0.21, eriyik (300 °C) ≈ 0.22 W/m·K; ölçüm belirsizliği ~±%10
- ☐ **Faz 2c** kaynak: van Krevelen, *Properties of Polymers*, ısı iletkenliği bölümü (Bölüm 14?); Osswald ısı iletkenliği tablosu/grafikleri
- ☐ **Faz 2d** iPP %100 kristal erime entalpisi ΔH₀ ≈ 207 J/g (Wunderlich; bazı kaynaklar 165–209 J/g)
- ☐ **Faz 2d** kalıplanmış iPP kristallik oranı ≈ %40–50 → ΔH_c ≈ 93 kJ/kg
- ☐ **Faz 2d** iPP DSC kristalleşme tepesi (10 °C/dk soğuma) T_c ≈ 115 °C, yarı yükseklikteki genişlik ≈ 8 K (σ ≈ 3.4 K)
- ☐ **Faz 2d** Nakamura kinetik modeli: Nakamura ve ark., J. Appl. Polym. Sci. 16 (1972) 1077 (sadece sınırlama tartışması için)
- ☐ **Faz 2e** geçiş noktasındaki ek destek değerleri: iPP c_p katı 2300 / eriyik 2550 J/kg·K (115 °C), k katı 0.21 / eriyik 0.18 W/m·K (115 °C); PC c_p 1550 / 1800 J/kg·K (147 °C)
- ☐ **Faz 2e** PC geçiş genişliği ΔT = 3 K (sayısal tercih)
- ☐ **Faz 3** Incropera Bölüm 4.4 (sonlu fark denklemleri, enerji dengesi yöntemi) ve Bölüm 5.10 (geçici rejim sonlu farklar: 5.10.1 açık, 5.10.2 kapalı yöntem); açık yöntem kararlılık koşulu Fo ≤ 1/2 (denklem no?)
- ☐ **Faz 3** Patankar, *Numerical Heat Transfer and Fluid Flow* (1980), Bölüm 4: arayüz iletkenliği için harmonik ortalama
- ☐ **Faz 3b** Incropera Tablo 5.3 (açık/kapalı yöntem düğüm denklemleri ve kararlılık koşulları; konveksiyonlu yüzey düğümü: Fo(1+Bi) ≤ 1/2)
- ☐ **Faz 3b** Thomas algoritması (üç köşegenli sistem) — herhangi bir sayısal yöntemler kitabı, ör. Chapra & Canale, *Numerical Methods for Engineers*, Bölüm 11
- ☐ **Faz 3b** Crank–Nicolson yöntemi ve keskin başlangıç koşulunda salınım (Crank & Nicolson, 1947)
- ☐ **Faz 3c** Entalpi yöntemi kaynakları: Shamsundar & Sparrow, J. Heat Transfer 97 (1975) 333; Voller, Cross & Markatos, Int. J. Numer. Methods Eng. 24 (1987) 271; Dantzig & Tucker, *Modeling in Materials Processing* (entalpi yöntemi bölümü)
- ✅ **Faz 3c** "tepe atlanır, gizli ısı kaybolur" iddiası T5 ile test edildi: etki var ama küçük (gizli ısının %0.1–0.4ü, t_eject üzerinde ≤ 3 ms). Entalpi yöntemi yine de tercih edildi (enerji hatası ~1e-15)
- ☐ **Faz 3d** Incropera Bölüm 5.5.1: düz duvar Fourier serisi çözümü (Eq. 5.39?) ve tek terim yaklaşımı (Eq. 5.40?); M0 formülleri: merkez için 4/π, ortalama için 8/π² katsayıları
- ☐ **Faz 3d** Grid Convergence Index (GCI): Roache, *Verification and Validation in Computational Science and Engineering* (1998) / Celik ve ark., J. Fluids Eng. 130 (2008) 078001
- ☐ **Faz 7** işlem pencereleri: iPP T_melt 200–280 °C, T_w 20–60 °C; PC T_melt 280–320 °C, T_w 80–120 °C (üretici TDS / Osswald tabloları)
- ✅ **Faz 7** "soğuma çevrimin ~%70'i" varsayımı: Mercado-Colmenero 2018 Bölüm 3.5 ("more than 70%"); diğer süreler sabit kabul edildi (varsayım)
- ☐ **Faz 8** iPP mezomorfik (smektik) faz oluşumu için kritik soğuma hızı (~80–100 °C/s mertebesi; Piccarolo/Brucato ve ark. çalışmaları)
- ☐ **Faz 8** deri–çekirdek morfolojisi ve shish-kebab: Tadmor & Gogos (enjeksiyon kalıplama bölümü), Osswald
- ☐ **Faz 8** artık ısıl gerilmenin parabolik profili (yüzey basma, çekirdek çekme): Struik (1978); Baird & Collias, *Polymer Processing: Principles and Design*
- ☐ **Faz 8** tipik doğrusal çekme: PP ~%1–2.5, PC ~%0.5–0.7 (üretici TDS)
- ☐ **Faz 9** kaburga tasarım kuralı b/s ≈ 0.5–0.6: Malloy, *Plastic Part Design for Injection Molding* (kaburga tasarımı bölümü)
- ☐ **Faz 9** 2D açık yöntem kararlılık koşulu Fo_Δ ≤ 1/4 (Incropera Bölüm 5.10 / Tablo 5.3, 2D düğümler); duvar hücresinde ek 2/3 pay (bizim seçimimiz)
