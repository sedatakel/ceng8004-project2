# 8. Anlatım kılavuzu

Sunum İngilizce. Aşağıda üç uzunlukta anlatım, slayt slayt metin ve olası sorular var. Metni ezberleme; her slaytın
**tek mesajını** ve **bir sayısını** hatırla.

## 8.1 30 saniyelik (asansör)

> The fly connectome is modular, but the usual pipeline clusters raw synapse counts, and connection weight is the
> least reproducible thing in the data. I asked how much modular structure survives when magnitude is removed.
> Off-the-shelf K-means on raw counts puts 87% of neurons in one cluster and agrees with developmental lineage at
> chance level. The maths shows why: magnitude enters the distance, the assignment and the centroid, so the
> clusters are size classes. Removing magnitude raises lineage agreement about fifty-fold. Next I derive the
> correct profile-based method.

## 8.2 3 dakikalık (Türkçe iskelet → İngilizce söyle)

1. **Soru** (30 sn): Modüller var ama hat ham sayım kullanıyor; ağırlık güvenilmez (B5: %56 çift > %30 fark).
   Büyüklük çıkarılınca ne kalıyor?
2. **Naif sonuç** (45 sn): KMeans, K=25: %87 tek küme, ARI 0,003 = şans; seed'ler arası 0,90 → kararlı bir cevap.
   Normalize profil: 0,18.
3. **Neden** (60 sn): x = r·u. Uzaklık: aynı profil, farklı boyut → (r1−r2)². Atama: eşik r*, küçükler küçük
   merkeze. Merkez: boyutla ağırlıklı ortalama, kosinüsün minimize edeni değil → KMeans metric alamaz.
4. **Kanıt** (30 sn): dev küme medyan 160 vs 2.190 sinaps; ham bölümleme entropisinin %39'u boyut (norm %8);
   ayna ikiz gürültüsü ham cevabı seed'lerden çok oynatıyor; ham = rastgele ağ.
5. **Sonra** (15 sn): Week 11 küresel k-means'i türetip uygula, hemilineage tohumlu GMM.

## 8.3 10 dakikalık sunum — slayt slayt (`week9_slides.pdf`)

| # | Slayt | Süre | Söyle (İngilizce) | Vurgu |
|---|---|---|---|---|
| 1 | Başlık | 0:20 | "I'll show what the obvious method gives and why it doesn't answer my question." | — |
| 2 | The question | 1:00 | "Within one brain, 56% of same-type connection pairs differ in weight by more than 30%. The published 0.97 holds only for strong edges. So: how much modular structure survives without magnitude?" | **56%** |
| 3 | Locked set-up | 1:00 | "Every choice was fixed in the lock note and its addendum before the first fit: central brain, τ = 10, per-neuropil input and output counts, four K values never chosen by agreement, ten restarts, five seeds, hemilineage as the primary label." | "fixed before the first fit" |
| 4 | Naive result | 1:10 | "87% of FAFB neurons land in one cluster at K = 25. Agreement with hemilineage is 0.003 — a random partition with the same sizes gives 0.000. And it's stable: seeds agree at 0.90. This is a confident answer, not noise." | **87%**, **0.003** |
| 5 | Without magnitude | 1:00 | "Same data, rows normalised: ARI 0.18 and 0.16, bootstrap intervals over cell types don't overlap. Cell type is partly circular, and NMI inflates with K, so I read ARI on hemilineage." | orange vs blue |
| 6 | Target vs KMeans | 1:00 | "Write each row as magnitude times profile. What I want depends only on u; any rescaling leaves it unchanged. KMeans minimises inertia, and its centroid is the mean because that minimises squared Euclidean distance." | J_prof vs J_E |
| 7 | The gap | 1:30 | "Magnitude enters three times. Distance: identical profiles are (r1 − r2)² apart. Assignment: a neuron of fixed profile switches cluster at a size threshold r*; small neurons go to small centroids. Centroid: the KMeans centroid is size-weighted, the profile optimum is the normalised sum of unit profiles. That's why KMeans has no metric argument. They coincide only when all magnitudes are equal — that's spherical K-means, and it's my week 11 check." | r* |
| 8 | Evidence 1 | 0:50 | "The giant cluster's median neuron has about 160 synapses, against 2,190 outside. Size explains 39% of the raw partition's entropy, 8% of the normalised one. Normalised clusters carry some size too, because profile and size correlate biologically — so I need a causal test." | **39% vs 8%** |
| 9 | Evidence 2 | 0:50 | "I multiply each row by size noise as large as the difference between a neuron's left and right copies. The raw partition moves at least as much as across restarts; the normalised one can't move. On a degree-preserving rewired network, raw K-means scores the same as on the real one." | "can't move" |
| 10 | Conclusion | 0:40 | "The naive result doesn't say modules are weak. It says the method measured size. Week 11: derive and implement spherical K-means with its descent proof, show the failure trace, and a hemilineage-seeded mixture." | kapanış cümlesi |

## 8.4 Olası sorular ve cevap iskeletleri

1. **"Why not just log-transform the counts?"** — Log compresses magnitude; it's a partial fix, not the naive
   method, and it still mixes magnitude and profile. Week 11 can add it as a comparison arm, stated as a deviation.
2. **"Isn't normalised K-means already your fix?"** — No. sklearn doesn't renormalise centroids, so assignment
   still depends on centroid norms; it's a reference here. The fix is spherical K-means with its own update.
3. **"Why hemilineage, not cell type?"** — Cell types were partly defined from connectivity; scoring against them is
   partly circular. Hemilineage is developmental.
4. **"Hemilineage ARI of 0.18 is low — are modules even lineages?"** — We read it comparatively: raw vs profile vs
   null vs random. The absolute ceiling is unknown; modules need not equal lineages.
5. **"Raw ARI rises at K = 200 — doesn't that weaken your claim?"** — It's reported. At fine K the size classes
   start to split along lineages; it still stays below the profile reference for hemilineage at every headline K.
6. **"Your null preserves output profiles."** — Yes, stated as its limit: it tests whether input profiles carry
   label information beyond degrees and output profiles, not output structure.
7. **"How did you choose K?"** — Fixed in the addendum from label-set sizes (cell_class ~25, hemilineage ~200),
   never by ARI, NMI or inertia; every K is reported.
8. **"Is the difference between datasets a sex effect?"** — Not claimed. MaleCNS records ~1.5× more synapses per
   matched pair (pipeline offset); cross-dataset uses a relative threshold on 39 shared neuropils.
9. **"Why fixed neuron set for the sweep?"** — Otherwise τ = 31 compares a different, much smaller population. The
   fixed set is size-selected; reported with every sweep result.
10. **"You ran before lock-note approval."** — No feedback arrived; the addendum fixed every choice before the
    first fit and the run uses it unchanged. Any later change will be a stated deviation with the original result
    alongside.
11. **"What does MI / H(cluster) add?"** — At K = 25 the raw partition is nearly one cluster, so MI over the
    size-bin entropy looks small; normalising by the partition's own entropy asks what fraction of what the
    clusters separate is size.
12. **"Why ARI and not NMI?"** — ARI is chance-corrected; NMI rises with K even for random partitions (cell type:
    0.07 → 0.41).
