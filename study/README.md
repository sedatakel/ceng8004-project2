# Proje 2 çalışma ve anlama suiti — "Modules without magnitude"

Bu klasör projeyi **anlamak, anlatabilmek ve sonraki adımları tasarlayabilmek** için hazırlandı. Veri ya da
token gerekmez. Tek çalıştırılabilir parça `toy/oyuncak_deney.py` (yalnızca `pip install numpy scikit-learn`).
Rapor, sunum, figürler, lock note, addendum, EDA B ve Step 0: zip paketinde `materyal/` klasöründe; repoda
`reports/week9/report/week9_report.pdf`, `reports/week9/slides/week9_slides.pdf`, `figures/week9/`, `reports/`
(etiket `week9`).

## Tek paragrafta proje

Sinek beyninin bağlantı haritasında (connectome) "modüller" (birlikte bağlanan nöron grupları) olduğu biliniyor.
Ama bu modüller genellikle **ham sinaps sayıları** üzerinde Öklid uzaklığıyla kümeleme yapılarak bulunuyor ve
bağlantı **ağırlığı** verinin en az tekrarlanabilir özelliği: aynı beyinde aynı tip iki nöron çiftinin ağırlıkları
çiftlerin %56'sında %30'dan fazla farklı (bizim EDA B5). Soru: **Benzerlik ölçüsünden büyüklük (magnitude)
çıkarılınca modüler yapının ne kadarı kalıyor?** Week 9'da "herkesin ilk denediği" yöntemi (scikit-learn KMeans,
ham sayımlar) çalıştırdık: nöronların %84–87'si tek kümeye düşüyor, kümeler soy (hemilineage) ile şans düzeyinde
örtüşüyor (ARI 0,003) ve kümeleri asıl belirleyen nöronun **boyutu**. Matematikle neden böyle olduğunu gösterdik
(x = r·u ayrışımı) ve veriyle doğruladık (boyut bilgisi, yeniden ölçekleme testi, null model). Week 11'de doğru
yöntemi (küresel / spherical k-means, sonra etiketli GMM) sıfırdan türetip uygulayacağız.

## Okuma sırası

| # | Dosya | Ne öğrenirsin | Süre |
|---|---|---|---|
| 1 | [01_kurs_ve_proje_cercevesi.md](01_kurs_ve_proje_cercevesi.md) | Ders nasıl kurulu, proje neyi soruyor, takvim, hangi aşamadayız | 15 dk |
| 2 | [02_biyoloji_ve_veri.md](02_biyoloji_ve_veri.md) | Nöron, sinaps, nöropil, hemilineage…; FAFB ve MaleCNS; tablolar, Step 0, düzeltmeler | 30 dk |
| 3 | [03_eda_B.md](03_eda_B.md) | Bizim EDA bulgularımız (B1–B7) ve her birinin projeye etkisi | 20 dk |
| 4 | [04_lock_note_ve_addendum.md](04_lock_note_ve_addendum.md) | Kilitlenen her karar: ne, neden, alternatif, zayıf nokta, hoca sorarsa | 40 dk |
| 5 | [05_week9_yontem_ve_metrikler.md](05_week9_yontem_ve_metrikler.md) | Week 9 hattı adım adım; ARI, NMI, MI, bootstrap, null, yeniden ölçekleme | 30 dk |
| 6 | [06_basarisizlik_argumani.md](06_basarisizlik_argumani.md) | Matematik: neden ham KMeans boyutu ölçer; sayısal örneklerle | 40 dk |
| 7 | [07_sonuclar_ve_kanitlar.md](07_sonuclar_ve_kanitlar.md) | Sayılar, figürlerin okunuşu, dürüst sınırlar | 30 dk |
| 8 | [08_anlatim_kilavuzu.md](08_anlatim_kilavuzu.md) | 30 sn / 3 dk / 10 dk anlatım; slayt slayt İngilizce metin; olası sorular | 30 dk |
| 9 | [09_sonraki_adimlar_tasarimi.md](09_sonraki_adimlar_tasarimi.md) | Week 11 ve final makale: türetmeler, deneyler, açık kararlar, riskler | 45 dk |
| 10 | [10_kod_haritasi.md](10_kod_haritasi.md) | Hangi dosya ne yapar, hangi sayı nereden gelir | 10 dk |
| 11 | [11_kendini_sinama.md](11_kendini_sinama.md) | 40 soru, cevaplar açılır kutularda | 45 dk |
| 12 | [12_sozluk.md](12_sozluk.md) | Terimler (TR ↔ EN) | başvuru |
| — | [toy/oyuncak_deney.py](toy/oyuncak_deney.py) | Argümanın beş parçasını küçük sentetik veride gör | 10 dk |

**Önerilen çalışma yöntemi.** 1–3'ü bir oturumda oku. 4'ü karar karar, kendine "neden başka türlü değil?" diye
sorarak oku. 6'yı kağıt kalemle türet (her denklemi kendin yaz). Oyuncak deneyi çalıştır, sayıları 6 ile eşleştir.
Sonra 8'deki 3 dakikalık anlatımı sesli yap; takıldığın yer, anlamadığın yerdir. En son 11'deki soruları cevapları
açmadan dene.

## Projenin bugünkü durumu (17 Aralık 2026)

- Week 2–3: veri şeması ve sözleşmeleri (grup ortak), EDA Workstream B (bizim) — bitti.
- Week 4: ortak düzeltmeler (`eda_shared` v0.2.0), Step 0 yeniden, lock note — teslim edildi (5 Kasım).
- Week 9: addendum (16 Aralık), naif sonuç + başarısızlık argümanı, rapor + sunum + repo etiketi `week9` — bitti,
  **UZEM'e yüklenmesi gerekiyor**.
- Açık: lock note geri bildirimi gelmedi; Step 0'ın grup tablosuyla karşılaştırması bekliyor.
- Sıradaki: Week 11 (türetme ve uygulama), sonra final makale.
