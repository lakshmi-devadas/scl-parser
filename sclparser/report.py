"""Excel workbook with one sheet per inventory table."""

from __future__ import annotations

from io import BytesIO

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .parser import SCLModel, goose_matrix

SEVERITY_FILL = {"ERROR": "FFC9C9", "WARNING": "FFE8CC", "INFO": "E7F5FF"}
STATUS_FILL = {"OK": "D3F9D8", "PUBLISHER MISSING": "FFC9C9", "NOT IN ANY GOOSE DATASET": "FFE8CC"}


def summary_table(m: SCLModel, checks: pd.DataFrame) -> pd.DataFrame:
    rows = [
        ("File ID", m.header.get("id", "")), ("Edition", m.header.get("edition", "")),
        ("Header version / revision", f"{m.header.get('version', '')} / {m.header.get('revision', '')}"),
        ("Tool", m.header.get("toolID", "")),
        ("IEDs", m.ieds["IED"].nunique()), ("Logical devices", m.logical_nodes[["IED", "LD"]].drop_duplicates().shape[0]),
        ("Logical nodes", len(m.logical_nodes)),
        ("Datasets", m.datasets[["IED", "LD", "Dataset"]].drop_duplicates().shape[0]),
        ("GOOSE control blocks", len(m.goose)), ("Report control blocks", len(m.reports)),
        ("GOOSE subscriptions (ExtRef)", len(m.subscriptions)),
        ("Errors", int((checks["Severity"] == "ERROR").sum())),
        ("Warnings", int((checks["Severity"] == "WARNING").sum())),
    ]
    return pd.DataFrame(rows, columns=["Item", "Value"])


def excel_bytes(m: SCLModel, checks: pd.DataFrame) -> bytes:
    sheets = {
        "Summary": summary_table(m, checks),
        "Checks": checks,
        "IEDs": m.ieds,
        "GOOSE": m.goose.drop(columns=["_has_comm"]),
        "Subscriptions": m.subscriptions,
        "GOOSE matrix": goose_matrix(m).reset_index().rename(columns={"Publisher": "Publisher \\ Subscriber"}),
        "Datasets": m.datasets,
        "Reports": m.reports,
        "Logical nodes": m.logical_nodes,
    }
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xl:
        for name, df in sheets.items():
            df.to_excel(xl, sheet_name=name, index=False)
        for ws in xl.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True)
            for col in ws.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in col) + 2
                ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(width, 8), 50)
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
        _colour(xl.book["Checks"], checks, "Severity", SEVERITY_FILL)
        _colour(xl.book["Subscriptions"], m.subscriptions, "Status", STATUS_FILL)
    return buf.getvalue()


def _colour(ws, df, col, fills):
    if df.empty or col not in df.columns:
        return
    idx = list(df.columns).index(col)
    for row in ws.iter_rows(min_row=2):
        fill = fills.get(row[idx].value)
        if fill:
            for c in row:
                c.fill = PatternFill("solid", fgColor=fill)
