# 12. Sözlük (TR ↔ EN)

| Türkçe | English | Kısa tanım |
|---|---|---|
| Bağlantı haritası | Connectome | Bir beynin tüm nöron ve sinaps bağlantılarının haritası |
| Büyüklük | Magnitude | Bağlantının "ne kadar"ı: sinaps sayısı, satır normu r |
| Profil | Profile | "Nereye": birim vektör u, nöropil dağılımı |
| Ağırlık | Weight | Bir kenardaki sinaps sayısı |
| Eşik | Threshold (τ) | Kenarın sayılması için minimum sinaps (mutlak) ya da girdi payı (göreli) |
| Gözlenmedi | Not observed | Eşik altı çift; "yok" değil |
| Null profil / izole nöron | Null profile / isolated neuron | Eşikte hiç kenarı kalmayan nöron |
| Nöropil | Neuropil | İsimli beyin bölgesi |
| Kanonik nöropil | Canonical neuropil | Sağ/sol eki atılmış nöropil adı |
| Yarım soy | Hemilineage | Gelişimsel köken: aynı nöroblast yarım-soyu |
| Hücre tipi / sınıfı | Cell type / class | Morfoloji-bağlantı grubu / daha kaba grup |
| Ayna ikizleri | Mirror twins | Aynı tipin sol ve sağ kopyası |
| Kenyon hücresi | Kenyon cell (KC) | Mantar cismi içsel nöronu |
| Mantar cismi | Mushroom body | Öğrenme/koku merkezi |
| Merkezi beyin / optik lob | Central brain / optic lobe | Popülasyon / dışlanan görsel bölge |
| Hat farkı | Pipeline offset | Ölçüm yönteminden gelen sistematik fark (×1,5) |
| Kilit notu | Lock note | Model öncesi sabitlenmiş kararlar |
| Ek | Addendum | Lock note'un sabitlemediği kararlar (Week 9) |
| Beyan edilen sapma | Stated deviation | Kilitli karardan açıkça yazılmış sapma |
| Naif yöntem | Naive method | Hazır kütüphane, ham sayım KMeans |
| Atalet | Inertia | KMeans hedefi J_E: kümelere kare Öklid toplamı |
| Merkez | Centroid | Küme temsilcisi μ_k / m_k |
| Küresel k-means | Spherical k-means | Kosinüsle k-means; merkez = normalize birim toplamı |
| k-medoidler | K-medoids | Merkezi veri noktalarıyla sınırlı kümeleme |
| Jensen–Shannon ıraksaklığı | JS divergence | Simetrik, sınırlı dağılım uzaklığı; kapalı form merkezi yok |
| Gauss karışımı | Gaussian mixture (GMM) | Olasılıksal kümeleme |
| Sorumluluk | Responsibility γ_ik | Nöronun bileşene ait olma olasılığı (E adımı) |
| Sabitlenmiş sorumluluk | Clamped responsibility | Etiketli nöron için γ = 1[k = y] |
| Düzeltilmiş Rand indeksi | ARI | Şansa göre düzeltilmiş bölümleme uyumu |
| Normalize karşılıklı bilgi | NMI | Bilgi tabanlı uyum, şansa göre düzeltilmemiş |
| Karşılıklı bilgi | Mutual information (MI) | Küme ile boyut arasındaki paylaşılan bilgi |
| Eklenti tahmincisi | Plug-in estimator | Sayım tablosundan doğrudan MI |
| Rastgele bölüm tabanı | Random-partition baseline | Etiket permütasyonu, boyutlar korunur |
| Derece koruyan null | Degree-preserving null | Maslov–Sneppen kenar takası |
| Yeniden ölçekleme testi | Rescaling test | Satırları 2^(σz) ile çarp, bölümleme kayıyor mu |
| Seed uyumu | Seed agreement | Farklı başlatmalar arası ARI |
| Önyükleme | Bootstrap | Hücre tipleri üzerinden iadeli yeniden örnekleme |
| Katman | Fold | Çapraz doğrulama bölmesi (cell_type'a göre gruplu) |
| Döngüsellik | Circularity | Etiketin kümelenen veriden türetilmiş olması |
