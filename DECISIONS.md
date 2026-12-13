# Qərar Jurnalı (Architecture & Modeling Decisions)

Tələbə: Nihad Qurbanlı · ID: 2026201121 · Qrup: M656a5 · Domen: Kinoteatr

## 1. Fakt cədvəlinin dənəvərliyi (Granularity)
- Seçilmiş qərar: `fact_ticket_sales` cədvəlində 1 sətir = 1 bilet alışı əməliyyatı (`event_id`).
- Rədd edilən alternativ: Günlük və ya aylıq aqreqasiya olunmuş fakt cədvəli.
- Səbəb: Aqreqasiya olunmuş fakt cədvəli fərdi tamaşaçı səviyyəsində SCD Type 2 tarixçəsini və film üzrə detallı top-3 analizini itirərdi. Ən atomar səviyyəni saxlamaq istənilən ölçü üzrə sonradan qruplaşdırmaya imkan verir.

## 2. Surrogate Key istifadəsi
- Seçilmiş qərar: Bütün dimension cədvəllərində süni integer açarlar (`person_sk`, `item_sk`, `branch_sk` sequence ilə; `date_key` isə `YYYYMMDD` formatında) istifadə edildi.
- Rədd edilən alternativ: CSV-dən gələn `person_id` və ya mətn tipli `branch_name` sütunlarının birbaşa `PRIMARY KEY` / `FOREIGN KEY` kimi istifadəsi.
- Səbəb: SCD Type 2 zamanı eyni `person_id` bir neçə versiyada təkrarlandığı üçün `PRIMARY KEY` ola bilməz. Bundan əlavə, `INTEGER` surrogate key-lər mətn (`VARCHAR`) join-larına nisbətən daha sürətlidir və mənbə sistemin ID dəyişikliklərindən data warehouse-u izolyasiya edir.

## 3. SCD Tipi (Slowly Changing Dimension)
- Seçilmiş qərar: `dim_person` cədvəlində SCD Type 2 (`valid_from`, `valid_to`, `is_current`) tətbiq edildi; `fact_ticket_sales.person_sk` hadisə tarixinə (`event_date BETWEEN valid_from AND valid_to`) görə bağlandı.
- Rədd edilən alternativ: SCD Type 1 (mövcud sətrin üzərindən yazılması).
- Səbəb: SCD Type 1 tamaşaçının əvvəlki filial və abunəlik tarixçəsini silir və keçmiş gəlirləri səhvən yeni filiala aid edir (`05e` sorğusunda Nəsimi filialında `+4148.44`, Yasamalda `-3302.27`, Nərimanovda `-846.17` fərq yarandığı sübut olundu). SCD Type 2 tarixi dəqiqliyi qoruyur və ehtiyac olduqda `is_current = TRUE` filtri ilə cari vəziyyəti də verir.

## 4. Verilənlər bazası seçimi
- Seçilmiş qərar: Lokal DuckDB (`duckdb-engine` + `SQLAlchemy`).
- Rədd edilən alternativ: Ayrı server tələb edən PostgreSQL instansiyası.
- Səbəb: Sütun-əsaslı (columnar) OLAP mühərriki kimi analitik aqreqasiyaları sürətli icra edir, əlavə server quraşdırması tələb etmir, `range()` ilə tək sorğuda `dim_date` yaradılmasını və `QUALIFY` sintaksisini dəstəkləyir.