# 1. Ders ve proje çerçevesi

## 1.1 Dersin omurgası: naive → failure → derivation

CENG8004'te beş proje var; hepsi aynı üç aşamalı omurgayı izliyor:

1. **Naive (naif):** Bir analistin ilk başvuracağı hazır kütüphane yöntemini (bizde `sklearn.cluster.KMeans`)
   kilitli ayarlarla çalıştır ve sonucu dürüstçe raporla.
2. **Failure (başarısızlık):** Matematikle ve veriyle bu sonucun **sorulan soruya neden cevap vermediğini** göster.
   "Kötü sonuç" yetmez; yöntemin hedef fonksiyonunun sorunun hedefinden *nerede* ayrıldığı türetilmeli.
3. **Derivation (türetme):** Doğru yöntemi sıfırdan türet, uygula, doğrula (Week 11).

Week 9 belgesine göre Week 9 raporu **final makalenin ilk iki bölümü**. Yani bugün yazdığın metin final makalenin
yarısı olacak. Week 9 notun %40'ı (rapor + sunum + repo).

Her projenin "kütüphane bunu neden ifade edemiyor?" sorusu var. Bizimki: **KMeans'in `metric` parametresi yok** ve
bu bir eksiklik değil, ilkesel: merkez güncellemesi (aritmetik ortalama) kare Öklid uzaklığını minimize etmenin
*sonucu*. Uzaklığı değiştirirsen ortalama artık minimize eden nokta değildir ve monoton azalma garantisi kaybolur.
Ayrıca `GaussianMixture` etiketli noktaların sorumluluklarını (responsibility) sabitleyemez; yarı denetimli durum da
ifade edilemez.

## 1.2 Proje 2 brifinin özü (Connectome Project Briefs)

- **Açık soru:** Hücre tipi kimliği ve güçlü bağlantılar bireyler arasında kararlı, ama bağlantı ağırlıkları hem
  aynı hayvan içinde hem hayvanlar arasında şaşırtıcı derecede değişken. Bu yüzden alan "yaklaşık 10 sinaps ya da
  hedefin girdisinin %1'i" eşiğiyle yorum yapıyor. Oysa standart kümeleme hattı ham sinaps sayıları üzerinde Öklid
  uzaklığı kullanıyor; raporlanan yapı kısmen **verinin en az tekrarlanabilir özelliği** tarafından sürülüyor
  olabilir. Kimse **bağlantı profilini** (nereye bağlandığı) **bağlantı büyüklüğünden** (ne kadar) ayırmadı.
- **Araştırma sorusu:** Büyüklük benzerlik ölçüsünden çıkarılınca raporlanan modüler yapının ne kadarı kalıyor ve
  kısmen mevcut hücre tipi etiketlerini kullanmak cevabı değiştiriyor mu?
- **İstenen türetmeler:** (a) kare Öklid → aritmetik ortalama (referans); (b) birim profillerde kosinüs →
  normalize ortalama yön, küresel k-means'i uygula; (c) ata-sonra-güncelle adımlarının J'yi artırmadığını ispatla,
  bunun neyi garanti edip neyi etmediğini söyle; (d) uzaklık değişip ortalama korunursa J'nin artabileceğini
  deneysel göster; (e) kapalı form merkezi olmayan bir ıraksaklık (Jensen–Shannon) için neden k-medoids; (f)
  etiketli nöronların sorumlulukları sabitlenmiş Gauss karışımının E ve M adımları, olabilirliğin yine monoton
  arttığını göster, uygula.
- **Çekirdek görevler:** ham ve normalize profil tabloları; ham Öklid k-means; büyüklük baskınlığını doğrudan ölç
  (küme–toplam sinaps karşılıklı bilgisi, yeniden ölçeklemede atamaların kayması); profil tabanlı kümeleme;
  her bölümlemeyi bağımsız biyolojik etiketlerle ARI ve NMI ile karşılaştır; derece-koruyan rastgele ağlarla
  anlamlılık; FAFB ve MaleCNS'te tekrarla; alanın standart eşiklerinde sonuçların nasıl değiştiğini raporla.
- **Uzantılar (en az biri):** yarı denetimli karışım saf kümelemenin kaçırdığı tipleri buluyor mu; hiçbir
  bileşene iyi uymayan nöronları işaretle ve ne olduklarına bak; profil modülleri büyüklük modüllerinden daha mı
  tekrarlanabilir (iki connectome arasında).
- **Değerlendirme:** her yöntem için en az iki etiket setine karşı ARI ve NMI; connectome'lar arası uyum;
  ispatlanan yerde monoton azalan, öngörülen yerde azalmayan hedef izleri; tohum, başlatma ve eşik kararlılığı;
  her metrik rastgele null'a karşı.
- **Yayınlanabilir sonuç:** "Yayınlanmış modüler yapının ne kadarı büyüklük artefaktı?" sorusuna sayısal cevap +
  bilinen ağırlık değişkenliği altında benzerliğin nasıl tanımlanması gerektiğine öneri. **Güven verici bir cevap da
  aynı derecede faydalı.**
- **Tuzaklar:** optik loblar çok sayıda neredeyse özdeş nöron getirir → ayrı analiz; çoklu yeniden başlatma
  zorunlu; t-SNE/UMAP gösterim içindir, küme sayısı iddiası için kullanılamaz; veri setleri arası karşılaştırmayı
  eşleşen bölgelerle sınırla.
- **Konumlandırma:** modüler yapının kurulu olduğunu söyle; katkı = profil ile büyüklüğü ayırmak + yarı denetimli
  yaklaşım.
- **Temel okumalar:** Drosophila connectome'unda modülerlik ve hiyerarşik akış çalışması; Schlegel ve ark. 2024
  (ağırlık değişkenliği, eşik sezgileri); Dhillon ve Modha 2001 (spherical k-means); Bishop PRML bölüm 9.

## 1.3 Takvim ve bizim yolculuğumuz

| Hafta | Ne oldu | Bizim çıktı |
|---|---|---|
| 1 | Brifler, biyoloji tanıtımı | Proje 2 seçildi |
| 2–3 | Veri şeması, veri sözleşmeleri (D1–D17 kararları), eşik ve optik lob politikası, EDA planı (5 iş kolu) | EDA **Workstream B — kenar ağırlıkları ve eşikler** bizde |
| 3–4 | EDA çalıştırma, ortak kod paketi `eda_shared` v0.1.1 | `reports/eda_B.md`, `notebooks/eda_B.ipynb` |
| 4 | **Shared Data Corrections** (`eda_shared` v0.2.0), Step 0'ı düzeltilmiş tablolarla tekrar, **lock note** | Lock note 5 Kasım'da gönderildi |
| 9 | Naif sonuç + başarısızlık argümanı | Addendum (16 Aralık), rapor, sunum, `week9` etiketi |
| 11 | Türetme + sıfırdan uygulama (+ yarı denetimli) | — |
| sonra | Final makale | — |

**Lock note nedir?** Hiçbir model çalıştırılmadan önce her analitik kararın (eşik, popülasyon, etiketler, eksik
değerler, bölme, veri setleri arası yöntem, özellikler, benzerlik) yazılı olarak sabitlenmesi. Amaç: sonucu görüp
kararı değiştirme (yani "cevaba göre ayar yapma") riskini kapatmak. Sonradan değişen her şey **"stated deviation"**
olarak yazılır ve orijinal sonuç yanında raporlanır.

**Week 9 ön koşulları** (belgeden): revize edilmiş lock note (geri bildirime cevap; gelmediği için addendum ile
eksik kararları sabitledik), `eda_shared` v0.2.0 ve testleri, Step 0'ın grup tablosuyla eşleşmesi (FAFB referans
sayılarıyla eşleşiyor; grup tablosuyla karşılaştırma bekliyor).

## 1.4 "Neyi iddia ediyoruz, neyi etmiyoruz?"

- İddia: Ham sayımlarla KMeans'in verdiği bölümleme büyük ölçüde nöron boyutunu kodluyor; bu yüzden "modüller
  zayıf" sonucuna varamazsın. Profil (yön) ile kümeleme aynı veride soy ile çok daha fazla örtüşüyor.
- İddia etmediğimiz: "Yayınlanmış modüllerin %X'i artefakt" — bu final hedef, Week 11 sonrası. Normalize tabloyla
  KMeans de doğru yöntem değil (merkez güncellemesi kosinüsü minimize etmez); Week 9'da sadece **referans**.
- Dürüstlük noktaları: K = 200'de ham ARI bazı eşiklerde yükseliyor; normalize kümeler de bir miktar boyut bilgisi
  taşıyor (biyolojik olarak boyut ile profil ilişkili); null modelimiz çıktı profilini koruyor.
