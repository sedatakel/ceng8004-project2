# 9. Sonraki adımlar — Week 11 ve final makale tasarımı

Week 11 belgesi henüz gelmedi. Bu tasarım **brif** (Proje 2: "The derivations required", "Core tasks",
"Extensions", "Evaluation") ve Week 9 raporunda verdiğimiz sözlerden ("What the fix must do") çıkarıldı. Belge
gelince bu listeyi onunla karşılaştır.

## 9.1 Yapılacaklar haritası

| Brif maddesi | Durum | Week 11'de |
|---|---|---|
| Ham ve normalize profil tabloları | ✅ Week 9 | Aynı tablolar (değiştirme) |
| Naif Öklid k-means | ✅ Week 9 | — |
| Büyüklük baskınlığını ölç (MI, yeniden ölçekleme) | ✅ Week 9 | Aynı testleri yeni yönteme uygula |
| (a) Kare Öklid → ortalama | ✅ Week 9 raporunda | Kısaca tekrar (referans) |
| (b) Kosinüs → normalize ortalama yön; **küresel k-means'i uygula** | Türetildi, uygulanmadı | **Sıfırdan uygula** |
| (c) İki adımın J'yi artırmadığını ispatla; neyi garanti eder/etmez | — | **İspat** |
| (d) Uzaklık değişip ortalama korunursa J artabilir — deneysel | Oyuncakta gösterildi | **Gerçek veride iz** |
| (e) Jensen–Shannon → neden k-medoids | — | **Argüman** (+ isteğe bağlı küçük uygulama) |
| (f) Sorumlulukları sabitlenmiş GMM: E/M adımları, monoton olabilirlik, uygula | — | **Türet + uygula** |
| Profil kümelemesini etiketlerle ARI/NMI | Referans var | Yeni yöntemle |
| Derece koruyan null'a karşı anlamlılık | ✅ altyapı | Yeni yöntemle |
| FAFB ve MaleCNS | ✅ altyapı | İkisinde |
| Eşik taraması | ✅ altyapı | Yeni yöntemle |
| Uzantı (en az bir) | — | Seç (bkz. 9.6) |

## 9.2 Küresel k-means: türetme ve ispat iskeleti

**Algoritma** (birim satırlar $u_i$):
1. Atama: $c(i) = \arg\max_k u_i^\top m_k$ ($\lVert m_k\rVert = 1$).
2. Güncelleme: $m_k = \sum_{i\in C_k} u_i / \lVert\sum_{i\in C_k} u_i\rVert$.

**İspat — atama adımı $J_{\text{prof}}$'u artırmaz:** $m$ sabitken $J = \sum_i (1 - u_i^\top m_{c(i)})$; her terim ayrı
ayrı minimize edilir, en büyük kosinüsü seçmek her terimi minimuma indirir → toplam artamaz.

**İspat — güncelleme adımı artırmaz:** Atama sabitken $\sum_{i\in C_k} u_i^\top m = s_k^\top m \le \lVert s_k\rVert$
(Cauchy–Schwarz, $\lVert m\rVert = 1$), eşitlik $m = s_k/\lVert s_k\rVert$ → her küme için maksimum → $J$ artamaz.

**Garanti eder:** $J \ge 0$ alttan sınırlı, monoton azalan → yakınsar; sonlu sayıda bölümleme olduğundan sonlu
adımda sabit noktaya ulaşır (eşitlik bozma kuralı sabitse). **Etmez:** global minimum (NP-zor), benzersiz çözüm,
"doğru" K; başlatmaya bağlılık → yine yeniden başlatma.

**Kenar durumları (karar ver):** boş küme (en uzak noktayı ata / yeniden başlat), $s_k = 0$ (zıt vektörler; bizim
negatif olmayan veride imkânsız, çünkü tüm $u_i \ge 0$ → $s_k \ne 0$), eşitlik bozma.

**Doğrulama testleri** (Week 9'da söz verildi):
1. Eşit büyüklüklü veride sıfırdan bölümleme = merkezleri yeniden normalize edilen sklearn bölümlemesi (aynı
   başlatma ile).
2. $x_i \to s_i x_i$ bölümlemeyi değiştirmez (bit düzeyinde aynı olmalı; Week 9'daki FAFB kayan nokta sapmasına
   dikkat → girdiyi normalize ettikten sonra ölçekle karşılaştır).
3. $J$ izi monoton (her adım kaydedilir, artış = hata).
4. Oyuncak deneylerle birim testler (`tests/`).

## 9.3 "Ortalamayı korursan J artar" — gerçek veri deneyi

- Varyant: kosinüs ataması + ham satırların aritmetik ortalaması (merkez yön olarak kullanılır).
- Her yarım adımdan sonra $J_{\text{prof}}$'u kaydet; artışları say ve büyüklüğünü raporla; doğru güncellemeyle
  yan yana iz grafiği (brif: "objective-value traces showing monotone descent where proved and its failure where
  predicted").
- Oyuncakta 30 veri setinde 55 artış; gerçek veride boyut yayılımı büyük (log10 SD ≈ 0,6) → görünmesi beklenir.
  Görünmezse dürüstçe yaz: garanti yokluğu her zaman artış demek değil.

## 9.4 Jensen–Shannon ve k-medoids

- Profil yarıları olasılık dağılımı gibi (her yarı toplamı 1) → JS ıraksaklığı doğal bir profil uzaklığı.
- Merkez: $\arg\min_q \sum_i \mathrm{JS}(p_i \Vert q)$. JS içinde karışım $(p+q)/2$ log'un içinde → gradyan sıfıra
  eşitlenince kapalı form çözüm yok. (KL'nin aksine: $\arg\min_q \sum_i \mathrm{KL}(p_i\Vert q)$ = ortalama $\bar p$.)
- k-medoids: merkezi veri noktalarıyla sınırla → güncelleme = kümedeki her aday için toplam uzaklık, minimumu seç →
  monoton azalma korunur (minimizasyon gerçek, sadece kısıtlı küme üzerinde). $\sqrt{\mathrm{JS}}$ bir metrik.
- **Pratik risk:** 45 bin nöron için tam uzaklık matrisi ≈ 2·10⁹ eleman (float32 ile ~8 GB) → 8 GB Mac'te olmaz.
  Seçenekler: küme içi alternatif k-medoids (her kümede ayrı matris), alt örnekleme / CLARA, sadece argüman + küçük
  örnek gösterim. **Öneri:** argüman + alt örneklemle küçük gösterim; ana yöntem küresel k-means.

## 9.5 Sorumlulukları sabitlenmiş GMM (yarı denetimli)

**Model:** $p(x) = \sum_k \pi_k \mathcal{N}(x\mid\mu_k,\Sigma_k)$. Etiketli nöron $i \in L$ için bileşen biliniyor
($z_i = y_i$).

**E adımı:** etiketsiz $i \in U$: $\gamma_{ik} = \pi_k\mathcal{N}(x_i\mid\mu_k,\Sigma_k)/\sum_j(\cdot)$; etiketli:
$\gamma_{ik} = \mathbb{1}[k = y_i]$ (**sabitlenmiş**).

**M adımı:** standart ağırlıklı güncellemeler: $N_k = \sum_i\gamma_{ik}$, $\mu_k = \sum_i\gamma_{ik}x_i/N_k$,
$\Sigma_k = \sum_i\gamma_{ik}(x_i-\mu_k)(x_i-\mu_k)^\top/N_k$, $\pi_k = N_k/n$.

**Monotonluk:** Hedef $\ell = \sum_{i\in U}\log p(x_i) + \sum_{i\in L}\log \pi_{y_i}\mathcal{N}(x_i\mid\theta_{y_i})$.
EM alt sınırı: $\ell \ge \sum_i\sum_k q_{ik}\log\frac{p(x_i,z_i=k)}{q_{ik}}$; etiketliler için $z$ gözlendiği
için $q$ nokta kütlesi ve terim kesin eşit. E adımı sınırı sıkılaştırır (etiketsizler için posterior), M adımı
sınırı maksimize eder → $\ell$ hiçbir iterasyonda **azalmaz**. Bishop 9.4'teki genel EM argümanının
uyarlaması.

**Tasarım kararları (açık):**

| Karar | Seçenekler | Öneri / not |
|---|---|---|
| Hangi uzay? | Birim profil $u$; ya da PCA ile indirilmiş $u$ | Kovaryans tahmini için boyut indirme (86 sütun × ~200 bileşen) — PCA iddiasıyla varyans payı rapora (Week 9 kuralı) |
| Kovaryans | full / diag / spherical / tied | full ≈ 200 × 86 × 87/2 ≈ 750 bin parametre → çok; **diag** ya da tied |
| Bileşen sayısı | = hemilineage sayısı (~200); + etiketsiz ekstra bileşenler | Etiketli bileşen + birkaç serbest bileşen ("hiçbirine uymayan" uzantısıyla bağlantılı) |
| Yönsel veri | Gauss yerine von Mises–Fisher karışımı (Banerjee ve ark. 2005) | Birim vektörler için doğal; brif "Gaussian mixture" diyor → Gauss ana, vMF tartışma |
| Etiket | **hemilineage** (deviation, Week 9'da beyan edildi); `primary`/`putative_primary` etiketsiz | — |
| Değerlendirme | Kaydedilmiş 5 katman (cell_type'a göre gruplu): gizli tiplerin hemilineage'ını tahmin, doğruluk / ARI | Katman içinde hiperparametre ayarı (Week 9 kuralı: test katmanında asla) |
| Taban | Saf küresel k-means / denetimsiz GMM + çoğunluk eşleme | Uzantı (a) için gerekli |

## 9.6 Uzantı seçimi (en az bir)

| Uzantı | Artı | Eksi | Öneri |
|---|---|---|---|
| (a) Yarı denetimli karışım saf kümelemenin kaçırdığı tipleri buluyor mu | GMM zaten yapılacak; doğal | "Kaçırılan tip" tanımı gerek | İkinci |
| (b) Hiçbir bileşene uymayan nöronlar | Ucuz (log-olabilirlik eşiği); biyolojik ilginç | Eşik seçimi | Kolay ek |
| (c) Profil modülleri büyüklük modüllerinden daha mı tekrarlanabilir (FAFB ↔ MaleCNS) | **Brifin "yayınlanabilir sonuç"una doğrudan cevap**; çapraz altyapı hazır (39 nöropil, eşleşen tipler) | Eşleştirme yöntemi tasarlanmalı | **Birinci** |

(c) için bir tasarım: eşleşen tipler (`flywire_type`) üzerinden iki veri setindeki bölümlemeleri karşılaştır — her
eşleşen tip için FAFB kümesi ve MaleCNS kümesi; tipler üzerinden ARI (ham vs profil). Ya da bir veri setinde
öğrenilen merkezlerle öbürünü ata (transfer) ve tip düzeyinde uyum.

## 9.7 "Ne kadarı artefakt?" — nihai sayısal cevap için ölçü tasarımı

Brifin hedefi: "how much of published modular structure is magnitude artefact". Aday ölçüler:
1. Ham bölümleme ile profil bölümlemesi arasında ARI (ne kadar örtüşüyorlar?) ve ham bölümlemenin entropisinin
   boyutla açıklanan payı (Week 9: %39).
2. Yeniden ölçekleme altında kararlılık: ham vs profil (Week 9 altyapısı).
3. Yayınlanmış modül yöntemiyle karşılaştırma: yayınlanan modülerlik çalışmaları topluluk tespiti (ağırlıklı graf)
   kullanıyor olabilir → ağırlıklı ve ağırlıksız (ikili) grafta topluluk tespiti, aradaki fark = büyüklük payı.
   **Açık karar:** "reported modular structure" ile neyi kastediyoruz? Okuma listesindeki modülerlik makalesini
   oku, yöntemlerini çıkar. Yeni bir analiz → lock note'a deviation/addendum gerekebilir.
4. "Güven verici cevap da faydalı": profil yapısı ham yapıyla büyük ölçüde örtüşürse bu da sonuçtur.

## 9.8 Değerlendirme matrisi (brif "Evaluation")

| Ölçü | Ham k-means | Küresel k-means | Ortalama-korunan varyant | Yarı denetimli GMM |
|---|---|---|---|---|
| ARI/NMI × ≥ 2 etiket | ✅ | ✓ | (iz için) | ✓ (gizli katmanlar) |
| Null'a karşı | ✅ | ✓ | — | ✓ |
| Rastgele bölüm | ✅ | ✓ | — | ✓ |
| Hedef izi (monoton / değil) | — | ✓ monoton | ✓ artış | ✓ olabilirlik monoton |
| Seed / başlatma kararlılığı | ✅ | ✓ | — | ✓ |
| Eşik taraması (sabit set) | ✅ | ✓ | — | isteğe bağlı |
| FAFB ↔ MaleCNS | ✅ | ✓ (uzantı c) | — | isteğe bağlı |
| Yeniden ölçekleme | ✅ | ✓ (= 1 olmalı) | — | ✓ |

## 9.9 Riskler ve pratik

- **Hesap süresi:** Week 9'da 2.320 fit ≈ 4 saat/veri seti (4 çekirdek). Kendi küresel k-means'in numpy ile
  sklearn'den yavaş olabilir → vektörleştir ($U M^\top$ tek matris çarpımı), K=200'de bile hızlı. Fit sayısını
  baştan planla.
- **Bellek:** 8 GB; k-medoids tam matris yok.
- **Tekrarlanabilirlik:** aynı `results.jsonl` deseni, aynı seed'ler, aynı katmanlar.
- **Kurallar:** Week 11 sonucunda da yeni her karar lock note/addendum'a ya da stated deviation'a; K etiket
  uyumuyla seçilmez; test katmanında ayar yok.
- **Açık eski işler:** Step 0 grup karşılaştırması; lock note geri bildirimi gelirse Week 9'a deviation ekle.

## 9.10 Final makale iskeleti

1. Introduction / question (Week 9 §1)
2. Naive result and failure (Week 9 §2–3)
3. **Method:** spherical k-means derivation + proof; mean-retained counterexample; JS / k-medoids argument;
   clamped-responsibility GMM (E/M, monotonicity)
4. **Results:** profile clustering vs labels, null, sweep, cross-dataset; traces; semi-supervised; extension
5. **Discussion:** "how much is artefact" + recommendation for similarity under weight variability; limitations
   (null limit, size-selected sets, hemilineage ceiling, pipeline offset vs sex)
6. Reproducibility appendix

## 9.11 Önerilen sıra (Week 11'e kadar)

1. Küresel k-means sıfırdan + birim testler + doğrulama 1–2 (oyuncak verilerle başla).
2. Gerçek veride başlık bloğu (τ10, K ızgarası, 5 seed, KC'li/KC'siz) → Week 9 tablosuna yeni sütun.
3. Ortalama-korunan varyant izi.
4. Null, rescale, sweep, cross blokları (Week 9 kodunu yeniden kullan: `run_block`).
5. GMM türetme + uygulama + katman değerlendirmesi.
6. Uzantı (c).
7. JS / k-medoids argümanı + küçük gösterim.
