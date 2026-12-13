# Süni İntellekt İstifadəsi (AI Usage Disclosure)

Tələbə: Nihad Qurbanlı · ID: 2026201121 · Qrup: M656a5

Bu tapşırıq zamanı Gemini köməkçi kimi aşağıdakı mərhələlərdə istifadə olunmuşdur:

1. Star Schema dizaynı: 1 fact + 4 dimension strukturunun yoxlanması və Mermaid `erDiagram` sintaksisinin tərtibi.

2. ETL və SCD Type 2 strukturu: `SQLAlchemy` ilə parametrli yükləmə (`load_data.py`), DuckDB `range()` ilə `dim_date` yaradılması və `apply_scd2.py`-da kənar halların (sıralama, dəyişikliksiz sətirlərin skip edilməsi, FK yenidən bağlanması) nəzərə alınması.

3. Analitik SQL və təhlükəsizlik: `CTE`, `DENSE_RANK`/`QUALIFY`, `LAG`, anti-join, SCD 2 vs SCD 1 müqayisə sorğuları və lokal SQL Injection nümunəsinin strukturlaşdırılması.

4. Sənədləşmə: `REPORT.md` və `DECISIONS.md` strukturunun təşkili.

Bütün kodlar, SQL sorğuları və nəticələr öz lokal mühitimdə (`ID: 2026201121`) icra edilmiş, rəqəmlər birbaşa yoxlanmış, ulduz sxemi kağızda əl ilə çəkilmişdir. Yazılan bütün sorğuların işləmə məntiqi mənimsənilmişdir və şifahi müdafiədə yerində dəyişiklik etməyə hazıram.