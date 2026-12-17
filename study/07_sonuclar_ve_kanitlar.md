# 7. Sonuçlar ve kanıtlar

Tüm sayılar `reports/week9/report/numbers.json` ve `reports/week9/summary_*.csv`'den (τ = 10, KC'li, 5 seed
ortalaması, aksi belirtilmedikçe). Figürler `figures/week9/`.

## 7.1 Naif sonuç (rapor Tablo 1)

| K | FAFB ham ARI_hl | FAFB norm ARI_hl | MaleCNS ham | MaleCNS norm | En büyük küme FAFB (ham) | MaleCNS (ham) |
|---|---|---|---|---|---|---|
| 25 | 0,003 | 0,179 | 0,003 | 0,161 | 0,873 | 0,836 |
| 50 | 0,007 | 0,183 | 0,007 | 0,185 | 0,783 | 0,734 |
| 100 | 0,013 | 0,164 | 0,015 | 0,195 | 0,683 | 0,569 |
| 200 | 0,025 | 0,154 | 0,044 | 0,185 | 0,459 | 0,345 |

- Rastgele bölüm ARI ≈ 0,000. Bootstrap %95 aralığı FAFB ham K=25 [0,001; 0,008], norm [0,104; 0,286]; MaleCNS
  ham üst sınır 0,007, norm alt sınır 0,133 → **aralıklar örtüşmüyor.**
- Seed uyumu ham K=25: 0,900 → sonuç kararlı, gürültü değil.
- z-score daha kötü (en büyük küme 0,905; ARI 0,002).
- KC'siz ham ARI daha da düşük (FAFB 0,001–0,007) → ham ARI'nin az miktarı mantar cismi hemilineage'larından.
- NMI_hl ham 0,095 → 0,363 (FAFB) ama rastgele NMI 0,015 → 0,062; NMI K ile şişer.
- cell_class ARI: norm 0,624 / 0,580 vs ham 0,037 / 0,042 (K=25). **İstisna:** MaleCNS K=200'de ham (0,39) normu
  (0,31) geçiyor.
- Çapraz (39 ortak nöropil, %0,9): ham 0,005 / 0,004, norm 0,169 / 0,151 (K=25). Kontrol τ10/τ15 aynı desen.
- Tarama (sabit set): K ≤ 50'de ham ≤ 0,023, norm 0,13–0,23, her eşikte. K=200'de ham bazı kriterlerde
  yükseliyor (FAFB 0,09'a, MaleCNS 0,21'e kadar).

**Figür 2 (`fig2_label_agreement_ari.png`) nasıl okunur:** 2 satır (veri seti) × 3 sütun (etiket). Turuncu =
normalize, mavi = ham, gri kesik = ham null, gri kesik-nokta = norm null, gri nokta = rastgele. Bak: mavi ≈ gri
kesik (ham gerçek ≈ ham null); turuncu > gri kesik-nokta (norm gerçek > norm null).

## 7.2 Kanıt (i): ham kümeler boyut sınıfları

- Dev kümenin medyan nöronu ≈ 160 sinaps, dışarısı ≈ 2.190 (FAFB K=25); MaleCNS ≈ 420 vs ≈ 3.470.
- MI / H(küme): ham **0,39**, norm **0,08** (FAFB); 0,37 vs 0,08 (MaleCNS).
- MI / H(boyut kutuları) (Figür 1): ham 0,114 → 0,352 (K ile), norm 0,106 → 0,191; permütasyon tabanı ≤ 0,009.
- **K=25'te ham ≈ norm neden?** Ham bölümleme neredeyse tek küme → H(küme) küçük → herhangi bir şeyle paylaşacağı
  bilgi az. Bu yüzden MI/H(küme) eklendi.
- **Dürüst sınır:** Norm kümeler de boyut taşıyor (0,19): profili benzer nöronlar boyutça da benzer olabilir
  (KC'ler küçük). Korelasyon iki kaynağı ayıramaz → kanıt (ii).

**Figür 1 okunuşu:** x = K, y = MI/H(boyut). Mavi (ham) dik yükseliyor; yeşil kesik (z-score) arada; turuncu
(norm) yavaş; gri nokta taban ≈ 0.

## 7.3 Kanıt (ii): boyut gürültüsü ham cevabı oynatıyor

| | FAFB ham | MaleCNS ham | norm (ikisi) |
|---|---|---|---|
| Yeniden ölçekleme sonrası kendisiyle ARI | 0,70–0,80 | 0,60–0,81 | ≈ 1,0 |
| Seed uyumu (yeniden ölçeklemesiz) | 0,81–0,90 | 0,67–0,81 | 0,84–0,90 |

- FAFB: her K'da seed uyumunun altında. MaleCNS (σ daha küçük: 0,30): K=25'te eşit (0,806 vs 0,806), K ≥ 50'de
  altında.
- Yorum: Aynı nöronun iki kopyası kadar boyut farkı, ham cevabı optimizerin rastlantısallığı **kadar ya da daha
  fazla** değiştiriyor. Norm değişmez (s_i iptal olur).

**Figür 3 okunuşu:** mavi (ham rescale) gri noktalı çizginin (seed uyumu) altında; turuncu (norm) 1'de.

## 7.4 Kanıt (iii): ham tablo rastgele ağ kadar bilgi taşıyor

- Ham null ARI_hl: FAFB 0,006 (gerçek 0,003) K=25; 0,031 (gerçek 0,025) K=200. MaleCNS 0,006 (gerçek 0,003–0,004).
- Norm gerçek > norm null: 0,179 vs 0,144 (K=25), 0,154 vs 0,091 (K=200); MaleCNS 0,161 vs 0,140.
- Yorum: Ham KMeans'in gördüğü şey partnerler rastgele değiştirilince de duruyor = boyut ve derece. Norm null'ı
  geçiyor, ama farkın küçüklüğü (özellikle K=25) şunu söylüyor: null çıktı profilini koruduğu için norm skorunun
  büyük kısmını **çıktı profili** taşıyor; girdi tarafı geri kalanını ekliyor.

## 7.5 Etki büyüklüğü ve tek cümle

Büyüklüğü çıkarmak hemilineage ARI'sini K=25'te FAFB'de 0,003 → 0,179, MaleCNS'te 0,003 → 0,161'e çıkarıyor,
bootstrap aralıkları örtüşmeden. **"Naif sonuç modüllerin zayıf olduğunu söylemiyor; yöntemin boyutu ölçtüğünü
söylüyor."**

## 7.6 Öngörü (iii) "yanlılık boyut yayılımıyla büyür"?

Doğrudan test edilmedi. Dolaylı: MaleCNS'te σ (ayna ikiz gürültüsü) daha küçük ve rescale etkisi K=25'te daha
zayıf. log10 boyut SD: FAFB 0,62, MaleCNS 0,57 — farklar küçük, iki veri setinde MI payları benzer. Week 11'de
kontrollü test edilebilir (bkz. 09).

## 7.7 Raporda açıkça yazılan sınırlar (savunmaya hazır ol)

1. K=200'de ham ARI yükseliyor (boyut sınıfları soylara göre bölünecek kadar inceliyor).
2. MaleCNS K=25'te rescale = seed uyumu.
3. Norm kümeler de boyut bilgisi taşıyor (biyolojik korelasyon).
4. Null çıktı profilini koruyor.
5. Sabit tarama seti boyuta göre seçilmiş.
6. Koşular lock note onayı gelmeden yapıldı; addendum her şeyi ilk fit'ten önce sabitledi.
7. Step 0'ın grup tablosuyla karşılaştırması bekliyor.
8. "norm" tablosu üzerinde KMeans de doğru yöntem değil (merkezler normalize değil) — sadece referans.
