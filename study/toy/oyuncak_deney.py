"""Oyuncak deney: büyüklük (magnitude) ile profilin ayrılması — veri gerektirmez.

Kurulum (herhangi bir makinede):   pip install numpy scikit-learn
Çalıştırma:                        python oyuncak_deney.py

Beş deney, her biri Week 9 argümanının bir parçasını küçük ölçekte gösterir:
  1. Aynı profil, farklı boyut: ham KMeans boyuta göre böler, profil (birim vektör) bölmez.
  2. Atama eşiği r*: sabit profilli bir nöron, boyutu büyüdükçe küme değiştirir.
  3. Merkez (centroid) ağırlıklandırması: KMeans ortalaması büyük nörona doğru çekilir.
  4. Yeniden ölçekleme testi: satırları rastgele ölçekle; ham bölümleme kayar, profil bölümlemesi kaymaz.
  5. (Week 11 önizleme) Küresel k-means'in iki adımı J_prof'u artırmaz; aritmetik ortalama kullanılırsa artabilir.

Bu dosya bir öğrenme aracıdır; projenin Week 9 sonuçları src/week9.py'den gelir.
"""
from __future__ import annotations

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

rng = np.random.default_rng(0)


def unit(X):
    return X / np.linalg.norm(X, axis=1, keepdims=True)


def baslik(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


# ---------------------------------------------------------------- 1
baslik("1. Aynı profil, farklı boyut")
# İki profil (nöropil dağılımı) tipi: A ağırlıkla 1.-2. nöropilde, B ağırlıkla 3.-4. nöropilde.
pA = np.array([0.6, 0.3, 0.05, 0.05])
pB = np.array([0.05, 0.05, 0.3, 0.6])
n = 200
prof = np.r_[np.tile(pA, (n, 1)), np.tile(pB, (n, 1))] + rng.normal(0, 0.03, (2 * n, 4)).clip(-0.04, 0.04)
prof = prof.clip(1e-3)
tip = np.r_[np.zeros(n), np.ones(n)]
# Boyut (toplam sinaps) log-normal: biyolojide boyut birkaç kat değişir.
r = 10 ** rng.normal(2.5, 0.6, 2 * n)
X = prof / prof.sum(1, keepdims=True) * r[:, None]          # ham sayımlar = boyut x profil

ham = KMeans(2, n_init=10, random_state=0).fit_predict(X)
nor = KMeans(2, n_init=10, random_state=0).fit_predict(unit(X))
for ad, c in (("ham sayım KMeans   ", ham), ("birim profil KMeans", nor)):
    med = [f"{np.median(r[c == k]):.0f}" for k in range(2)]
    print(f"{ad}: ARI(profil tipi) = {adjusted_rand_score(tip, c):.3f}   kümelerin medyan boyutu = {med}")
sizes = np.bincount(ham)
print(f"ham kümelerin büyüklükleri: {sizes.tolist()}  -> en büyük küme payı {sizes.max() / sizes.sum():.2f}")
x1, x2 = 100 * pA, 1000 * pA
print(f"aynı profil, r=100 ve r=1000: ||x1-x2|| = {np.linalg.norm(x1 - x2):.1f} "
      f"= |r1-r2|*||pA|| = {900 * np.linalg.norm(pA):.1f}; kosinüs uzaklığı = "
      f"{1 - x1 @ x2 / np.linalg.norm(x1) / np.linalg.norm(x2):.3f}")

# ---------------------------------------------------------------- 2
baslik("2. Atama eşiği r*: profil sabit, boyut değişiyor")
# İki merkez: küçük bir merkez (A profiline yakın) ve büyük bir merkez (B profiline yakın).
mu_a = 50 * unit(pA[None])[0]
mu_b = 2000 * unit((0.5 * pA + 0.5 * pB)[None])[0]
u = unit(pA[None])[0]
ca, cb = u @ unit(mu_a[None])[0], u @ unit(mu_b[None])[0]
na, nb = np.linalg.norm(mu_a), np.linalg.norm(mu_b)
r_star = (na ** 2 - nb ** 2) / (2 * (na * ca - nb * cb))
print(f"||mu_a|| = {na:.0f} (profili u ile aynı yönde, cos={ca:.2f}); ||mu_b|| = {nb:.0f} (cos={cb:.2f})")
print(f"teorik eşik r* = (||mu_a||²-||mu_b||²) / (2(||mu_a||cos_a-||mu_b||cos_b)) = {r_star:.0f}")
for rr in (50, 200, 500, 800, 1000, 1500, 3000):
    x = rr * u
    k = "a" if np.sum((x - mu_a) ** 2) < np.sum((x - mu_b) ** 2) else "b"
    print(f"  r = {rr:5d}: en yakın merkez {k}")
print("profil hep aynı (A'ya tam uyumlu); yalnızca boyut değişti, yine de r* üstünde küme değişiyor.")

# ---------------------------------------------------------------- 3
baslik("3. Merkez ağırlıklandırması")
U = unit(np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]))
R = np.array([10.0, 10.0, 1000.0])                 # üçüncü nöron 100 kat büyük
Xc = R[:, None] * U
mu = Xc.mean(0)
m = U.sum(0) / np.linalg.norm(U.sum(0))
print(f"KMeans merkezi yönü          : {np.round(mu / np.linalg.norm(mu), 3)}")
print(f"profil (küresel) merkezi yönü: {np.round(m, 3)}")
print("büyük nöron KMeans merkezini kendi profiline çekiyor; profil merkezi her nörona eşit ağırlık veriyor.")

# ---------------------------------------------------------------- 4
baslik("4. Yeniden ölçekleme testi (Week 9 kanıt ii'nin oyuncağı)")
# Daha gerçekçi: 6 profil tipi, 600 nöron, K = 6.
P = rng.dirichlet(np.ones(8) * 0.5, 6)
lab = rng.integers(0, 6, 600)
Xp = P[lab] + rng.normal(0, 0.02, (600, 8)).clip(-0.03, 0.03)
Xp = Xp.clip(1e-4)
Xr = Xp / Xp.sum(1, keepdims=True) * (10 ** rng.normal(2.5, 0.6, 600))[:, None]
sigma = 0.51                                         # FAFB ayna ikiz SD'si (log2)
for tablo, f in (("ham", lambda Z: Z), ("profil", unit)):
    ref = KMeans(6, n_init=10, random_state=0).fit_predict(f(Xr))
    seed = np.mean([adjusted_rand_score(ref, KMeans(6, n_init=10, random_state=s).fit_predict(f(Xr)))
                    for s in range(1, 5)])
    resc = []
    for d in range(5):
        s = 2.0 ** (sigma * np.random.default_rng(500 + d).standard_normal(600))
        resc.append(adjusted_rand_score(ref, KMeans(6, n_init=10, random_state=0).fit_predict(f(Xr * s[:, None]))))
    print(f"{tablo:6s}: ARI(etiket) = {adjusted_rand_score(lab, ref):.3f}  tohumlar arası uyum = {seed:.3f}  "
          f"yeniden ölçekleme sonrası kendisiyle uyum = {np.mean(resc):.3f}")

# ---------------------------------------------------------------- 5
baslik("5. Week 11 önizleme: küresel k-means ve 'ortalamayı tutarsan ne olur'")


def J_prof(U, c, M):
    Mu = unit(M)
    return float(np.sum(1 - np.sum(U * Mu[c], axis=1)))


def spherical_kmeans(U, K, iters=20, seed=0, arithmetic_mean=False, R=None):
    g = np.random.default_rng(seed)
    M = U[g.choice(len(U), K, replace=False)].copy()
    trace = []
    for _ in range(iters):
        c = np.argmax(U @ unit(M).T, axis=1)             # atama: en büyük kosinüs
        trace.append(J_prof(U, c, M))
        for k in range(K):
            if np.any(c == k):
                if arithmetic_mean:                       # YANLIŞ güncelleme: ham satırların ortalaması
                    M[k] = (R[c == k, None] * U[c == k]).mean(0)
                else:                                     # DOĞRU: birim profillerin normalize toplamı
                    s = U[c == k].sum(0)
                    M[k] = s / np.linalg.norm(s)
        trace.append(J_prof(U, c, M))
    return c, np.array(trace)


# Örtüşen profiller ve geniş boyut dağılımı (log10 SD = 1): büyük nöronlar merkezi çeker.
toplam_ok = toplam_kotu = 0
for s_ in range(30):
    g = np.random.default_rng(s_)
    P5 = g.dirichlet(np.ones(8), 6)
    l5 = g.integers(0, 6, 400)
    U5 = unit((P5[l5] + g.normal(0, 0.08, (400, 8))).clip(1e-3))
    R5 = 10 ** g.normal(2.5, 1.0, 400)
    _, tr_ok = spherical_kmeans(U5, 6, seed=s_)
    _, tr_bad = spherical_kmeans(U5, 6, seed=s_, arithmetic_mean=True, R=R5)
    toplam_ok += int(np.sum(np.diff(tr_ok) > 1e-9))
    toplam_kotu += int(np.sum(np.diff(tr_bad) > 1e-9))
print(f"30 rastgele veri seti x 20 iterasyon x 2 adım:")
print(f"  doğru güncelleme (normalize birim toplamı): J_prof'un ARTTIĞI adım sayısı = {toplam_ok}")
print(f"  aritmetik ortalama (ham satırlar)        : J_prof'un ARTTIĞI adım sayısı = {toplam_kotu}")
print("Week 11'de bunun ispatı (iki adım da J_prof'u artırmaz) ve gerçek veride izi istenecek.")
print("Not: boyutlar benzer ve profiller iyi ayrılmışsa artış hiç görülmeyebilir; garanti yokluğu 'her zaman artar' demek değildir.")
