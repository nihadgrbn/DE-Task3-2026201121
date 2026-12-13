# Həftə 3 — Ulduz Sxemi (Star Schema) və Analitik SQL Hesabatı

- Tələbə: Nihad Qurbanlı
- Tələbə ID: `2026201121`
- Qrup: M656a5
- Domen: Kinoteatr (`tamaşaçı`, `film`, `bilet`)
- Filiallar: Nərimanov, Nəsimi, Yasamal
- Baza mühərriki: DuckDB + SQLAlchemy

## 1. Domenin təhlili və dənəvərlik (Granularity)

Kinoteatr şəbəkəsi Bakının üç filialında (Nərimanov, Nəsimi, Yasamal) tamaşaçılara müxtəlif kateqoriyalı (`A`, `B`, `C`, `D`) filmlər üzrə bilet satışı həyata keçirir. Tamaşaçılar `standart` və ya `premium` abunəlik planı ilə qeydiyyatdan keçir və zamanla qeydiyyatda olduqları filialı və ya abunəlik planını dəyişə bilirlər. Hər bilet alışı zamanı hansı tamaşaçının, hansı filialda, hansı filmə, hansı tarixdə və neçə ədəd bilet aldığı qeydə alınır.

Fact cədvəlinin dənəvərliyi (Granularity): `fact_ticket_sales` cədvəlindəki hər bir sətir konkret bir tamaşaçının, konkret bir tarixdə, konkret bir filialda, konkret bir film üçün etdiyi bir bilet alışı əməliyyatını (`event_id`) təmsil edir.

## 2. Ulduz sxemi (Star Schema) və DDL

Əl ilə çəkilmiş sxem (`screenshots/star_schema_handdrawn.jpg`) və DDL faylı (`schema.sql`) 1 fact (`fact_ticket_sales`) və 4 dimension (`dim_date`, `dim_person`, `dim_item`, `dim_branch`) cədvəlindən ibarətdir. Bütün cədvəllərdə `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE` və `CHECK` (`plan`, `category`, `price > 0`, `quantity > 0`, `total_amount > 0`) məhdudiyyətləri təyin olunmuşdur.

[screenshots/star_schema_handdrawn.jpg]

```mermaid
erDiagram
    dim_date {
        int date_key PK
        date full_date UK
        int year
        int quarter
        int month
        varchar month_name
        int day
        int day_of_week
        boolean is_weekend
    }
    dim_person {
        int person_sk PK
        int person_id
        varchar name
        varchar branch
        varchar plan
        date valid_from
        date valid_to
        boolean is_current
    }
    dim_item {
        int item_sk PK
        int item_id UK
        varchar title
        varchar category
        numeric price
    }
    dim_branch {
        int branch_sk PK
        varchar branch_name UK
    }
    fact_ticket_sales {
        int event_id PK
        int date_key FK
        int person_sk FK
        int item_sk FK
        int branch_sk FK
        int quantity
        numeric unit_price
        numeric total_amount
    }
    dim_date ||--o{ fact_ticket_sales : "date_key"
    dim_person ||--o{ fact_ticket_sales : "person_sk"
    dim_item ||--o{ fact_ticket_sales : "item_sk"
    dim_branch ||--o{ fact_ticket_sales : "branch_sk"
```