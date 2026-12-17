# 6. Başarısızlık argümanı — matematik, adım adım

Kağıt kalemle takip et. Her bölümün sonunda sayısal örnek var; `toy/oyuncak_deney.py` aynı örnekleri çalıştırır.

## 6.0 Notasyon

- $x_i \in \mathbb{R}_{\ge 0}^d$: nöron $i$'nin ham satırı ($d = 2P$: $P$ nöropil × girdi/çıktı).
- **Ayrışım:** $x_i = r_i\, u_i$, $r_i = \lVert x_i \rVert$ (büyüklük), $\lVert u_i \rVert = 1$ (profil, yön).
- Kümeleme $C = (C_1,\dots,C_K)$, merkezler $\mu_k$ (KMeans) ya da $m_k$ (profil).

> Not: $r_i$ burada L2 normu; MI analizinde "boyut" satır toplamı (L1). İkisi aynı yönde büyür; argüman için
> herhangi bir büyüklük ölçüsü yeter.

## 6.1 Hedef: profil modülleri

Soru "büyüklük çıkarılınca" diyor → istediğimiz bölümleme $r_i$ değişince **değişmemeli**. Kosinüs uzaklığıyla:

$$J_{\text{prof}}(C, m) = \sum_{k}\sum_{i \in C_k}\left(1 - \frac{u_i^\top m_k}{\lVert m_k\rVert}\right)$$

$J_{\text{prof}}$ sadece $u_i$'ye bağlı. $x_i \to s_i x_i$ ($s_i > 0$) $u_i$'yi değiştirmez → hedef ve minimize edeni
değişmez. **Bu, "büyüklükten bağımsız" ifadesinin matematiksel tanımı.**

## 6.2 Naif yöntemin hesapladığı

$$J_E(C,\mu) = \sum_k \sum_{i\in C_k}\lVert x_i - \mu_k\rVert^2$$

**Merkez güncellemesi neden ortalama?** Sabit küme için $\mu$'ye göre gradyan:

$$\nabla_\mu \sum_{i\in C_k}\lVert x_i-\mu\rVert^2 = -2\sum_{i\in C_k}(x_i-\mu) = 0 \;\Rightarrow\; \mu_k = \frac{1}{|C_k|}\sum_{i\in C_k}x_i$$

Hessian $2|C_k| I$ pozitif tanımlı → konveks → global minimum (sabit küme için). Her Lloyd adımı $J_E$'yi artırmaz →
yerel minimuma yakınsama (global değil → yeniden başlatma).

sklearn 1.9.1 varsayılanları: `init="k-means++"`, `n_init="auto"` (k-means++ için tek başlatma), `max_iter=300`,
`tol=1e-4`, `algorithm="lloyd"`; **`metric` argümanı yok.** Biz `n_init=10` yaptık.

## 6.3 Boşluk (gap): büyüklük üç yerden giriyor

### (a) Uzaklıkta
$x = r u$, $\mu$ ile $u$ arasındaki açı $\theta$:

$$\lVert x-\mu\rVert^2 = r^2 + \lVert\mu\rVert^2 - 2r\lVert\mu\rVert\cos\theta$$

(Türetme: $\lVert x-\mu\rVert^2 = \lVert x\rVert^2 + \lVert\mu\rVert^2 - 2x^\top\mu$ ve $x^\top\mu = r\lVert\mu\rVert\cos\theta$.)

Aynı profilli iki nöron ($u_1 = u_2$):

$$\lVert x_1-x_2\rVert^2 = \lVert (r_1-r_2)u\rVert^2 = (r_1-r_2)^2$$

**Sayısal:** profil $p_A$, $r = 100$ ve $r = 1000$ → Öklid uzaklığı $900\lVert \hat p_A\rVert$ (oyuncakta
607); kosinüs uzaklığı **0**. Yani KMeans için bu ikisi birbirinden çok uzak, profil için aynı nokta.

### (b) Atamada
Nöron $a$ merkezine gider ⇔ $\lVert x-\mu_a\rVert^2 < \lVert x-\mu_b\rVert^2$. $r^2$ iki tarafta iptal:

$$\lVert\mu_a\rVert^2 - \lVert\mu_b\rVert^2 < 2r\left(\lVert\mu_a\rVert\cos\theta_a - \lVert\mu_b\rVert\cos\theta_b\right)$$

Sol taraf sabit, sağ taraf $r$ ile doğrusal büyür. $\lVert\mu_a\rVert \ne \lVert\mu_b\rVert$ ise sabit profilli
nöron eşik

$$r^* = \frac{\lVert\mu_a\rVert^2-\lVert\mu_b\rVert^2}{2(\lVert\mu_a\rVert\cos\theta_a-\lVert\mu_b\rVert\cos\theta_b)}$$

geçilince küme değiştirir. **Küçük nöronlar küçük merkezlere, büyükler büyüklere gider — profil ne olursa olsun.**

**Sayısal (oyuncak deney 2):** $\lVert\mu_a\rVert = 50$ ($\cos = 1$, profil tam uyumlu), $\lVert\mu_b\rVert = 2000$
($\cos = 0{,}77$) → $r^* \approx 1334$. r = 1000'de a, r = 1500'de b. Profil hiç değişmedi.

**Veri karşılığı:** Dev küme = küçük nöronlar (medyan ≈ 160 sinaps vs dışarıda ≈ 2.190, FAFB K=25).
"Dev küme" olgusunun mekanizması: çoğu nöron küçük, küçük-normlu bir merkez onları profillerinden bağımsız toplar;
büyük nöronlar kendi (büyük-normlu) merkezlerini alır → K'nın çoğu birkaç büyük nörona harcanır (K=200'de ~12 tekil
küme).

### (c) Merkezde
KMeans merkezi yön olarak $\mu_k \propto \sum_{i\in C_k} r_i u_i$ — **boyutla ağırlıklı** profil ortalaması.

Profil hedefinin sabit küme için minimize edeni: $\max_{\lVert m\rVert=1}\sum_{i\in C_k}u_i^\top m$. Lagrange:

$$\mathcal{L} = \sum_i u_i^\top m - \lambda(m^\top m - 1),\quad \nabla_m = \sum_i u_i - 2\lambda m = 0 \Rightarrow m_k = \frac{\sum_{i\in C_k}u_i}{\lVert\sum_{i\in C_k}u_i\rVert}$$

(Cauchy–Schwarz ile de görülür: $\sum u_i^\top m = (\sum u_i)^\top m \le \lVert\sum u_i\rVert$, eşitlik $m \parallel \sum u_i$.)

Fark: $\sum_i (r_i - \bar r) u_i$ (normalizasyona kadar) — sadece kümedeki tüm boyutlar eşitse sıfır.

**Sayısal (oyuncak deney 3):** üç dik profil, boyutlar 10, 10, 1000 → KMeans yönü (0,01; 0,01; 1,00), profil
merkezi (0,577; 0,577; 0,577). Büyük nöron merkezi kendine çekiyor.

**Sonuç:** Kosinüs atamasıyla aritmetik ortalamayı birleştirmek $J_{\text{prof}}$ için bir minimizasyon adımı
değildir → Lloyd'un azalma garantisi aktarılamaz → **KMeans'in metric argümanı alamamasının ilkesel nedeni.**
(Oyuncak deney 5: 30 sentetik veri setinde doğru güncelleme 0 kez, aritmetik ortalama 55 adımda $J_{\text{prof}}$'u
artırdı.)

## 6.4 İkisinin çakıştığı durum (week 11'in doğrulaması)

Tüm satırlar aynı büyüklükte ($r_i = r$) ise:

$$\lVert x_i-x_j\rVert^2 = r^2\lVert u_i-u_j\rVert^2 = r^2(2-2u_i^\top u_j) = 2r^2(1-\cos(x_i,x_j))$$

kosinüsün kesin azalan fonksiyonu; KMeans merkez yönü $\sum r u_i \propto \sum u_i$ = profil merkezi. Birim
satırlarda, merkezi her adımda birim uzunluğa yeniden ölçeklenen K-means **küresel K-means'in ta kendisi**
(Dhillon & Modha 2001).

İki kontrol (week 11): (1) eşit büyüklüklü veride sıfırdan küresel k-means, merkezleri yeniden normalize edilen
sklearn'ün bölümlemesini üretmeli; (2) satırları yeniden ölçeklemek ($x_i \to s_i x_i$) bölümlemeyi değiştirmemeli.

> İnce nokta: birim satırlarda sklearn KMeans **merkezleri normalize etmez** (ortalama birim çemberin içine düşer).
> Atama için $\lVert u - \mu\rVert^2 = 1 + \lVert\mu\rVert^2 - 2\lVert\mu\rVert\cos\theta$: merkezlerin normları farklıysa
> kosinüsle birebir değil. Bu yüzden Week 9'da "norm" tablosu **referans**, nihai yöntem değil.

## 6.5 Argümanın veride öngördükleri

1. Ham kümeler boyut hakkında bilgi taşır: MI(küme, log r) permütasyon tabanının çok üstünde ve normalize
   tablonunkinin üstünde.
2. Ayna ikizler kadar boyut gürültüsüyle satırları ölçeklemek ham bölümlemeyi oynatır, normalizeyi oynatamaz.
3. Yanlılık boyut yayılımıyla büyür (veri setinde boyutlar ne kadar yayılmışsa o kadar).

Hangisinin nasıl doğrulandığı → [07_sonuclar_ve_kanitlar.md](07_sonuclar_ve_kanitlar.md).

## 6.6 Kendin türet (alıştırmalar)
1. $\lVert x-\mu\rVert^2$ açılımını $x = ru$ ile yaz.
2. $r^*$'ı atama eşitsizliğinden çöz; paydanın işaretinin neyi değiştirdiğini düşün (eşitsizlik yönü).
3. Lagrange ile $m_k$'yı bul; $\lambda$'nın değeri nedir? ($\lambda = \lVert\sum u_i\rVert/2$.)
4. $r_i = r$ için $\lVert x_i - x_j\rVert^2 = 2r^2(1-\cos)$'u göster.
5. Neden $J_{\text{prof}}$ $s_i$'den bağımsız? Bir satırla göster.
