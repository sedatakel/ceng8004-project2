# 4. Lock note ve addendum — karar karar

Kaynaklar: `reports/lock_note/lock_note_project2.md` (5 Kasım, gönderildi, değiştirilemez) ve
`reports/lock_note/lock_note_project2_addendum.md` (16 Aralık). Her karar için şablon:
**Karar · Neden · Alternatif ve neden değil · Zayıf nokta · Hoca sorarsa.**

> Genel mantık: araştırma sorusu iki karşılaştırma doğurur — (1) **ham** (büyüklüklü) ile **profil** (büyüklüksüz)
> benzerlik aynı veride ne kadar farklı yapı verir; (2) bu fark **eşiklere, veri setine (dişi/erkek), etiket
> kullanımına** göre nasıl değişir. Her karar bu iki karşılaştırmanın adil olmasını sağlamak için.

---

## A. Lock note kararları

### 1. Eşik (threshold)
- **Karar:** Varsayılan τ = 10 sinaps, mutlak, nöron çiftine nöropiller toplandıktan sonra (D8). Duyarlılık
  taraması beş kriter: mutlak τ = 5, 10, 31 ve göreli f = %0,9, %2,6 (hedefin girdisinin payı; addendum).
  τ altındaki çift "yok" değil **"gözlenmedi"**.
- **Neden:** 10 ve 31 yayınlanmış kalıcılık eşikleri (Schlegel ve ark. 2024: bu eşiklerin üstündeki tip
  bağlantıları hayvanlar arasında > %90 ve %99 korunuyor); 5, FAFB'nin yayınlanan kenar sayımı eşiği. Brif "alanın
  standart eşiklerinde sonuçlar nasıl değişir" diye soruyor.
- **Alternatif:** Tek eşik (taramasız) → brif istiyor, olmaz. Sadece göreli → alan pratiği mutlak; veri seti
  içinde mutlak yorumlanabilir.
- **Zayıf nokta:** Yayınlanan eşikler **tip düzeyinde**; biz nöron düzeyinde uyguluyoruz (daha muhafazakâr).
  τ = 31'de çok nöron boşalıyor (B2).
- **Hoca sorarsa "neden 10?":** "Alanın kalıcılık eşiği; B2'de iki veri setinde de grafı kullanılabilir bırakan
  en yüksek standart değer. Seçimi sonuca göre yapmadık; tarama ile duyarlılığı raporluyoruz."
- **Hoca sorarsa "rehber 1 sinaps diyor, neden 5?":** Biyoloji rehberi §6 duyarlılık için 1 sinaps ve %2,6
  öneriyor; EDA B buna uydu (D11), kümeleme taraması ise 1 yerine 5 kullanıyor. Cevap: "τ = 1 has only 42%
  persistence, so it mostly adds unreliable edges, and FlyWire's own released edge list starts at 5. We kept
  2.6% from the guide as the strict end, and used 5 as the permissive end because it's the lowest threshold the
  data provider itself publishes." Bu gerekçe lock note'ta yazılı değil; Week 11'de açıkça beyan edilmeli.
- **"Gözlenmedi" ne demek?** Eşik altı çift sıfır ağırlıklı bir bağlantı değil, güvenilir biçimde ölçemediğimiz
  bir bağlantı. Profili, eşiği geçen ("kept") kenarlardan kuruyoruz; diğerleri profile hiç girmiyor.

### 2. Popülasyon
- **Karar:** Merkezi beyin (`is_optic == False` ve bölge bilinen). Optik ayrı, asla birleştirilmez.
- **Neden:** Optik nöronların %92'si ≥ 100 üyeli tiplerde; neredeyse özdeş kopyalar kümelemeyi domine eder.
- **Week 9 deviation:** Optik hiç kümelenmedi (etiket kapsamı yok).

### 3. Etiketler
- **Karar:** Özellikler sadece bağlantı. Değerlendirme hedefleri hemilineage (birincil) ve cell_class. GMM tohumu
  hemilineage. cell_type hedef değil (bölmeyi gruplamak ve tipleri eşleştirmek için). Addendum: cell_type de
  raporlanıyor ama sonuç çıkarılmıyor.
- **Neden:** Hemilineage gelişimsel → kümelenen bağlantıdan bağımsız. Hücre tipleri kısmen bağlantıdan tanımlandı
  → döngüsel.
- **Zayıf nokta:** Hemilineage modüllerle birebir örtüşmek zorunda değil; ARI'nin üst sınırı belirsiz. Bu yüzden
  mutlak değil **karşılaştırmalı** okuyoruz (ham vs profil, null'a karşı).

### 4. Eksik değerler ve null profil
- **Karar:** τ'da hiç kept girdisi ve çıktısı olmayan nöron = **null profil**: tabloda kalır, iki özellik
  matrisinden de çıkar, sayılır. Bir yarı boşsa (sadece girdi yok) o yarı sıfır.
- **Neden:** 0/0'ın yönü yok → kosinüs tanımsız. Aynı nöronlar ham hattan da çıkıyor ki iki yöntem **aynı seti**
  görsün (adil karşılaştırma).
- **Sayılar (τ = 10):** null 4.327 (%9,6) FAFB / 901 (%2,0) MaleCNS.
- **İzole nöron** (B2) = hiç kept kenarı kalmayan nöron = null profil.

### 5. Bölge eşitlikleri
- Paylaşılan alfabetik kural; bölge sadece `is_optic` üzerinden giriyor, eşitlikler nadiren optik sınırını
  geçiyor (11 / 8).
- **Not: tek bölge özellik değil.** Kümeleme bölge etiketini (argmax) hiç görmüyor; profil vektörü sinapsların
  her nöropile dağılımını taşıyor (34-33-33 dağılan bir nöron profilde tam olarak 0,34 / 0,33 / 0,33). Argmax
  sadece popülasyon kararında (`is_optic`, Karar 2) kullanılıyor.
- **Zayıf nokta: neredeyse-eşitlikler.** 11 / 8 yalnızca **tam** eşitlikleri sayıyor. Optik payı %51, merkezi payı
  %49 olan bir nöron argmax ile "optik" olur ve kümelemeden tamamen çıkar; sınırdaki görsel projeksiyon nöronları
  (FlyWire'da 8.053) bu bölgede. Yani "kural en fazla 11 nöronu etkiler" argümanı eksik. Popülasyon kararı
  evet/hayır olmak zorunda, ama eşik tartışmalı.
- **Week 11 kontrolü (yapıldı, 17 Aralık; `src/optic_share.py`, `reports/week11/`).** Optik payı = optik
  nöropillerdeki girdi + çıktı / tüm beyin nöropilleri (bölge kuralıyla aynı sayım).

  | | FAFB | MaleCNS |
  |---|---|---|
  | Tam eşitlik, optik sınırını geçen | 11 | 8 |
  | Optik payı %40–60 (merkezi / optik) | 2.444 (1.054 / 1.390) | 2.340 (1.163 / 1.177) |
  | Argmax "merkezi" ama optik pay > %50 | 322 | 440 |
  | Argmax "optik" ama optik pay < %50 | 674 | 472 |
  | Başlık setinde %40–60 bandı | 1.034 / 40.876 (%2,5) | 1.162 / 44.741 (%2,6) |

  Bandın merkezi tarafı neredeyse tamamen **görsel projeksiyon nöronu** (1.048 / 1.054 FAFB, 1.158 / 1.163
  MaleCNS); KC yok. Başlık KMeans'i (τ = 10, KC'li, raw ve norm, K 25–200, 5 seed) bu nöronlar olmadan yeniden
  çalıştırıldı; Week 9 bölümü aynı nöronlarla sınırlanarak karşılaştırıldı:
  - Hemilineage ARI değişmiyor: raw 0,003–0,040, norm 0,14–0,19; her K'da farklar ≤ 0,007.
  - Ham KMeans'te dev küme duruyor: en büyük küme payı K = 25'te %87 (FAFB) / %83 (MaleCNS), öncesi %87 / %83.
  - Boyut bağımlılığı (MI payı) aynı (ör. FAFB raw K = 100: 0,258 vs 0,248).
  - Yeni bölüm ile Week 9 bölümü arası ARI 0,71–0,90; Week 9'un **seed'ler arası** uyumu 0,67–0,90. Bant
    nöronlarını çıkarmak bölümü seed değiştirmekten fazla değiştirmiyor.
  - Tek fark: MaleCNS raw, K = 100 / 200'de cell_class ARI düşüyor (0,22 → 0,16; 0,39 → 0,33). Bu hücrede
    seed uyumu da en düşük (0,67); hemilineage sonucu değişmiyor.
  **Sonuç:** argüman eksikti ama Week 9 bulgusu sınırdaki nöronlara bağlı değil.
- **Hoca sorarsa "sınırdaki nöronlar ne oldu?":** "The single region is never a feature; clustering sees the full
  per-neuropil distribution. It only decides optic vs central, where a yes/no is unavoidable. Exact ties crossing
  that line are 11 / 8, but near-ties are not: about 1,000 central neurons per dataset have a 40–60% optic share,
  almost all visual projection neurons, 2.5% of the headline set. Refitting without them leaves hemilineage ARI,
  the giant raw cluster and size dependence unchanged, and moves the partition no more than a change of seed does."

### 6. Bölme (split)
- **Karar:** Denetimsiz kümelemede bölme yok. Yarı denetimli GMM'de 5 katman (fold) **cell_type'a göre
  gruplanmış**: bir katman tiplerin %20'sinin tüm nöronlarının hemilineage'ını gizler.
- **Neden:** Bir tipin nöronları neredeyse kopya (sol/sağ ayna); gizlenen nöronun ikizi eğitimde kalırsa etiket
  sızar.
- **Week 9:** Katmanlar seed 0 ile bir kez çekildi ve kaydedildi (`reports/week9/folds_*.csv`) — Week 11 için.

### 7. Veri setleri arası
- **Karar:** Birincil: hedefin girdisinin %0,9'u (payda τ = 1'de veri seti içinde). Kontrol: τ = 10 FAFB ↔
  τ = 15 MaleCNS (B6 oranı). Eşleşen tipler ve kanonik nöropil isimleri.
- **Neden:** Mutlak sayılar hat farkı taşıyor (×1,5); girdi payı taşımaz.
- **Week 9'da:** 39 ortak nöropil üzerinde.

### 8. Profil özellikleri
- **Karar:** Kept kenarlar üzerinden nöropil başına **girdi** ve **çıktı** sinaps sayıları (2 × P sütun). Ham
  tablo = bu sayılar. Profil tablosu = her yarı kendi toplamına bölünür, sonra birleşik vektör birim uzunluğa.
- **Neden:** *Nereye* bağlandığını *ne kadar* bağlandığından ayırır.
- **Neden her yarıyı ayrı normalize?** Girdi ve çıktı yarıları eşit ağırlık alsın; çok çıktılı bir nöronda girdi
  profili kaybolmasın.
- **Düzeltme:** Lock note "162 sütun (B7)" demişti; bu sağ/sol ayrı isimler + 4 derece sütunuydu. Kanonik
  nöropillerle τ = 10'da 86 / 82 sütun (raporda herhangi bir kriterde kullanılan nöropiller: 86 / 84).

### 9. Benzerlik
- **Karar:** Ham: kare Öklid, k-means. Profil: birim vektörlerde **kosinüs**, küresel k-means (normalize ortalama
  yön); ıraksaklık durumu için Jensen–Shannon + k-medoids.
- **Neden:** Brifin istediği türetmeler; merkez seçilen uzaklığı minimize etmeli.

### Gri bölge ve önyargı beyanı
B7 (PC1 ~ boyut, ρ = 0,86) hipoteze çok yakın → hiçbir karar buna dayanmadı. Önyargı: proje büyüklüğün güvenilmez
olduğunu savunuyor, bu beni göreli/normalize seçimlere çekiyor. Bunu açıkça yazmak, hakemin "seçimlerin hipotezi
kayırdı mı?" sorusuna peşin cevap.

---

## B. Addendum kararları (Week 9'un istediği ama lock note'un sabitlemediği)

| Karar | Seçim | Gerekçe |
|---|---|---|
| **K** | {25, 50, 100, 200}, iki veri setinde aynı, hepsi raporlanır; hiçbiri ARI/NMI/inertia ile seçilmez | Uçlar etiket setlerinden: ≥ 5 nöronlu cell_class 25 / 17, hemilineage 202 / 195. Arası log ölçekte eşit aralıklı. **K'yı etikete göre seçmek cevaba göre ayar yapmak olurdu** |
| **Yeniden başlatma** | `KMeans(init="k-means++", n_init=10, max_iter=300, tol=1e-4, algorithm="lloyd")`, inertia'ya göre 10'un en iyisi; `random_state` 0–4 | Brif yeniden başlatmayı zorunlu kılıyor; kütüphane varsayılanı `n_init="auto"` k-means++ ile **tek** başlatma |
| **Ölçekleme** | Birincil: yok (ham sayım). Kontrol: StandardScaler. Log yok | Naif yöntem = ham sayımda Öklid; türetme (x = r·u) o uzayda. z-score analistin ilk refleksi. Log büyüklüğü sıkıştırır = düzeltmeye doğru bir adım, naif değil |
| **Profil tablosu** | Kanonik nöropil; partnerler: veri setindeki tüm nöronlar (optik dahil); sinaps bulunduğu nöropilde sayılır; MaleCNS sadece beyin edgeroi | Tarafa özgü sütunlar sol ve sağ kopyaları sadece tarafa göre ayırırdı; hemilineage ve tipler iki taraflı |
| **Nöron setleri** | Başlık (headline): τ = 10'da null olmayanlar (40.876 / 44.741). Tarama: beş kriterin hepsinde null olmayan **sabit set** (24.154 = %53,4 / 36.723 = %80,5); her kriter kendi setinde kontrol | Değişen setler farklı popülasyonları karşılaştırır. **Sabit set boyuta göre seçilmiş** (medyan log10 sinaps 3,05 kalan vs 2,51 atılan; 5.177 KC'nin 1.720'si kalıyor) → her tarama sonucuyla beyan |
| **Kenyon hücreleri** | Her sonuç KC'li ve KC'siz | Büyük neredeyse-kopya bloğu (optik argümanının aynısı) |
| **Metrikler** | ARI ve NMI (aritmetik normalizasyon), her setin etiketli nöronlarında; hemilineage, cell_class, cell_type, her biri uyarısıyla | — |
| **Büyüklük bağımlılığı** | MI(küme, log10 boyut): plug-in (`mutual_info_score`, nat), 10 eşit frekanslı kutu, boyut = ham satır toplamı; ham ve kutu entropisine bölünmüş; 100 permütasyonun MI'ı yanında (yanlılık tabanı) | Plug-in MI K × 10 hücreyle yukarı yanlı → permütasyon değeri taban |
| **Yeniden ölçekleme testi** | Her ham satır × 2^(σ z), z ~ N(0,1), 5 çekiliş; aynı seed ile önce/sonra ARI. σ = ayna ikizler arası log2 boyut oranının SD'si (0,51 FAFB, 0,30 MaleCNS) | Bir beyindeki bir nöronun iki kopyası arasındaki kadar boyut gürültüsü. Normalize bölümleme kıpırdayamaz (s iptal olur) |
| **Taban çizgileri** | (i) Rastgele bölüm: etiketler 100 kez permütasyon (boyutlar korunur). (ii) Derece koruyan null: `randomise_edges`, seed 0–4, özellikler yeniden kurulur | Paylaşılan randomizer `post_id` hariç her sütunu satırında tutar → çıktı profili korunur = **null'ın sınırı** (beyan edildi) |
| **Belirsizlik** | 5 seed (model yayılımı); 200 bootstrap **hücre tipi** örneklemesi (tipsizler tekil tip); hiçbir hiperparametre ayarlanmıyor | Bir tipin nöronları neredeyse kopya → nöron değil tip örnekle |
| **Veri setleri arası** | Lock note gibi; 39 ortak nöropil | B6 oranı 1,50 |

**Deviation'lar:** (1) Week 11 yarı denetimli model cell_type değil **hemilineage** ile tohumlanacak (döngüsellik).
(2) Optik Week 9'da kümelenmedi. (3) Sütun sayısı düzeltildi.

---

## C. Kendine sor
- Hangi karar sonucu en çok değiştirebilirdi? (Cevap adayları: K aralığı, sabit setin boyut yanlılığı, null'ın
  çıktı profilini koruması.) Her biri raporda nasıl ele alındı?
- Hoca "neden log dönüşümü denemediniz?" derse: log büyüklüğü sıkıştırır, kısmi bir düzeltmedir; naif yöntemin
  tanımı ham sayım. Week 11'de bir karşılaştırma kolu olarak eklenebilir (deviation olarak).
- "Neden n_init=10?": Brif yeniden başlatmayı zorunlu tutuyor; varsayılan tek başlatma. 10 yaygın eski varsayılan.
