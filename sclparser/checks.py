"""Consistency checks an engineer would otherwise do by eye."""

from __future__ import annotations

import re

import pandas as pd

from .parser import SCLModel

COLUMNS = ["Severity", "Check", "Where", "Detail"]


def _row(sev, check, where, detail):
    return {"Severity": sev, "Check": check, "Where": where, "Detail": detail}


def _mac_int(mac: str) -> int | None:
    h = re.sub(r"[^0-9A-Fa-f]", "", mac or "")
    return int(h, 16) if len(h) == 12 else None


GOOSE_MAC_LOW, GOOSE_MAC_HIGH = 0x010CCD010000, 0x010CCD0101FF  # IEC 61850-8-1 recommended range


def run_checks(m: SCLModel) -> pd.DataFrame:
    out = []

    # 1. Duplicate IP addresses
    ips = m.ieds[m.ieds["IP"] != ""]
    for ip, grp in ips.groupby("IP"):
        if grp["IED"].nunique() > 1:
            out.append(_row("ERROR", "Duplicate IP address", ip, ", ".join(grp["IED"].unique())))

    # 2. Duplicate GOOSE MAC / APPID
    for col, label in (("MAC", "Duplicate GOOSE MAC address"), ("APPID", "Duplicate GOOSE APPID")):
        g = m.goose[m.goose[col] != ""]
        for val, grp in g.groupby(g[col].str.upper()):
            if len(grp) > 1:
                out.append(_row("ERROR", label, val, ", ".join(grp["IED"] + "/" + grp["GoCB"])))

    # 3. MAC outside the recommended GOOSE multicast range
    for _, g in m.goose.iterrows():
        v = _mac_int(g["MAC"])
        if g["MAC"] and (v is None or not GOOSE_MAC_LOW <= v <= GOOSE_MAC_HIGH):
            out.append(_row("WARNING", "GOOSE MAC outside 01-0C-CD-01-00-00…01-FF",
                            f"{g['IED']}/{g['GoCB']}", g["MAC"]))

    # 4. GoCB with no communication address, and addresses with no GoCB
    for _, g in m.goose[~m.goose["_has_comm"].astype(bool)].iterrows():
        out.append(_row("ERROR", "GOOSE block has no Communication/GSE address",
                        f"{g['IED']}/{g['LD']}/{g['GoCB']}", "Subscribers cannot receive it"))
    for ied, ld, cb in m.extra.get("orphan_gse", []):
        out.append(_row("WARNING", "GSE address with no matching GOOSE block", f"{ied}/{ld}/{cb}",
                        "Left over from a deleted or renamed block?"))

    # 5. Control blocks pointing at datasets that do not exist
    ds_keys = set(zip(m.datasets["IED"], m.datasets["LD"], m.datasets["Dataset"]))
    for frame, kind, name_col in ((m.goose, "GOOSE", "GoCB"), (m.reports, "Report", "RCB")):
        for _, r in frame.iterrows():
            if r["Dataset"] and (r["IED"], r["LD"], r["Dataset"]) not in ds_keys:
                out.append(_row("ERROR", f"{kind} block references a missing dataset",
                                f"{r['IED']}/{r['LD']}/{r[name_col]}", r["Dataset"]))

    # 6. Subscriptions that cannot be satisfied
    for _, s in m.subscriptions.iterrows():
        where = f"{s['Subscriber']} ← {s['Publisher']}"
        if s["Status"] == "PUBLISHER MISSING":
            out.append(_row("ERROR", "Subscribed to an IED that is not in the file", where,
                            f"{s['Signal']} → {s['Internal address'] or '(no intAddr)'}"))
        elif s["Status"] == "NOT IN ANY GOOSE DATASET":
            out.append(_row("WARNING", "Subscribed signal is not published by GOOSE", where, s["Signal"]))

    # 7. Datasets no control block uses (informational)
    used = set(zip(m.goose["IED"], m.goose["LD"], m.goose["Dataset"])) | \
        set(zip(m.reports["IED"], m.reports["LD"], m.reports["Dataset"]))
    for key in sorted(ds_keys - used):
        out.append(_row("INFO", "Dataset not used by any GOOSE or report block", "/".join(key), ""))

    order = {"ERROR": 0, "WARNING": 1, "INFO": 2}
    df = pd.DataFrame(out, columns=COLUMNS)
    return df.sort_values("Severity", key=lambda s: s.map(order), kind="stable").reset_index(drop=True)
