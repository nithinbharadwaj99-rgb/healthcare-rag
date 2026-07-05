import os
from datetime import datetime

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

EXPORT_DIR = "exports"

_THIN_SIDE = Side(style="thin", color="B7B7B7")
_CELL_BORDER = Border(left=_THIN_SIDE, right=_THIN_SIDE, top=_THIN_SIDE, bottom=_THIN_SIDE)
_COLUMN_WIDTHS = {"Question": 32, "Record Type": 14, "Patient": 20, "Department": 16, "Status": 12}


def _parse_fields(content):
    """Turn a source document's 'Key: Value' lines into a dict."""
    fields = {}
    for line in content.splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            fields[key.strip()] = value.strip()
    return fields


class QueryExporter:
    """Logs each query's retrieved source records to an Excel and a PDF file, one row per record."""

    def __init__(self):
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.excel_path = os.path.join(EXPORT_DIR, f"query_log_{timestamp}.xlsx")
        self.pdf_path = os.path.join(EXPORT_DIR, f"query_log_{timestamp}.pdf")
        self.rows = []

    def log(self, question, sources):
        """Append one row per retrieved source document and refresh both export files."""
        for doc in sources:
            row = {"Question": question, "Record Type": doc.metadata.get("type", "")}
            row.update(_parse_fields(doc.page_content))
            self.rows.append(row)

        self._write_excel()
        self._write_pdf()

    def _dataframe(self):
        return pd.DataFrame(self.rows).fillna("")

    def _write_excel(self):
        df = self._dataframe()
        headers = list(df.columns)

        wb = Workbook()
        ws = wb.active
        ws.title = "Queries"

        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.border = _CELL_BORDER
            cell.alignment = Alignment(vertical="center")

        for record in df.itertuples(index=False):
            ws.append(list(record))

        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
            for cell in row:
                cell.border = _CELL_BORDER
                cell.alignment = Alignment(vertical="center")

        question_col = headers.index("Question") + 1
        group_start = 2
        for r in range(3, ws.max_row + 2):
            current = ws.cell(row=r, column=question_col).value if r <= ws.max_row else None
            previous = ws.cell(row=r - 1, column=question_col).value
            if current != previous:
                if r - 1 > group_start:
                    ws.merge_cells(start_row=group_start, start_column=question_col, end_row=r - 1, end_column=question_col)
                    merged_cell = ws.cell(row=group_start, column=question_col)
                    merged_cell.font = Font(bold=True, size=14)
                    merged_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                group_start = r

        for i, header in enumerate(headers, start=1):
            ws.column_dimensions[get_column_letter(i)].width = _COLUMN_WIDTHS.get(header, 16)

        wb.save(self.excel_path)

    def _write_pdf(self):
        df = self._dataframe()
        headers = list(df.columns)
        values = df.values.tolist()
        question_col = headers.index("Question")

        styles = getSampleStyleSheet()
        cell_style = styles["BodyText"]
        cell_style.fontSize = 7
        question_style = ParagraphStyle(
            "QuestionCell", parent=cell_style, fontSize=11, fontName="Helvetica-Bold", alignment=TA_CENTER
        )

        groups = []
        start = 0
        for i in range(1, len(values) + 1):
            if i == len(values) or values[i][question_col] != values[start][question_col]:
                groups.append((start, i - 1))
                start = i

        def group_of(row_idx):
            return next(g for g in groups if g[0] <= row_idx <= g[1])

        header_row = [Paragraph(f"<b>{col}</b>", cell_style) for col in headers]
        body_rows = []
        for row_idx, row in enumerate(values):
            rendered = []
            for col_idx, value in enumerate(row):
                if col_idx == question_col:
                    is_first_in_group = row_idx == group_of(row_idx)[0]
                    rendered.append(Paragraph(str(value), question_style) if is_first_in_group else "")
                else:
                    rendered.append(Paragraph(str(value), cell_style))
            body_rows.append(rendered)

        page_width, _ = landscape(letter)
        question_width = 1.8 * inch
        other_width = (page_width - inch - question_width) / max(len(headers) - 1, 1)
        col_widths = [question_width if i == question_col else other_width for i in range(len(headers))]

        doc = SimpleDocTemplate(self.pdf_path, pagesize=landscape(letter))
        table = Table([header_row] + body_rows, repeatRows=1, colWidths=col_widths)

        style_commands = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]
        for start, end in groups:
            table_start, table_end = start + 1, end + 1
            if table_end > table_start:
                style_commands.append(("SPAN", (question_col, table_start), (question_col, table_end)))
            style_commands.append(("ALIGN", (question_col, table_start), (question_col, table_end), "CENTER"))

        table.setStyle(TableStyle(style_commands))

        story = [Paragraph("Healthcare RAG Query Log", styles["Title"]), Spacer(1, 0.3 * inch), table]
        doc.build(story)
