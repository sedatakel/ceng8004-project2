# 2. Biyoloji ve veri

## 2.1 Bilgisayarcı için minimum biyoloji

| Kavram | Ne demek | Projede nereye denk geliyor |
|---|---|---|
| **Nöron** | Sinir hücresi. Elektron mikroskobu (EM) görüntülerinden 3B olarak yeniden kurulur ("proofread" = insan eliyle düzeltilmiş) | Kümelediğimiz satırlar |
| **Sinaps** | İki nöron arasındaki tek temas noktası; presinaptik (gönderen) → postsinaptik (alan) | Sayılan şey |
| **Kenar (edge)** | Bir nöron çifti (pre → post) ve aralarındaki **sinaps sayısı** (`syn_count`) = bağlantı **ağırlığı** | Eşik bununla uygulanır |
| **Nöropil (neuropil)** | Beyindeki anatomik bölge (sinapsların yoğun olduğu, isimli alanlar: AVLP, SMP, MB_CA, …). Çoğunun sol/sağ kopyası var (`AVLP_L`, `AVLP_R`) | Özellik sütunları: her nöropilde girdi ve çıktı sinapsı |
| **Edgeroi** | Kenarın nöropillere bölünmüş hali: (pre, post, nöropil, sinaps sayısı) | Profil tablosunun kaynağı |
| **Kanonik nöropil** | Sağ/sol eki atılmış isim (`AVLP_R` → `AVLP`) | Sol-sağ kopyalar aynı sütuna düşer |
| **Optik lob / merkezi beyin** | Optik lob: görme işleme; çok sayıda neredeyse özdeş, sütunlar halinde tekrarlanan nöron. Merkezi beyin: geri kalan beyin | Popülasyon = merkezi beyin |
| **Hücre tipi (cell type)** | Morfoloji ve bağlantıya göre gruplanmış nöronlar; tipik olarak sol-sağ ayna çifti (medyan 2 nöron/tip) | Kısmen bağlantıdan tanımlandığı için **döngüsel** etiket |
| **Hücre sınıfı (cell class)** | Daha kaba grup (ör. Kenyon hücresi, LHLN = lateral horn yerel nöronu, AN…); nöronun nerede dallandığından atanır | İkinci etiket; profil bunu ölçer, yarı döngüsel |
| **Süper sınıf (super class)** | En kaba seviye: optic, central, sensory, ascending, descending, motor… | Sadece betimsel |
| **Hemilineage (yarım soy)** | Gelişimde aynı nöroblastın (kök hücre) aynı yarım-soyundan doğan nöronlar. ~200 değer | **Birincil etiket**: gelişimden gelir, bağlantıdan bağımsız |
| `primary` / `putative_primary` | Hemilineage sütununda "embriyonik dönemde doğmuş birincil nöron" işareti; bir soy değil | Etiketsiz sayıldı (FAFB 3.742, MaleCNS 3.797) |
| **Kenyon hücreleri (KC)** | Mantar cisminin (mushroom body, öğrenme/koku) içsel nöronları; çok sayıda, küçük, benzer. MBp1–4 hemilineage'larından | Her sonuç KC'li ve KC'siz (FAFB 5.177, MaleCNS 4.064) |
| **Ayna ikizleri (mirror twins)** | Aynı tipin sol ve sağ kopyası | Biyolojik "aynı nöron" gürültüsünü ölçmek için (σ) |
| **Nörotransmiter** | Nöronun kimyasal sinyali (asetilkolin, GABA, glutamat…) | Bizim için ikincil; düzeltme 1 |
| **Dimorfizm** | Dişi ve erkek arasındaki farklar | FAFB dişi, MaleCNS erkek: veri setleri arası fark hem cinsiyet hem ölçüm |

**Boyut (size, r):** Bizde bir nöronun kept (eşikten geçen) kenarlardaki toplam girdi + çıktı sinaps sayısı
(ham tablonun satır toplamı). Boyut nöronlar arasında 2–3 büyüklük mertebesi değişir (log10 SD ≈ 0,6).

## 2.2 İki veri seti

| | **FAFB** (FlyWire) | **MaleCNS** |
|---|---|---|
| Hayvan | Dişi, tam beyin | Erkek, beyin + sinir kordonu (ventral nerve cord); biz **beyin kısmını** kırptık |
| Sürüm | Materialization 783, annotations v3.2.0 | `male-cns:v1.0` |
| Sinaps tespiti | Buhmann ve ark. 2021 (otomatik) | Janelia FlyEM, güven ≥ 0,5, sadece "Traced" |
| Nöron | 139.255 | 165.122 Traced → beyin kısmı 144.414 |
| Kenar (τ=1) | 15,1 M (54,5 M sinaps) | 21,7 M (100,0 M sinaps) |
| Merkezi popülasyon | 45.203 | 45.642 |
| Kaynak | Codex/FlyWire dosyaları | neuPrint + toplu dosyalar |

**Kritik fark:** MaleCNS yaklaşık iki kat sinaps kaydediyor (kenar başına ×1,27, nöron başına kenar ×1,52;
eşleşen tip çiftlerinde ×1,50). Bunun bir kısmı cinsiyet değil **ölçüm hattı** (tespit yöntemi). Bu yüzden
"10 sinaps" iki veri setinde aynı kesim değil → veri setleri arası karşılaştırmada **göreli eşik** (hedefin girdisinin
%0,9'u) birincil.

## 2.3 Tablolar (grup şeması, Week 2)

- **neurons:** `neuron_id, cell_type, cell_class, super_class, side, region, nt_type(_corrected), hemilineage, …`
- **edges:** `pre_id, post_id, syn_count` — nöropiller üzerinden toplanmış (karar **D8**: eşik nöron çiftine,
  nöropil toplamından sonra uygulanır).
- **edgeroi:** `pre_id, post_id, neuropil, syn_count` — nöropil bazında. Kontrol: edgeroi toplamı = edges toplamı
  (B1'de birebir doğrulandı).
- `region`: nöronun en çok sinapsının olduğu beyin nöropili (girdi + çıktı, tüm partnerler; eşitlikte alfabetik).
- `is_optic`: region'un optik nöropil olup olmadığı (paylaşılan `neuropils_provisional.csv`).

Diğer sözleşmeler: D6 sabitlenmiş sürümler, D7 önbellek dosya adları, D16/D17 eksik değerler (derece ve toplam 0,
oranlar null). Tüm sabitler `config.py` (v0.2.0).

## 2.4 Week 4 — Shared Data Corrections (`eda_shared` v0.2.0)

Grup ortak kodu `eda_shared` v0.1.1'den v0.2.0'a yükseldi; altı düzeltme:

1. **Nörotransmiter düzeltmesi** (`add_nt_type_corrected`): FAFB'de bilinen tek transmiter varsa onu kullan;
   Kenyon hücreleri asetilkolin. Analizlerde `nt_type_corrected`, asla ham `nt_type`.
2. **Süper sınıf eşlemesi** (`map_super_class`): iki veri setini ortak seviyelere eşle; ham değer
   `super_class_source`'ta.
3. **FAFB nöron seti** (`align_to_proofread`): 783 proofread kimlik listesi → 139.255 nöron.
4. **MaleCNS beyin kısmı** (`malecns_brain_part`): sinaps konumuna göre kırp (sinir kordonundakiler dışarıda).
5. **Göreli ağırlık paydası**: MaleCNS'te beyin kısmı kenarlarıyla.
6. **Bölge kuralı** (`region_from_counts`): iki veri setinde aynı kural, tüm sinapslardan; `CentralBrain-unspecified`
   ve `Optic-unspecified` satırları eklendi.

Bizim uyguladığımız: fetch kodlarında bu sırayla çağrılar; Step 0'ı yeniden ürettik; EDA B'yi yeniden çalıştırdık
(sonuçlar 1 yüzde puandan az değişti, sadece MaleCNS beyin kısmı ve FAFB merkezi popülasyon sayıları değişti).

## 2.5 Step 0

Step 0 = herkesin aynı tabloları kurduğunu doğrulayan sayım tablosu (nöron sayıları, süper sınıflar, kenar sayıları,
bölge sayıları, eşitlikler, transmiter düzeltmeleri). Bizim Step 0: `reports/step0_v0.2.0.md`. **Düzeltme
belgesindeki her FAFB referans sayısıyla birebir eşleşiyor.** Grubun paylaştığı tabloyla karşılaştırma hâlâ
yapılmadı (raporda "pending").

Hatırlanacak sayılar: FAFB 139.255 nöron, kenar ≥ 5: 2.700.513; MaleCNS beyin 144.414 nöron, kenar ≥ 5:
5.143.528; merkezi 45.203 / 45.642; MaleCNS'te 101 kendine bağlantı atıldı.

## 2.6 Merkezi popülasyon neden?

`is_optic == False` ve bölgesi bilinen nöronlar (FAFB'de 281 bölgesi bilinmeyen dışarıda). Optik nöronların
%91,8 / %92,3'ü ≥ 100 üyeli tiplerde (merkezi: %20). Yani optik lob neredeyse özdeş kopyalarla dolu; kümelemeyi
domine ederdi (brif tuzaklar). Lock note "optik ayrı kümelenecek" diyordu; addendum'da Week 9 için optik
kümelenmedi (deviation): optik nöronların hemilineage kapsamı %2,1 / %1,6, MaleCNS cell_class %4,3 → hiçbir etiket
iki veri setinde de puanlayamıyor.
