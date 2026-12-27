"""Şablonu doldurur ve dosyayı geri okur."""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

OFFSHORE, LEAVE = "Offshore", "İzin Günleri ( 1 & 0.5)"


def create_sample_template(path):
    wb = Workbook()
    ws = wb.active
    ws.append(["Resource", "Onsite / Offshore", *range(1, 32)])
    ws.append(["Örnek Kullanıcı", "Onsite"])
    ws.append([None, OFFSHORE])
    ws.append([None, LEAVE])
    for row in ws.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", bold=cell.row == 1)
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="56D3EF")
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 26
    wb.save(path)


def _layout(ws):
    cols = {c.value: c.column for c in ws[1] if isinstance(c.value, int)}
    rows = {ws.cell(r, 2).value: r for r in range(2, ws.max_row + 1)}
    if sorted(cols) != list(range(1, 32)) or OFFSHORE not in rows or LEAVE not in rows:
        raise ValueError("Şablon beklenen düzende değil")
    return cols, rows[OFFSHORE], rows[LEAVE]


def fill(template, output, values):
    wb = load_workbook(template)
    ws = wb.active
    cols, off_row, leave_row = _layout(ws)
    for day, col in cols.items():
        ws.cell(off_row, col).value, ws.cell(leave_row, col).value = values.get(day, (None, None))
    wb.save(output)


def read(path):
    ws = load_workbook(path).active
    cols, off_row, leave_row = _layout(ws)
    return {d: (ws.cell(off_row, c).value, ws.cell(leave_row, c).value) for d, c in cols.items()}
