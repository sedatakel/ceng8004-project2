# 10. Kod haritası — hangi dosya ne yapar, hangi sayı nereden gelir

Repo: `github.com/sedatakel/ceng8004-project2` (etiket `week9` = teslim edilen durum).

## Klasörler

| Yol | İçerik |
|---|---|
| `config.py` | Grup sabitleri v0.2.0 (sürümler, şema, süper sınıf değerleri). **Değiştirilmez.** |
| `eda_shared/` | Grup ortak paketi v0.2.0: `corrections.py` (6 düzeltme), `eda_helpers.py`, `randomiser.py` (Maslov–Sneppen), `neuropils_provisional.csv`, 49 test. **Değiştirilmez.** |
| `src/` | Bizim kod (aşağıda) |
| `notebooks/eda_B.ipynb` | EDA B'nin tüm figür ve tabloları |
| `notebooks/week9_naive.ipynb` | Week 9: ayarları yazdırır, setleri gösterir, bir bölümlemeyi yeniden fit edip doğrular, tablolar/figürler/rapor |
| `reports/` | `eda_B.md`, `step0_v0.2.0.*`, `lock_note/`, `week9/` |
| `figures/eda/`, `figures/week9/` | Figürler |
| `tests/test_week9.py` | 6 sentetik test (argümanın küçük kanıtları) |
| `data/` | Önbellek ve ham veri — **git dışı** (`.gitignore`), bu makinede yok |

## `src/` modülleri

| Modül | Ne yapar |
|---|---|
| `cache.py`, `schema.py`, `validate.py` | Önbellek yolları, şema, tablo doğrulama |
| `fetch_fafb.py` | FAFB indir/yükle; düzeltmeler: `map_super_class` → `align_to_proofread` → `region_from_counts` → `add_nt_type_corrected` |
| `fetch_malecns.py` | MaleCNS; `load_brain()` = beyin kısmı (`malecns_brain_part`) |
| `populations.py` | Merkezi popülasyon (`~is_optic & bölge bilinen`) |
| `step0.py` | Step 0 raporu |
| `eda_b.py`, `plotting.py` | EDA B hesapları ve çizim |
| `lock_evidence.py`, `addendum_evidence.py` | Lock note ve addendum sayıları (JSON) |
| `week9.py` | **Week 9 hattı** (aşağıda) |
| `week9_figures.py` | Figürler + `summary_*.csv` |
| `week9_report.py` | Rapor sayıları (`numbers.typ/json`), betimsel boyut analizi, rapor ve slayt PDF'leri (Typst) |

## `src/week9.py` içinde

| Fonksiyon / sabit | Rol |
|---|---|
| `CRITERIA`, `HEADLINE`, `K_GRID`, `SEEDS`, `KMEANS`, `TABLES`, `LABELS`, `NOT_A_HEMILINEAGE`, `MIRROR_SIGMA`, `CROSS` | Kilitli ayarların hepsi dosyanın başında |
| `long_counts` | DuckDB: edges × edgeroi × nöropil eşlemesi → (nöron, yön, nöropil) sinaps toplamı, her kriter için |
| `matrix` | Uzun tablo → ham matris (in_/out_ sütunları) |
| `normalise` | Her yarı / toplamı, sonra birim uzunluk |
| `transform` | raw / raw_z / norm |
| `build(ds)` | Tabloları, setleri, katmanları kurar (`folds_<ds>.csv`, `info_<ds>.json`) |
| `size_mi`, `label_scores`, `random_partition`, `bootstrap` | Metrikler (bkz. bölüm 5) |
| `fit` | `KMeans(**KMEANS, n_clusters=K, random_state=seed)` |
| `Store`, `results()` | `reports/week9/results.jsonl`'e satır satır yazma, kaldığı yerden devam |
| `run_block` | Bir blok için K × seed döngüsü |
| `null_features` | Rastgele ağdan özellikleri yeniden kurar |
| `run(datasets)` | Tüm bloklar: headline, sweep_fixed, sweep_own, cross, null, rescale |
| `shared_neuropils` | τ10'da iki veri setinde kullanılan 39 nöropil |

## Sayı → kaynak

| Raporda | Dosya |
|---|---|
| Tablo 1, ARI/NMI, en büyük küme | `summary_headline.csv` |
| Bootstrap aralıkları, rastgele bölüm | `summary_headline_bootstrap_random.csv` |
| Null | `summary_null.csv` |
| Rescale | `summary_rescale.csv`; seed uyumu `summary_seed_agreement.csv` |
| Dev küme medyan boyutu, MI/H(küme) | `summary_size_profile.csv` |
| Tarama | `summary_sweep_fixed.csv`, `summary_sweep_own.csv` |
| Çapraz | `summary_cross_primary.csv`, `summary_cross_check.csv` |
| σ (ayna ikiz) | `reports/lock_note/addendum_evidence.json` |
| %56 (B5) | `reports/eda_B_numbers.json` |
| Tüm rapor sayıları tek yerde | `reports/week9/report/numbers.json` |

## Yeniden üretim (veri olan makinede)
```bash
uv sync && uv run pytest eda_shared/tests tests       # 55 test
uv run python -m src.week9 build                       # ~15 dk
uv run python -m src.week9 run fafb & uv run python -m src.week9 run malecns   # ~4 saat
uv run python -m src.week9_figures && uv run python -m src.week9_report
```
Veri olmayan makinede: kodu okuyabilir, testleri (`tests/test_week9.py` sentetik) ve `study/toy/` deneyini
çalıştırabilirsin. `pytest tests` için repo bağımlılıkları gerekir (`uv sync`); veri gerekmez.
