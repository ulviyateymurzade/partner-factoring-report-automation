"""Avtomatik hesabat: CSV -> yoxlama -> SQLite -> formatlı Excel."""
import logging
import sqlite3
from pathlib import Path
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
log = logging.getLogger("etl")


def extract():
    return {n: pd.read_csv(ROOT / "data" / f"{n}.csv") for n in ("partners", "contracts", "schedule")}


def validate(t):
    """Səhv məlumat varsa hesabat yaradılmır."""
    c, s = t["contracts"], t["schedule"]
    checks = {
        "contract_id unikaldır": c["contract_id"].is_unique,
        "məbləğlər müsbətdir": (c["amount"] > 0).all() and (s["amount"] > 0).all(),
        "hər partnyor mövcuddur": c["partner_id"].isin(t["partners"]["partner_id"]).all(),
        "qrafik cəmi = müqavilə məbləği":
            ((s.groupby("contract_id")["amount"].sum()
              - c.set_index("contract_id")["amount"]).abs() < 0.01).all(),
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise ValueError(f"Yoxlama uğursuz oldu: {failed}")
    log.info("Bütün %s yoxlama keçdi", len(checks))


def query(tables):
    text = (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8")
    with sqlite3.connect(ROOT / "partner.db") as con:
        for name, df in tables.items():
            df.to_sql(name, con, if_exists="replace", index=False)
        return {b.split("\n", 1)[0].strip(): pd.read_sql(b.split("\n", 1)[1], con)
                for b in text.split("-- name:")[1:]}


def write_excel(results, path):
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, df in results.items():
            df.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="1F4E79")
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 18

        ws = writer.sheets["Partnyorlar"]
        last = ws.max_row
        ws["F1"] = "collection_rate"
        ws["F1"].font = Font(bold=True)
        ws.column_dimensions["F"].width = 18
        for r in range(2, last + 1):
            ws[f"F{r}"] = f"=IFERROR(E{r}/D{r},0)"      # canlı Excel formulu
            ws[f"F{r}"].number_format = "0.0%"
        chart = BarChart()
        chart.title = "Yığım faizi (partnyor üzrə)"
        chart.add_data(Reference(ws, min_col=6, min_row=1, max_row=last), titles_from_data=True)
        chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
        chart.width = 22
        ws.add_chart(chart, "H2")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "etl.log", encoding="utf-8")])
    try:
        tables = extract()
        validate(tables)
        results = query(tables)
        out = ROOT / "reports" / "partner_report_2026-11.xlsx"
        out.parent.mkdir(exist_ok=True)
        write_excel(results, out)
        log.info("Hesabat hazırdır: %s", out.name)
    except Exception:
        log.exception("ETL dayandı")
        raise


if __name__ == "__main__":
    main()
