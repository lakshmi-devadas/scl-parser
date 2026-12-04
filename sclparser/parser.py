"""Parse IEC 61850 SCL files (SCD, CID, ICD, IID) into pandas tables.

Works with Edition 1 and Edition 2 files: both use the namespace
http://www.iec.ch/61850/2003/SCL. Files without a namespace are accepted too.
Only the parts needed for an engineering inventory are read; DataTypeTemplates are ignored.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
from lxml import etree

SCL_NS = "http://www.iec.ch/61850/2003/SCL"


@dataclass
class SCLModel:
    header: dict
    ieds: pd.DataFrame
    logical_nodes: pd.DataFrame
    datasets: pd.DataFrame          # one row per dataset member (FCDA)
    goose: pd.DataFrame             # GSEControl joined with its Communication/GSE address
    reports: pd.DataFrame
    subscriptions: pd.DataFrame     # one row per ExtRef, matched to the publishing GOOSE block
    extra: dict = field(default_factory=dict)


def _ns(root) -> str:
    return f"{{{SCL_NS}}}" if root.tag.startswith(f"{{{SCL_NS}}}") else ""


def _a(el, name, default=""):
    return el.get(name, default) if el is not None else default


def _addr(address_el, ns) -> dict:
    """<Address><P type="IP">…</P>…</Address> → {"IP": "…", …}"""
    if address_el is None:
        return {}
    return {p.get("type"): (p.text or "").strip() for p in address_el.findall(f"{ns}P")}


def _ln_name(prefix: str, ln_class: str, inst: str) -> str:
    return f"{prefix}{ln_class}{inst}"


def _signal(prefix, ln_class, ln_inst, do, da) -> str:
    s = f"{_ln_name(prefix, ln_class, ln_inst)}.{do}"
    return f"{s}.{da}" if da else s


def parse(source) -> SCLModel:
    """Parse a path, bytes, or file-like object."""
    parser = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True, remove_comments=True)
    if isinstance(source, (bytes, bytearray)):
        root = etree.fromstring(bytes(source), parser)
    elif isinstance(source, (str, Path)):
        root = etree.parse(str(source), parser).getroot()
    else:
        root = etree.parse(source, parser).getroot()

    ns = _ns(root)
    if etree.QName(root).localname != "SCL":
        raise ValueError(f"Not an SCL file: root element is <{etree.QName(root).localname}>")

    hdr = root.find(f"{ns}Header")
    header = {
        "id": _a(hdr, "id"), "version": _a(hdr, "version"), "revision": _a(hdr, "revision"),
        "toolID": _a(hdr, "toolID"),
        "edition": "Ed2 (2007)" if root.get("version") == "2007" else "Ed1 (2003)",
    }

    # ---- Communication: IP per access point, GOOSE addresses ----
    ap_addr: dict[tuple[str, str], dict] = {}
    gse_addr: dict[tuple[str, str, str], dict] = {}
    for sn in root.iterfind(f"{ns}Communication/{ns}SubNetwork"):
        for cap in sn.iterfind(f"{ns}ConnectedAP"):
            ied, ap = cap.get("iedName", ""), cap.get("apName", "")
            ap_addr[(ied, ap)] = {**_addr(cap.find(f"{ns}Address"), ns), "SubNetwork": sn.get("name", "")}
            for gse in cap.iterfind(f"{ns}GSE"):
                a = _addr(gse.find(f"{ns}Address"), ns)
                mn, mx = gse.find(f"{ns}MinTime"), gse.find(f"{ns}MaxTime")
                a["MinTime_ms"] = (mn.text or "").strip() if mn is not None else ""
                a["MaxTime_ms"] = (mx.text or "").strip() if mx is not None else ""
                gse_addr[(ied, gse.get("ldInst", ""), gse.get("cbName", ""))] = a

    ied_rows, ln_rows, ds_rows, gcb_rows, rcb_rows, ext_rows = [], [], [], [], [], []

    for ied in root.iterfind(f"{ns}IED"):
        name = ied.get("name", "")
        aps = ied.findall(f"{ns}AccessPoint")
        for ap in aps or [None]:
            ap_name = _a(ap, "name")
            addr = ap_addr.get((name, ap_name), {})
            ied_rows.append({
                "IED": name, "Type": ied.get("type", ""), "Manufacturer": ied.get("manufacturer", ""),
                "Config version": ied.get("configVersion", ""), "Description": ied.get("desc", ""),
                "Access point": ap_name, "SubNetwork": addr.get("SubNetwork", ""),
                "IP": addr.get("IP", ""), "Subnet mask": addr.get("IP-SUBNET", ""),
                "Gateway": addr.get("IP-GATEWAY", ""),
            })

        for ld in ied.iterfind(f".//{ns}LDevice"):
            ld_inst = ld.get("inst", "")
            for ln in [ld.find(f"{ns}LN0"), *ld.findall(f"{ns}LN")]:
                if ln is None:
                    continue
                prefix, cls, inst = ln.get("prefix", ""), ln.get("lnClass", ""), ln.get("inst", "")
                ln_rows.append({"IED": name, "LD": ld_inst, "LN": _ln_name(prefix, cls, inst),
                                "LN class": cls, "LN type": ln.get("lnType", ""), "Description": ln.get("desc", "")})

                for ds in ln.iterfind(f"{ns}DataSet"):
                    members = ds.findall(f"{ns}FCDA")
                    for i, f in enumerate(members, start=1):
                        ds_rows.append({
                            "IED": name, "LD": ld_inst, "Dataset": ds.get("name", ""), "#": i,
                            "Member LD": f.get("ldInst", ""), "Prefix": f.get("prefix", ""),
                            "LN class": f.get("lnClass", ""), "LN inst": f.get("lnInst", ""),
                            "DO": f.get("doName", ""), "DA": f.get("daName", ""), "FC": f.get("fc", ""),
                            "Signal": _signal(f.get("prefix", ""), f.get("lnClass", ""), f.get("lnInst", ""),
                                              f.get("doName", ""), f.get("daName", "")),
                        })
                    if not members:
                        ds_rows.append({"IED": name, "LD": ld_inst, "Dataset": ds.get("name", ""), "#": 0})

                for g in ln.iterfind(f"{ns}GSEControl"):
                    cb = g.get("name", "")
                    a = gse_addr.get((name, ld_inst, cb), {})
                    gcb_rows.append({
                        "IED": name, "LD": ld_inst, "GoCB": cb, "Dataset": g.get("datSet", ""),
                        "GoID (appID)": g.get("appID", ""), "Conf rev": g.get("confRev", ""),
                        "Type": g.get("type", "GOOSE"),
                        "MAC": a.get("MAC-Address", ""), "APPID": a.get("APPID", ""),
                        "VLAN ID": a.get("VLAN-ID", ""), "VLAN priority": a.get("VLAN-PRIORITY", ""),
                        "MinTime (ms)": a.get("MinTime_ms", ""), "MaxTime (ms)": a.get("MaxTime_ms", ""),
                        "_has_comm": bool(a),
                    })

                for r in ln.iterfind(f"{ns}ReportControl"):
                    en = r.find(f"{ns}RptEnabled")
                    rcb_rows.append({
                        "IED": name, "LD": ld_inst, "RCB": r.get("name", ""), "Dataset": r.get("datSet", ""),
                        "Buffered": r.get("buffered", "false"), "Report ID": r.get("rptID", ""),
                        "Conf rev": r.get("confRev", ""), "Integrity period (ms)": r.get("intgPd", ""),
                        "Max clients": _a(en, "max"),
                    })

                for e in ln.iterfind(f"{ns}Inputs/{ns}ExtRef"):
                    if not e.get("iedName"):
                        continue  # Ed2 "later binding" placeholder
                    ext_rows.append({
                        "Subscriber": name, "Sub LD": ld_inst, "Internal address": e.get("intAddr", ""),
                        "Publisher": e.get("iedName", ""), "Pub LD": e.get("ldInst", ""),
                        "Prefix": e.get("prefix", ""), "LN class": e.get("lnClass", ""),
                        "LN inst": e.get("lnInst", ""), "DO": e.get("doName", ""), "DA": e.get("daName", ""),
                        "Service": e.get("serviceType", ""), "srcCBName": e.get("srcCBName", ""),
                        "Signal": _signal(e.get("prefix", ""), e.get("lnClass", ""), e.get("lnInst", ""),
                                          e.get("doName", ""), e.get("daName", "")),
                    })

    ieds = pd.DataFrame(ied_rows, columns=["IED", "Type", "Manufacturer", "Config version", "Description",
                                           "Access point", "SubNetwork", "IP", "Subnet mask", "Gateway"])
    lns = pd.DataFrame(ln_rows, columns=["IED", "LD", "LN", "LN class", "LN type", "Description"])
    datasets = pd.DataFrame(ds_rows, columns=["IED", "LD", "Dataset", "#", "Member LD", "Prefix", "LN class",
                                              "LN inst", "DO", "DA", "FC", "Signal"])
    goose = pd.DataFrame(gcb_rows, columns=["IED", "LD", "GoCB", "Dataset", "GoID (appID)", "Conf rev", "Type",
                                            "MAC", "APPID", "VLAN ID", "VLAN priority", "MinTime (ms)",
                                            "MaxTime (ms)", "_has_comm"])
    reports = pd.DataFrame(rcb_rows, columns=["IED", "LD", "RCB", "Dataset", "Buffered", "Report ID", "Conf rev",
                                              "Integrity period (ms)", "Max clients"])
    subs = pd.DataFrame(ext_rows, columns=["Subscriber", "Sub LD", "Internal address", "Publisher", "Pub LD",
                                           "Prefix", "LN class", "LN inst", "DO", "DA", "Service", "srcCBName",
                                           "Signal"])

    subs = _match_subscriptions(subs, datasets, goose, set(ieds["IED"]))
    goose = _add_subscriber_counts(goose, subs)

    orphan_gse = [k for k in gse_addr if not ((goose["IED"] == k[0]) & (goose["LD"] == k[1]) & (goose["GoCB"] == k[2])).any()]
    return SCLModel(header, ieds, lns, datasets, goose, reports, subs, extra={"orphan_gse": orphan_gse})


def _match_subscriptions(subs: pd.DataFrame, datasets: pd.DataFrame, goose: pd.DataFrame,
                         ied_names: set) -> pd.DataFrame:
    """Find which GOOSE control block carries each subscribed signal."""
    if subs.empty:
        return subs.assign(**{"Via GoCB": [], "Status": []})
    via, status = [], []
    for _, s in subs.iterrows():
        if s["Publisher"] not in ied_names:
            via.append("")
            status.append("PUBLISHER MISSING")
            continue
        cand = goose[(goose["IED"] == s["Publisher"])]
        if s["srcCBName"]:
            cand = cand[cand["GoCB"] == s["srcCBName"]]
        found = ""
        for _, g in cand.iterrows():
            members = datasets[(datasets["IED"] == g["IED"]) & (datasets["LD"] == g["LD"]) &
                               (datasets["Dataset"] == g["Dataset"])]
            hit = members[(members["Member LD"] == s["Pub LD"]) & (members["Prefix"] == s["Prefix"]) &
                          (members["LN class"] == s["LN class"]) & (members["LN inst"] == s["LN inst"]) &
                          (members["DO"] == s["DO"]) &
                          ((members["DA"] == s["DA"]) | (members["DA"] == "") | (s["DA"] == ""))]
            if len(hit):
                found = g["GoCB"]
                break
        via.append(found)
        status.append("OK" if found else "NOT IN ANY GOOSE DATASET")
    out = subs.assign(**{"Via GoCB": via, "Status": status})
    front = ["Subscriber", "Internal address", "Publisher", "Signal", "Via GoCB", "Status"]
    return out[front + [c for c in out.columns if c not in front]]


def _add_subscriber_counts(goose: pd.DataFrame, subs: pd.DataFrame) -> pd.DataFrame:
    if goose.empty:
        return goose.assign(Subscribers="")
    ok = subs[subs.get("Status", pd.Series(dtype=str)) == "OK"] if not subs.empty else subs
    names = []
    for _, g in goose.iterrows():
        s = ok[(ok["Publisher"] == g["IED"]) & (ok["Via GoCB"] == g["GoCB"])] if not ok.empty else ok
        names.append(", ".join(sorted(set(s["Subscriber"]))) if len(s) else "")
    return goose.assign(Subscribers=names)


def goose_matrix(model: SCLModel) -> pd.DataFrame:
    """Publisher (rows) × subscriber (columns): number of subscribed GOOSE signals."""
    s = model.subscriptions
    if s.empty:
        return pd.DataFrame()
    m = pd.crosstab(s["Publisher"], s["Subscriber"])
    ieds = list(dict.fromkeys(list(model.ieds["IED"]) + list(m.index) + list(m.columns)))
    return m.reindex(index=[i for i in ieds if i in m.index], columns=[i for i in ieds if i in m.columns],
                     fill_value=0)
