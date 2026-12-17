# 11. Kendini sınama

Cevabı açmadan önce sesli cevapla. (GitHub/VS Code önizlemesinde ▶ tıklayınca açılır.)

## A. Çerçeve ve veri

<details><summary>1. Araştırma sorusu tek cümlede nedir?</summary>
Benzerlik ölçüsünden bağlantı büyüklüğü çıkarılınca connectome'un modüler yapısının ne kadarı kalıyor (ve kısmi
etiketler cevabı değiştiriyor mu)?</details>

<details><summary>2. Dersin üç aşamalı omurgası ve Week 9'un yeri?</summary>
naive → failure → derivation. Week 9 ilk ikisi = final makalenin ilk yarısı; %40.</details>

<details><summary>3. KMeans neden metric argümanı almıyor?</summary>
Ortalama güncellemesi kare Öklidi minimize etmenin sonucu; başka uzaklıkta ortalama minimize eden değil, monoton
azalma garantisi kaybolur.</details>

<details><summary>4. "Profil" ve "büyüklük" bir nöron için neye karşılık geliyor?</summary>
Profil u = nöropil başına girdi/çıktı dağılımının yönü (nereye bağlandığı); büyüklük r = ne kadar (sinaps sayısı ölçeği).</details>

<details><summary>5. Neden merkezi beyin, neden optik değil?</summary>
Optik nöronların ~%92'si ≥ 100 üyeli tiplerde; neredeyse özdeş kopyalar kümelemeyi domine eder. Ayrıca Week 9'da
optik için iki veri setinde de puanlayan etiket yok (deviation).</details>

<details><summary>6. FAFB ile MaleCNS'in en önemli ölçüm farkı?</summary>
MaleCNS ~×1,5 sinaps kaydediyor (eşleşen tip çiftleri, B6); hat farkı, cinsiyet değil. Mutlak eşik iki veri setinde
farklı kesim → veri setleri arası göreli eşik.</details>

<details><summary>7. Step 0 nedir, durumu?</summary>
Herkesin aynı tabloları kurduğunu doğrulayan sayımlar. FAFB referans sayılarıyla birebir; grup tablosuyla
karşılaştırma bekliyor.</details>

<details><summary>8. Week 4 düzeltmelerinden üçünü say.</summary>
nt_type_corrected; süper sınıf eşlemesi; FAFB proofread seti (139.255); MaleCNS beyin kısmı; göreli ağırlık
paydası; ortak bölge kuralı.</details>

## B. EDA ve lock note

<details><summary>9. B5'in sayısı ve anlamı?</summary>
Aynı beyinde aynı tip çiftinin sol/sağ kopyaları: R(log) = 0,79, çiftlerin %56'sı > %30 farklı. Ağırlık
güvenilmez → motivasyon.</details>

<details><summary>10. B7 neden karar gerekçesi yapılmadı?</summary>
Hipoteze çok yakın (PC1 ~ boyut, ρ = 0,86); kararı ona dayandırmak dairesel olurdu. Gri bölge + önyargı beyanı.</details>

<details><summary>11. Neden τ = 10?</summary>
Yayınlanmış kalıcılık eşiği; iki grafı da kullanılabilir bırakıyor (izole %9,7 / %2,0). 5 ve 31 duyarlılık.</details>

<details><summary>12. Null profil nedir, neden iki matristen de çıkar?</summary>
τ'da hiç kept girdi/çıktısı olmayan nöron; 0/0'ın yönü yok (kosinüs tanımsız); iki yöntem aynı seti görsün diye
ham matristen de çıkar.</details>

<details><summary>13. Sabit tarama seti nedir ve sorunu?</summary>
Beş kriterin hepsinde null olmayan nöronlar (24.154 / 36.723). Boyuta göre seçilmiş (büyük nöronlar kalıyor) —
boyut tam da incelenen değişken → her tarama sonucuyla beyan.</details>

<details><summary>14. K nasıl seçildi, nasıl seçilmedi?</summary>
{25, 50, 100, 200}: uçlar etiket setlerinin boyutundan (cell_class ~25, hemilineage ~200), log-eşit. ARI/NMI/inertia
ile asla.</details>

<details><summary>15. Neden n_init=10?</summary>
Brif yeniden başlatmayı zorunlu kılıyor; sklearn varsayılanı k-means++ için tek başlatma.</details>

<details><summary>16. Neden cell_type'a göre gruplanmış katmanlar?</summary>
Bir tipin nöronları ayna kopyalar; gizlenen nöronun ikizi eğitimde kalırsa etiket sızar.</details>

<details><summary>17. Profil tablosunda her yarı neden ayrı normalize?</summary>
Girdi ve çıktı eşit ağırlık alsın; çok çıktılı nöronda girdi profili kaybolmasın.</details>

## C. Metrikler

<details><summary>18. ARI 0 ne demek? Neden NMI yerine ARI?</summary>
Aynı küme büyüklükleriyle rastgele bölüm kadar uyum. ARI şansa göre düzeltilmiş; NMI K ile şişer (rastgele cell_type
NMI 0,07 → 0,41).</details>

<details><summary>19. Plug-in MI neden yanlı, nasıl ele alındı?</summary>
Sonlu örneklemde yukarı yanlı (K × 10 hücre). 100 permütasyonla taban hesaplandı (~0,001–0,01).</details>

<details><summary>20. MI / H(küme) neden eklendi?</summary>
K=25'te ham bölümleme neredeyse tek küme; MI / H(boyut) ham ve normu yakın gösteriyor. Bölümlemenin kendi
entropisinin boyutla açıklanan payı: ham %39, norm %8.</details>

<details><summary>21. Bootstrap neden nöron değil tip üzerinden?</summary>
Tip içi nöronlar bağımsız değil (kopya); nöron örneklemek aralıkları yapay daraltır.</details>

<details><summary>22. Derece koruyan null neyi korur, neyi bozar?</summary>
Korur: giriş/çıkış derecesi, çıktı gücü, çıktı nöropil profili. Bozar: partnerler, girdi profili. Çıktı yapısı için
null değil.</details>

<details><summary>23. σ nereden geliyor?</summary>
Tam bir sol ve bir sağ merkezi nöronu olan tiplerde log2 boyut oranının SD'si: 0,51 FAFB, 0,30 MaleCNS.</details>

<details><summary>24. Yeniden ölçekleme sonucunu neyle karşılaştırıyoruz ve neden?</summary>
Seed uyumuyla (yeniden ölçeklemesiz seed 0 vs 1–4). Rescale ARI bunun altındaysa boyut gürültüsü optimizerin
rastlantısallığından fazla etki ediyor.</details>

## D. Matematik

<details><summary>25. ‖x − μ‖²'yi x = r·u ile aç.</summary>
r² + ‖μ‖² − 2r‖μ‖cosθ.</details>

<details><summary>26. Aynı profilli iki nöronun Öklid uzaklığı? Kosinüs uzaklığı?</summary>
(r1 − r2)²; 0.</details>

<details><summary>27. r* nereden çıkar, ne söyler?</summary>
Atama eşitsizliğinde r² iptal olur, sağ taraf r ile doğrusal → sabit profilli nöron r* geçince küme değiştirir;
küçükler küçük merkeze.</details>

<details><summary>28. KMeans merkezi ile profil merkezi arasındaki fark?</summary>
μ ∝ Σ rᵢuᵢ (boyut ağırlıklı) vs m = Σuᵢ/‖Σuᵢ‖. Fark ∝ Σ(rᵢ − r̄)uᵢ; boyutlar eşitse sıfır.</details>

<details><summary>29. Profil merkezini Lagrange'sız nasıl gösterirsin?</summary>
Cauchy–Schwarz: Σuᵢᵀm = (Σuᵢ)ᵀm ≤ ‖Σuᵢ‖, eşitlik m ∥ Σuᵢ.</details>

<details><summary>30. İki yöntem ne zaman çakışır?</summary>
Tüm rᵢ eşitse: ‖xᵢ − xⱼ‖² = 2r²(1 − cos); birim satırlarda merkezleri yeniden normalize edilen K-means = küresel
K-means.</details>

<details><summary>31. Normalize tabloda sklearn KMeans neden hâlâ doğru yöntem değil?</summary>
Merkezleri normalize etmez; ‖u − μ‖² merkez normlarına bağlı; atama kosinüsle birebir değil. Sadece referans.</details>

<details><summary>32. Küresel k-means'in iki adımı J_prof'u neden artırmaz?</summary>
Atama: her terim ayrı minimize. Güncelleme: Cauchy–Schwarz ile her küme için maksimum kosinüs toplamı.</details>

<details><summary>33. Bu monotonluk neyi garanti etmez?</summary>
Global minimumu, benzersizliği, doğru K'yı; başlatmaya bağlı → yeniden başlatma.</details>

## E. Sonuçlar ve savunma

<details><summary>34. Naif sonucun üç sayısı?</summary>
%87 tek küme (FAFB K=25), ARI 0,003 (rastgele 0,000), seed uyumu 0,90.</details>

<details><summary>35. Normalize ile fark ve istatistiksel destek?</summary>
0,179 / 0,161 vs 0,003; bootstrap aralıkları örtüşmüyor.</details>

<details><summary>36. Raporun açıkça yazdığı üç zayıf nokta?</summary>
K=200'de ham ARI yükselişi; MaleCNS K=25'te rescale = seed uyumu; norm kümeler de boyut taşıyor; null çıktı
profilini koruyor; sabit set boyut-seçimli; lock note onayı gelmeden koşu.</details>

<details><summary>37. Ham null ≈ ham gerçek ne anlatır?</summary>
Ham KMeans'in yakaladığı, partnerler rastgeleleşince de kalan şey: boyut/derece. Etiket bilgisi taşımıyor.</details>

<details><summary>38. Kapanış cümlesi?</summary>
"The naive result does not say that modules are weak; it says that the method measured size."</details>

<details><summary>39. Week 11'de hemilineage ile tohumlama neden deviation?</summary>
Brif cell-type etiketleri diyor; cell type kısmen bağlantıdan tanımlı → modelin içine cevabı koymak olur.</details>

<details><summary>40. Hangi uzantıyı seçerdin ve neden?</summary>
(c) profil vs büyüklük modüllerinin FAFB↔MaleCNS tekrarlanabilirliği: brifin "yayınlanabilir sonuç"una doğrudan
cevap, altyapı hazır. (Bkz. 09.)</details>
