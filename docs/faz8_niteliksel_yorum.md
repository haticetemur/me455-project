# Faz 8: Niteliksel fizik (sayısal sonuçlardan ayrı)

Her başlıkta önce **[S] Dayandığı sayısal sonuç** (modelden hesaplanan), sonra **[Y] Niteliksel yorum** (literatür bilgisi; modelimiz bunu hesaplamıyor) verilmiştir.

## 1. iPP: kristallik ve deri–çekirdek (skin–core) yapısı
- [S] T_c geçişindeki yerel soğuma hızı: orta düzlem 6.4 °C/s, 0.5H 13 °C/s, 0.9H 175 °C/s, duvara çok yakın 10³–10⁴ °C/s (F4). DSC ölçüm hızı 0.17 °C/s.
- [S] Kristalleşme cephesi duvardan içe ilerliyor: 0.9H'de 0.21 s, 0.5H'de 4.1 s, merkezde 7.1 s (F3).
- [Y] Hızlı soğuyan deri bölgesinde çekirdeklenme yoğun, kristallerin büyümeye zamanı az → küçük sferülitler, daha düşük kristallik; çok yüksek hızlarda iPP'nin kararsız "mezomorfik (smektik)" faza geçtiği bilinir. Yavaş soğuyan çekirdekte büyük sferülitler ve daha yüksek kristallik.
- [Y] Gerçek kalıpta dolum sırasındaki kayma (shear) deri bölgesinde yönlenmiş yapılar (shish-kebab) da oluşturur; modelimizde akış olmadığı için bu etki yok.
- Sınırlama: modelde X_∞ her yerde aynı (%45) ve T_c sabit. Faz 6: T_c 115 → 95 °C kayınca t_eject +%14.

## 2. PC: camsı deri ve donmuş yönlenme
- [S] PC'de T_g geçişi: 0.9H'de 0.42 s, 0.5H'de 4.7 s, merkezde 6.0 s. t = 2 s'de merkez–duvar farkı 162 K.
- [Y] Kristalleşme yok; ama deri, çekirdek hâlâ eriyikken saniyenin altında camsılaşır. Dolumdan kalan zincir yönlenmesi deri bölgesinde "donar" → çift kırılım (birefringence), anizotropik özellikler.

## 3. Artık ısıl gerilmeler
- [S] Kalınlık boyunca büyük sıcaklık gradyanları (F2); deri ve çekirdeğin katılaşma anları arasında ~6–7 s fark.
- [Y] Önce katılaşan deri rijit bir kabuk oluşturur; çekirdek sonra soğuyup büzülürken deriyi içe çeker → yüzeyde **basma**, çekirdekte **çekme** gerilmesi (kalınlık boyunca yaklaşık parabolik profil). Büyüklüğü kabaca E·α_th·(T_geçiş − T_w) ile ölçeklenir → düşük T_w (Faz 7'nin "en hızlı" noktası) gerilmeyi artırır. PC için kritik (gerilme çatlaması), bu yüzden PC sıcak kalıpta işlenir.

## 4. Çekme (shrinkage)
- [S] Merkez kriterinde çıkarma anındaki ortalama sıcaklık: iPP 71 °C, PC 116 °C. Yoğunluk farkı (Faz 2a): iPP katı/eriyik %17–20, PC %11–12.
- [Y] iPP'nin hacimsel çekmesi PC'den belirgin şekilde büyük (kristallerin sıkı paketlenmesi). Parça kalıptan çıktıktan sonra oda sıcaklığına soğurken çekmeye devam eder (kalıp sonrası çekme); iPP'de ayrıca ikincil kristalleşme ile günler içinde artar.
- Modelin söyleyebildiği: daha erken (sıcak) çıkarma → kalıp dışında daha fazla çekme; söyleyemediği: çekmenin büyüklüğü (pvT modeli ve ütüleme basıncı gerekir).

## 5. Çarpılma (warpage)
- [S] T_w'de 10 °C fark yerel soğuma süresini %9–12 değiştiriyor (Faz 6); t ∝ s² (F5).
- [Y] İki kalıp yarısı farklı sıcaklıktaysa bir yüz daha hızlı soğur ve farklı kristallik/çekme → parça soğuk tarafa doğru eğilir. Kalınlığın değiştiği yerlerde (kaburga, köşe) kalın bölge çok daha geç soğur → farklı çekme → çarpılma ve çöküntü izleri (sink marks). Simetrik 1D modelimiz bunu hesaplayamaz; isteğe bağlı 2D faz bunun içindir.

## 6. Optimizasyon kararlarının kalite bedeli
| Kaldıraç | Isıl kazanç (S) | Olası kalite bedeli (Y) |
|---|---|---|
| Düşük T_w | iPP −%9 / PC −%9 (−10 °C) | iPP: düşük kristallik, kalıp sonrası çekme; PC: yüksek iç gerilme |
| Düşük T_melt | −%4–5 (−15 °C) | Dolum zorlaşır, kaynak çizgileri, kısa baskı |
| İnce cidar | −%44 (2 → 1.5 mm) | Rijitlik kaybı, dolum basıncı artar |
| İyi temas (yüksek h_c) | +%44 kaybın önlenmesi | Yüksek ütüleme basıncı → kalıptan çıkarma zorlaşabilir |
