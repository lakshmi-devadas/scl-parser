"""Streamlit app: IEC 61850 SCL file → engineering inventory.

Run locally:  streamlit run app.py
"""

from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from sclparser.checks import run_checks
from sclparser.parser import goose_matrix, parse
from sclparser.report import excel_bytes, summary_table

DEMO = Path(__file__).parent / "sample" / "demo_substation.scd"

st.set_page_config(page_title="SCL Parser", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Parsing SCL…")
def load(data: bytes):
    model = parse(data)
    return model, run_checks(model)


st.title("⚡ SCL Parser")
st.write("Turn an IEC 61850 **SCD / CID / ICD** file into an engineering inventory: IEDs and IP addresses, "
         "GOOSE publishers and subscribers, datasets and report blocks, with consistency checks and an Excel export.")

with st.sidebar:
    st.header("Input")
    up = st.file_uploader("Upload an SCL file", type=["scd", "cid", "icd", "iid", "ssd", "xml"])
    use_demo = st.toggle("Use demo substation", value=up is None,
                         help="A fictional 33/11 kV substation with 6 IEDs and two planted errors")
    st.caption("Files are processed in memory and not stored. Do not upload files you are not allowed to share.")

if up is not None and not use_demo:
    raw, label = up.getvalue(), up.name
elif use_demo:
    raw, label = DEMO.read_bytes(), "demo_substation.scd (fictional)"
else:
    st.info("Upload an SCL file or switch on the demo substation.")
    st.stop()

try:
    model, checks = load(raw)
except Exception as exc:  # malformed XML, wrong root element, etc.
    st.error(f"Could not read {label}: {exc}")
    st.stop()

st.caption(f"File: **{label}** · {model.header.get('edition', '')} · Header ID `{model.header.get('id', '')}`")

errors = int((checks["Severity"] == "ERROR").sum())
warnings = int((checks["Severity"] == "WARNING").sum())
c = st.columns(5)
c[0].metric("IEDs", model.ieds["IED"].nunique())
c[1].metric("GOOSE blocks", len(model.goose))
c[2].metric("Subscriptions", len(model.subscriptions))
c[3].metric("Errors", errors)
c[4].metric("Warnings", warnings)

st.download_button("Download Excel inventory", excel_bytes(model, checks),
                   file_name=f"{Path(label.split(' ')[0]).stem}_inventory.xlsx",
                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")

tabs = st.tabs(["Checks", "IEDs", "GOOSE", "Subscriptions", "GOOSE matrix", "Datasets", "Reports", "Logical nodes"])

SEV_STYLE = {"ERROR": "background-color: rgba(201,42,42,.22)", "WARNING": "background-color: rgba(232,89,12,.20)",
             "INFO": "background-color: rgba(28,126,214,.12)"}
STATUS_STYLE = {"OK": "background-color: rgba(43,138,62,.18)", "PUBLISHER MISSING": SEV_STYLE["ERROR"],
                "NOT IN ANY GOOSE DATASET": SEV_STYLE["WARNING"]}

with tabs[0]:
    if checks.empty:
        st.success("No problems found.")
    else:
        st.dataframe(checks.style.map(lambda v: SEV_STYLE.get(v, ""), subset=["Severity"]),
                     use_container_width=True, hide_index=True)
    with st.expander("What is checked"):
        st.markdown("""
- Duplicate IP addresses, duplicate GOOSE MAC addresses and APPIDs
- GOOSE MAC addresses outside the IEC 61850-8-1 recommended range `01-0C-CD-01-00-00` to `01-0C-CD-01-01-FF`
- GOOSE blocks with no `Communication/GSE` address, and addresses with no block
- GOOSE and report blocks that reference a dataset that does not exist
- Subscriptions (`ExtRef`) to IEDs that are not in the file, or to signals no GOOSE dataset carries
- Datasets no control block uses (information only)
""")

with tabs[1]:
    st.dataframe(model.ieds, use_container_width=True, hide_index=True)

with tabs[2]:
    st.dataframe(model.goose.drop(columns=["_has_comm"]), use_container_width=True, hide_index=True)

with tabs[3]:
    s = model.subscriptions
    if s.empty:
        st.info("No GOOSE subscriptions (ExtRef) in this file.")
    else:
        st.dataframe(s.style.map(lambda v: STATUS_STYLE.get(v, ""), subset=["Status"]),
                     use_container_width=True, hide_index=True)

with tabs[4]:
    mx = goose_matrix(model)
    if mx.empty:
        st.info("No GOOSE subscriptions to show.")
    else:
        st.caption("Rows publish, columns subscribe. Each cell is the number of GOOSE signals exchanged. "
                   "⚠ marks an IED that is referenced but not defined in the file.")
        known = set(model.ieds["IED"])
        label = lambda n: n if n in known else f"⚠ {n} (missing)"
        text = [[str(v) if v else "" for v in row] for row in mx.values]
        fig = go.Figure(go.Heatmap(
            z=mx.values, x=[label(c) for c in mx.columns], y=[label(r) for r in mx.index],
            text=text, texttemplate="%{text}",
            colorscale=[[0, "rgba(0,0,0,0)"], [0.001, "#ffd8a8"], [1, "#e8590c"]], showscale=False,
            hovertemplate="%{y} → %{x}: %{z} signal(s)<extra></extra>", xgap=2, ygap=2))
        fig.update_layout(height=120 + 42 * len(mx.index), margin=dict(l=10, r=10, t=30, b=10),
                          xaxis=dict(title="Subscriber", side="top"), yaxis=dict(title="Publisher", autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)

with tabs[5]:
    st.dataframe(model.datasets, use_container_width=True, hide_index=True)

with tabs[6]:
    st.dataframe(model.reports, use_container_width=True, hide_index=True)

with tabs[7]:
    st.dataframe(model.logical_nodes, use_container_width=True, hide_index=True)

with st.expander("Summary"):
    st.dataframe(summary_table(model, checks), use_container_width=True, hide_index=True)

st.caption("For engineering review and learning. The demo file is fictional. Always confirm against the "
           "configuration tool and vendor documentation.")
