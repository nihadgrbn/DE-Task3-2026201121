from sqlalchemy import create_engine, text

DB_FILE = "cinema_dw.duckdb"


def search_branch_vulnerable(conn, branch_input: str):
    """ZƏİF VERSİYA: sətir birləşdirmə (string concatenation) — SQL Injection-a açıqdır."""
    raw_sql = f"""
        SELECT b.branch_name, COUNT(f.event_id) AS event_count, ROUND(SUM(f.total_amount), 2) AS revenue
        FROM fact_ticket_sales f
        JOIN dim_branch b ON b.branch_sk = f.branch_sk
        WHERE b.branch_name = '{branch_input}'
        GROUP BY b.branch_name
        ORDER BY b.branch_name
    """
    return conn.execute(text(raw_sql)).fetchall()


def search_branch_safe(conn, branch_input: str):
    """TƏHLÜKƏSİZ VERSİYA: parametrli sorğu — istifadəçi girişi yalnız mətn dəyəri kimi oxunur."""
    safe_sql = text("""
        SELECT b.branch_name, COUNT(f.event_id) AS event_count, ROUND(SUM(f.total_amount), 2) AS revenue
        FROM fact_ticket_sales f
        JOIN dim_branch b ON b.branch_sk = f.branch_sk
        WHERE b.branch_name = :branch_name
        GROUP BY b.branch_name
        ORDER BY b.branch_name
    """)
    return conn.execute(safe_sql, {"branch_name": branch_input}).fetchall()


def main() -> None:
    engine = create_engine(f"duckdb:///{DB_FILE}")
    normal_input = "Nərimanov"
    injection_payload = "' OR '1'='1"

    with engine.connect() as conn:
        print("1) Normal giriş ('Nərimanov') — Zəif funksiya:")
        print("  ", search_branch_vulnerable(conn, normal_input))

        print("\n2) SQL Injection (\"' OR '1'='1\") — ZƏİF funksiya (BÜTÜN filiallar sızır!):")
        for row in search_branch_vulnerable(conn, injection_payload):
            print("  ", row)

        print("\n3) Normal giriş ('Nərimanov') — Təhlükəsiz (parametrli) funksiya:")
        print("  ", search_branch_safe(conn, normal_input))

        print("\n4) Eyni SQL Injection (\"' OR '1'='1\") — TƏHLÜKƏSİZ funksiya (bloklandı, 0 sətir):")
        print("  ", search_branch_safe(conn, injection_payload))


if __name__ == "__main__":
    main()