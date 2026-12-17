# 5. Week 9 hattı ve metrikler

## 5.1 Hat adım adım

```
neurons + edges + edgeroi (önbellek)
   │  merkezi popülasyon (45.203 / 45.642)
   ▼
[1] kenarı nöron çiftine topla, kriter uygula (τ5, τ10, τ31, %0,9, %2,6; çapraz kontrol için τ15)
   ▼
[2] kept çiftlerin edgeroi satırlarından: nöron × (yön ∈ {girdi, çıktı}) × kanonik nöropil → sinaps toplamı  (DuckDB)
   ▼
[3] pivot → ham tablo X (satır: nöron, sütun: in_AVLP, out_AVLP, …; 86 / 84 sütun)
   ▼
[4] setler: başlık (τ10'da null olmayan), sabit (5 kriterin hepsinde null olmayan), KC işareti
   ▼
[5] dönüşümler: raw (ham), raw_z (StandardScaler), norm (her yarı / toplamı, sonra birim uzunluk)
   ▼
[6] KMeans(K, n_init=10, seed) → etiketler → metrikler → results.jsonl (her fit bir satır)
```

**Bloklar** (her veri seti için; toplam 2 × 1.160 = 2.320 fit):

| Blok | Ne | Fit sayısı / veri seti |
|---|---|---|
| headline | τ10, 3 tablo × 4 K × 5 seed × KC'li/KC'siz; seed 0'da ek: rastgele bölüm + bootstrap | 120 |
| sweep_fixed | sabit sette 5 kriter × raw/norm × 4 K × 5 seed × KC | 400 |
| sweep_own | her kriter kendi null-olmayan setinde (τ10 hariç) | 320 |
| cross_primary / cross_check | 39 ortak nöropil; %0,9 (birincil), τ10 FAFB / τ15 MaleCNS (kontrol) | 80 + 80 |
| null | derece koruyan rastgele ağ, 5 seed, özellikler yeniden kurulur | 80 |
| rescale | 5 çekiliş, ham satırlar × 2^(σz), seed 0 başlık bölümüyle ARI | 80 |

## 5.2 Metrikler — sezgi ve formül

### ARI (Adjusted Rand Index)
- İki bölümlemeyi karşılaştırır: her nöron **çifti** için "ikisi de aynı kümede mi?" sorusunun iki bölümlemede
  ne kadar aynı cevaplandığı, **şansa göre düzeltilmiş**.
- 1 = birebir aynı; 0 = aynı küme büyüklükleriyle rastgele bölüm kadar; negatif olabilir.
- Neden önemli: Bizim ham bölümleme %87 tek küme. Düzeltilmemiş bir ölçü (Rand index) çoğu çift "aynı kümede"
  olduğu için yüksek çıkardı; ARI bunu düzeltir. **Bu yüzden ARI'yi birincil okuyoruz.**

### NMI (Normalized Mutual Information)
- NMI = I(C; Y) / ortalama(H(C), H(Y)) (aritmetik normalizasyon). 0–1.
- **Şansa göre düzeltilmemiş:** küme sayısı arttıkça rastgele bölümde bile büyür (bizde rastgele NMI_hemilineage
  K=25'te 0,015, K=200'de 0,062; cell_type için 0,07 → 0,41!). Bu yüzden NMI'yi ARI'nin yanında, rastgele değerle
  birlikte okuyoruz (Vinh ve ark. 2010).

### Küme–boyut karşılıklı bilgisi (MI)
- Boyut log10'u 10 eşit frekanslı kutuya böl (her kutuda nöronların %10'u). MI(küme, kutu) plug-in tahmin
  (sayım tablosundan doğrudan). Kutuların entropisine bölünce "boyut belirsizliğinin kümeler tarafından açıklanan
  payı".
- **Yanlılık:** plug-in MI sonlu örneklemde yukarı yanlı (K × 10 hücre). Taban: küme etiketlerini 100 kez karıştırıp
  aynı MI → ~0,001–0,01. Gerçek değer bunun çok üstünde olmalı.
- **Ek betimsel ölçü (raporda (i)):** MI / H(küme) = bölümlemenin **kendi** entropisinin boyutla açıklanan payı.
  Ham bölümleme neredeyse tek küme olduğunda H(küme) küçük; bu ölçü "kümelerin ayırdığı şeyin ne kadarı boyut?"
  sorusunu cevaplar (ham %39, norm %8).

### Rastgele bölüm tabanı
- Bölümlemenin etiketlerini 100 kez permüte et (küme büyüklükleri korunur), ARI/NMI hesapla. "Aynı büyüklük
  dağılımında herhangi bir bölümleme ne verirdi?"

### Bootstrap (hücre tipleri üzerinden)
- 200 kez hücre tiplerini iadeli örnekle (tipsiz nöron = tekil tip), seçilen tiplerin nöronlarında ARI/NMI;
  %2,5–%97,5 yüzdelikleri = %95 aralık.
- Neden tip? Aynı tipin nöronları neredeyse kopya; nöron örneklemek bağımsızlığı abartırdı, aralıklar yapay dar
  çıkardı.

### Seed uyumu
- Seed 0 bölümlemesi ile seed 1–4 arasında ARI'nin ortalaması: optimizasyonun rastlantısallığı ne kadar oynatıyor?
  Yeniden ölçekleme sonucunun karşılaştırma ölçütü.

### Derece koruyan null (Maslov–Sneppen)
- Kenar çiftlerini değiştir: a→b, c→d ⇒ a→d, c→b. Her nöron giriş ve çıkış derecesini korur. Kenar başına 10
  takas.
- `eda_shared.randomiser`: `post_id` dışındaki her sütun satırında kalır → sinaps sayısı ve **nöropil bilgisi
  presinaptik nöronla gider** → her nöron çıktı gücünü ve **çıktı nöropil profilini** korur; partnerleri ve
  **girdi profili** rastgeleleşir.
- Bu yüzden null "girdi profili, derece ve çıktı profilinin ötesinde etiket bilgisi taşıyor mu?" sorusunu test
  eder; **çıktı yapısı için null değildir** (raporda Appendix C).

### Yeniden ölçekleme testi
- s_i = 2^(σ z_i), z_i ~ N(0,1). σ = ayna ikizlerin log2 boyut oranının SD'si: FAFB 0,514 (4.290 tip),
  MaleCNS 0,304 (4.061 tip). Yani bir nöronun boyutunu, aynı nöronun öbür taraftaki kopyası kadar oynatıyoruz.
- Aynı seed ile KMeans, rescale öncesi bölümlemeyle ARI. Normalize tabloda s_i matematiksel olarak iptal olur
  (ARI = 1; FAFB'de küçük sapmalar kayan nokta farklarının k-means++ başlatmasını değiştirmesinden).
- Okuma: ham ARI, **seed uyumunun altındaysa** biyolojik olarak gerçekçi boyut gürültüsü cevabı optimizerin
  rastlantısallığından çok değiştiriyor demektir.

## 5.3 KMeans'in kendisi (Lloyd algoritması)

1. Başlat (k-means++: ilk merkez rastgele, sonrakiler mevcut merkezlere uzaklığın karesiyle orantılı olasılıkla).
2. Atama: her noktayı en yakın merkeze (kare Öklid).
3. Güncelleme: her merkezi kümesinin aritmetik ortalaması yap.
4. Değişim < tol ya da 300 iterasyon → dur. 10 başlatmanın en düşük inertia'lısını döndür.

Her adım J_E'yi artırmaz → yerel minimuma yakınsar, global minimuma değil → yeniden başlatmalar.

## 5.4 Tekrarlanabilirlik
- Seed'ler `src/week9.py` başında sabit; notebook bunları yazdırır.
- Notebook bir başlık bölümlemesini yeniden fit edip kayıtlı etiketlerle **birebir aynı** olduğunu doğrular
  ("identical partition: True").
- Sonuçlar `reports/week9/results.jsonl` (her fit bir satır, run kimliğiyle; koşu yarıda kalırsa kaldığı yerden).
