# 3. EDA Workstream B — kenar ağırlıkları ve eşikler

EDA planında beş iş kolu vardı (A–E); **B bizimki**: "Kenar ağırlıkları ve eşikler". Tüm proje B'nin bulduklarının
üzerine kurulu. Kaynak: `reports/eda_B.md`, `notebooks/eda_B.ipynb`, figürler `figures/eda/B*`.

Her madde için: **ne ölçtük → ne bulduk → projeye etkisi.**

### B1 — Kenar gücü dağılımı
- Merkezi kenarların sadece %9,1 (FAFB) / %12,0 (MaleCNS)'i ≥ 10 sinaps; %1,8 / %2,9'u ≥ 31.
- Doğrulama: edgeroi toplamı = edges toplamı (54,49 M / 99,98 M), kendine bağlantı yok.
- **Etki:** Bağlantıların çoğu zayıf. Eşik seçimi neredeyse tüm kenarları atar; neyin "gerçek bağlantı" sayılacağı
  ciddi bir karar.

### B2 — Eşik tablosu
- τ = 10'da izole (hiç kenarı kalmayan) merkezi nöron: **%9,7 FAFB, %2,0 MaleCNS**; τ = 31'de %46,5 / %17,6;
  göreli %0,9'da %0,2 / %0,3.
- Medyan girdi/çıktı derecesi 4/5 (FAFB) vs 9/13 (MaleCNS).
- **Etki:** τ = 10 iki grafı da kullanılabilir bırakıyor, ama **aynı mutlak eşik iki veri setinde farklı kesim.**
  τ = 31'de neredeyse yarı nöron boşalıyor → Week 9 belgesi "değişen nöron setleri üzerinde tarama farklı
  popülasyonları karşılaştırır" uyarısını bu yüzden yaptı → sabit set.

### B3 — Mutlak ve göreli eşik
- ≥ 10 sinaps ile ≥ hedef girdisinin %0,9'u, ikisinden birini geçen kenarların **%74 / %68**'inde anlaşmıyor.
- **Etki:** İki kriter birbirinin yerine geçmez; biri birincil seçilmeli. Veri seti içinde τ = 10 (alan standardı),
  veri setleri arasında %0,9 (ölçek farkından bağımsız).

### B4 — Yoğunlaşma
- ≥ 10 sinapslı kenarlar (%9) sinapsların %54'ünü taşıyor (FAFB); %12 → %61 (MaleCNS).
- Schlegel ve ark. %16 / %79 diyor ama onlarınki **tip düzeyinde**; bizimki nöron düzeyinde (daha muhafazakâr).

### B5 — Sol–sağ tutarlılığı (FAFB, aynı beyin) ⭐
- Tip düzeyinde, τ = 10, iki tarafta da olan 78.520 çift: log10 ağırlıkta **R = 0,79**; çiftlerin **%56**'sı
  %30'dan fazla farklı; 66.399 çift sadece bir tarafta.
- Yayınlanan R = 0,97 sadece güçlü kenarlar için.
- **Etki:** Projenin motivasyon cümlesi: aynı beyinde aynı bağlantının iki kopyası bile ağırlıkta çok farklı →
  ağırlık güvenilmez bir özellik.

### B6 — Hayvanlar arası
- 7.325 eşleşen tip, sağ taraf, τ = 10: R = 0,77; ortak çiftlerin %72'si > %30 farklı;
  **medyan log2(MaleCNS / FAFB) = +0,58 (×1,5)** (Scheffer 2025: 1,49).
- **Etki:** Sistematik hat farkı; mutlak sayıları veri setleri arasında doğrudan karşılaştırma. Çapraz kontrol
  eşiği: FAFB τ = 10 ↔ MaleCNS τ = 15 (×1,5).

### B7 — Özelliklerde büyüklük ⭐
- FAFB merkezi, ham sayım özellikleri (o zaman 162 sütun): **PC1 ile log10 toplam sinaps Spearman ρ = 0,86**
  (Pearson 0,42; birkaç dev nöron PC1'i domine ediyor). Satır normalize edilince PC1 ρ = −0,05.
- **Etki:** Projenin ilk ölçümü: ham özellik uzayını nöron boyutu sıralıyor. Ama lock note'ta "gri bölge" dedik:
  hipoteze çok yakın olduğu için hiçbir karar buna dayandırılmadı (önyargı beyanı).

## EDA'dan lock note'a köprü

| EDA bulgusu | Karar |
|---|---|
| B1, B2: çoğu kenar zayıf, τ = 10 iki grafı da kullanılabilir bırakıyor | Varsayılan τ = 10; duyarlılık 5 ve 31 |
| B2: τ = 31 çok nöron boşaltıyor | Week 9'da sabit nöron seti (addendum) |
| B3: mutlak ve göreli farklı | Veri seti içi mutlak, arası göreli (%0,9) |
| B5, B6: ağırlık gürültülü ve hatta göre kayık | Sorunun motivasyonu; yeniden ölçekleme testinin σ'sı ayna ikizlerden |
| B7: boyut ham uzayı sıralıyor | Hipotez; karar gerekçesi değil |

## "Beni ne şaşırttı?"
İki veri seti, yaklaşık aynı sayıda merkezi nöronda (45,6 bin vs 45,2 bin) neredeyse 2 kat sinaps farkı veriyor
(48,7 M vs 24,9 M). Bu, mutlak eşiğin iki veri setinde neden farklı davrandığını açıklıyor.
