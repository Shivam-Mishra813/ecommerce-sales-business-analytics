"""Formulas wali Excel report: data badlo to summary apne aap update."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

from .config import PROCESSED, REPORTS
from .eda import load
from .rfm import ACTIONS

MONEY, PCT, INT = '#,##0;-#,##0', '0.0%', '#,##0'


def sheet(wb, name, header, widths):
    ws = wb.create_sheet(name)
    ws.append(header)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E78")
    for letter, w in zip("ABCDEFGHIJ", widths):
        ws.column_dimensions[letter].width = w
    ws.freeze_panes = "A2"
    return ws


def add(ws, values, formats):
    ws.append(values)
    # ws.max_row har baar poori sheet scan karta hai (slow), isliye current row use karte hain
    for i, f in enumerate(formats[:len(values)], 1):
        c = ws.cell(ws._current_row, i)
        c.font = Font(name="Arial")
        if f:
            c.number_format = f


def main() -> None:
    df = load()
    d = df[df["order_status"] == "Delivered"].copy()
    d["month"] = d["order_date"].dt.strftime("%Y-%m")
    d["first_line"] = (~d["order_id"].duplicated()).astype(int)  # orders ginne ke liye
    rfm = pd.read_csv(PROCESSED / "rfm.csv")

    wb = Workbook()
    wb.remove(wb.active)
    kpi = sheet(wb, "KPIs", ["Metric", "Value"], [30, 20])

    data = sheet(wb, "Data", ["Order ID", "Month", "Category", "City", "Revenue", "Profit", "First Line"],
                 [14, 10, 18, 14, 14, 14, 10])
    cols = ["order_id", "month", "category", "city", "revenue", "profit", "first_line"]
    for row in d[cols].itertuples(index=False):
        add(data, list(row), [None, None, None, None, MONEY, MONEY, INT])
    n = data.max_row
    col = lambda x: f"Data!${x}$2:${x}${n}"

    m = sheet(wb, "RFM", ["Customer ID", "Recency", "Frequency", "Monetary", "R", "F", "M", "Segment"],
              [14, 10, 11, 14, 5, 5, 5, 22])
    for row in rfm[["customer_id", "recency", "frequency", "monetary", "r", "f", "m", "segment"]].itertuples(index=False):
        add(m, list(row), [None, INT, INT, MONEY])
    last = m.max_row

    add(kpi, ["Total Revenue (INR)", f"=SUM({col('E')})"], [None, MONEY])
    add(kpi, ["Total Profit (INR)", f"=SUM({col('F')})"], [None, MONEY])
    add(kpi, ["Total Orders", f"=SUM({col('G')})"], [None, INT])
    add(kpi, ["Total Customers", f"=COUNTA(RFM!A2:A{last})"], [None, INT])
    add(kpi, ["Average Order Value", "=IFERROR(B2/B4,0)"], [None, MONEY])
    add(kpi, ["Profit Margin", "=IFERROR(B3/B2,0)"], [None, PCT])
    add(kpi, ["Repeat Customer Rate", f'=IFERROR(COUNTIF(RFM!C2:C{last},">1")/B5,0)'], [None, PCT])
    add(kpi, ["Note: synthetic data, sirf Delivered orders"], [None])

    for title, column, letter, key in [("Category", "category", "C", "category"),
                                       ("City", "city", "D", "city"), ("Monthly", "month", "B", "month")]:
        ws = sheet(wb, title, [title, "Revenue", "Profit", "Margin"] + (["MoM Growth"] if title == "Monthly" else []),
                   [18, 16, 16, 10, 14])
        keys = sorted(d[key].unique())
        for i, k in enumerate(keys, 2):
            row = [k, f"=SUMIFS({col('E')},{col(letter)},A{i})", f"=SUMIFS({col('F')},{col(letter)},A{i})",
                   f"=IFERROR(C{i}/B{i},0)"]
            if title == "Monthly":
                row.append(f"=IFERROR(B{i}/B{i-1}-1,0)" if i > 2 else None)
            add(ws, row, [None, MONEY, MONEY, PCT, PCT])
        chart = BarChart()
        chart.title, chart.width, chart.height = f"Revenue by {title}", 22, 10
        chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=len(keys) + 1), titles_from_data=True)
        chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=len(keys) + 1))
        chart.roundedCorners = False
        chart.x_axis.delete = chart.y_axis.delete = False
        chart.title.overlay = chart.legend.overlay = False
        ws.add_chart(chart, "G2")

    s = sheet(wb, "Segments", ["Segment", "Customers", "Revenue", "Revenue Share", "Recommended Action"],
              [22, 12, 16, 15, 90])
    for i, (name, action) in enumerate(ACTIONS.items(), 2):
        add(s, [name, f"=COUNTIF(RFM!$H$2:$H${last},A{i})",
                f"=SUMIFS(RFM!$D$2:$D${last},RFM!$H$2:$H${last},A{i})",
                f"=IFERROR(C{i}/SUM($C$2:$C$7),0)", action], [None, INT, MONEY, PCT, None])
        s[f"E{i}"].alignment = Alignment(wrap_text=True)

    REPORTS.mkdir(exist_ok=True)
    wb.save(REPORTS / "ecommerce_report.xlsx")
    print("Excel: reports/ecommerce_report.xlsx")


if __name__ == "__main__":
    main()
