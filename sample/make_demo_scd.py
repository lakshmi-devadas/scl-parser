"""Generate a fictional IEC 61850 SCD file for demos and tests.

The substation, IED names, vendors and addresses are invented. Two problems are planted on
purpose so the consistency checks have something to find:
  1. P_FDR3 subscribes to a GOOSE signal from "P_FDR4", which does not exist in the file.
  2. P_FDR3 is given the same IP address as P_FDR2.

Run:  python sample/make_demo_scd.py   (writes sample/demo_substation.scd)
"""

from pathlib import Path
from xml.sax.saxutils import quoteattr as q

NS = "http://www.iec.ch/61850/2003/SCL"

# name, type, manufacturer, description, ip, role
IEDS = [
    ("P_INC1", "OCR-800", "VendorA", "11 kV Incomer 1 protection", "10.10.1.11", "incomer"),
    ("P_INC2", "OCR-800", "VendorA", "11 kV Incomer 2 protection", "10.10.1.12", "incomer"),
    ("P_BC",   "BCU-300", "VendorB", "11 kV Bus coupler control and protection", "10.10.1.13", "coupler"),
    ("P_FDR1", "FPR-200", "VendorA", "11 kV Feeder 1 protection", "10.10.1.21", "feeder"),
    ("P_FDR2", "FPR-200", "VendorA", "11 kV Feeder 2 protection", "10.10.1.22", "feeder"),
    ("P_FDR3", "FPR-210", "VendorC", "11 kV Feeder 3 protection", "10.10.1.22", "feeder"),  # planted duplicate IP
]

LNS = {
    "incomer": [("", "PTOC", "1"), ("", "PTOC", "2"), ("", "PTRC", "1"), ("", "RBRF", "1"),
                ("", "XCBR", "1"), ("", "CSWI", "1"), ("", "MMXU", "1"), ("BB", "PIOC", "1")],
    "coupler": [("", "PTOC", "1"), ("", "PTRC", "1"), ("", "XCBR", "1"), ("", "CSWI", "1"),
                ("", "CILO", "1"), ("", "MMXU", "1")],
    "feeder":  [("", "PTOC", "1"), ("", "PTOC", "2"), ("", "PTRC", "1"), ("", "RBRF", "1"),
                ("", "XCBR", "1"), ("", "CSWI", "1"), ("", "MMXU", "1")],
}

# GOOSE each role publishes: cbName, dataset, [(prefix, lnClass, lnInst, doName, daName, fc)]
GOOSE = {
    "feeder": [("GCB_PROT", "DS_PROT", [("", "PTOC", "1", "Str", "general", "ST"),
                                        ("", "RBRF", "1", "OpEx", "general", "ST")])],
    "incomer": [("GCB_POS", "DS_POS", [("", "XCBR", "1", "Pos", "stVal", "ST")])],
    "coupler": [("GCB_POS", "DS_POS", [("", "XCBR", "1", "Pos", "stVal", "ST")])],
}

REPORT_MEMBERS = [("", "MMXU", "1", "A", "", "MX"), ("", "MMXU", "1", "TotW", "", "MX"),
                  ("", "XCBR", "1", "Pos", "", "ST"), ("", "PTRC", "1", "Tr", "", "ST")]


def subscriptions(name: str, role: str) -> list[tuple]:
    """(publisher, prefix, lnClass, lnInst, doName, daName, intAddr, srcCBName)"""
    feeders = [i[0] for i in IEDS if i[5] == "feeder"]
    out = []
    if role == "incomer":
        # Reverse-blocking busbar protection: any feeder start blocks the incomer's fast stage
        for f in feeders:
            out.append((f, "", "PTOC", "1", "Str", "general", f"BlkBB_{f}", "GCB_PROT"))
        # Breaker-fail from a feeder trips the incomer
        for f in feeders:
            out.append((f, "", "RBRF", "1", "OpEx", "general", f"BFTrip_{f}", "GCB_PROT"))
        out.append(("P_BC", "", "XCBR", "1", "Pos", "stVal", "BC_Pos", "GCB_POS"))
    elif role == "coupler":
        for inc in ("P_INC1", "P_INC2"):
            out.append((inc, "", "XCBR", "1", "Pos", "stVal", f"{inc}_Pos", "GCB_POS"))
    elif name == "P_FDR3":
        out.append(("P_FDR4", "", "PTOC", "1", "Str", "general", "Spare_Blk", "GCB_PROT"))  # planted
    return out


def fcda(ld, prefix, lncls, lninst, do, da, fc):
    da_attr = f" daName={q(da)}" if da else ""
    return (f'            <FCDA ldInst={q(ld)} prefix={q(prefix)} lnClass={q(lncls)} '
            f'lnInst={q(lninst)} doName={q(do)}{da_attr} fc={q(fc)}/>')


def build() -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<SCL xmlns="{NS}" version="2007" revision="B" release="4">',
        '  <Header id="DEMO_SUB_33_11" version="1" revision="A" toolID="scl-parser demo generator"'
        ' nameStructure="IEDName"/>',
        '  <Substation name="DEMO" desc="Fictional 33/11 kV substation (demo data)">',
        '    <VoltageLevel name="E1" desc="11 kV switchboard"><Voltage unit="V" multiplier="k">11</Voltage>',
    ]
    for name, *_ in IEDS:
        lines.append(f'      <Bay name="Q_{name[2:]}"/>')
    lines += ['    </VoltageLevel>', '  </Substation>', '  <Communication>',
              '    <SubNetwork name="StationBus" type="8-MMS">',
              '      <BitRate unit="b/s" multiplier="M">100</BitRate>']

    appid = 0x3001
    for n, (name, _t, _m, _d, ip, role) in enumerate(IEDS, start=1):
        lines += [f'      <ConnectedAP iedName={q(name)} apName="AP1">',
                  '        <Address>',
                  f'          <P type="IP">{ip}</P>',
                  '          <P type="IP-SUBNET">255.255.255.0</P>',
                  '          <P type="IP-GATEWAY">10.10.1.1</P>',
                  '        </Address>']
        for cb, _ds, _m in GOOSE.get(role, []):
            mac = f"01-0C-CD-01-00-{appid & 0xFF:02X}"
            lines += [f'        <GSE ldInst="LD0" cbName={q(cb)}>',
                      '          <Address>',
                      f'            <P type="MAC-Address">{mac}</P>',
                      f'            <P type="APPID">{appid:04X}</P>',
                      '            <P type="VLAN-ID">00A</P>',
                      '            <P type="VLAN-PRIORITY">4</P>',
                      '          </Address>',
                      '          <MinTime unit="s" multiplier="m">4</MinTime>',
                      '          <MaxTime unit="s" multiplier="m">1000</MaxTime>',
                      '        </GSE>']
            appid += 1
        lines.append('      </ConnectedAP>')
    lines += ['    </SubNetwork>', '  </Communication>']

    for name, typ, manu, desc, _ip, role in IEDS:
        lines += [f'  <IED name={q(name)} type={q(typ)} manufacturer={q(manu)} configVersion="1.0" desc={q(desc)}>',
                  '    <AccessPoint name="AP1">',
                  '      <Server>',
                  '        <Authentication none="true"/>',
                  '        <LDevice inst="LD0">',
                  '          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">']
        for cb, ds, members in GOOSE.get(role, []):
            lines.append(f'            <DataSet name={q(ds)}>')
            lines += ["  " + fcda("LD0", *m) for m in members]
            lines.append('            </DataSet>')
        lines.append('            <DataSet name="DS_MEAS">')
        lines += ["  " + fcda("LD0", *m) for m in REPORT_MEMBERS]
        lines.append('            </DataSet>')
        for cb, ds, _m in GOOSE.get(role, []):
            lines.append(f'            <GSEControl name={q(cb)} datSet={q(ds)} appID={q(name + "_" + cb)} confRev="1"/>')
        lines += ['            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">',
                  '              <TrgOps dchg="true" qchg="true" period="true"/>',
                  '              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>',
                  '              <RptEnabled max="4"/>',
                  '            </ReportControl>']
        subs = subscriptions(name, role)
        if subs:
            lines.append('            <Inputs>')
            for pub, prefix, lncls, lninst, do, da, addr, src in subs:
                lines.append(f'              <ExtRef iedName={q(pub)} ldInst="LD0" prefix={q(prefix)} lnClass={q(lncls)} '
                             f'lnInst={q(lninst)} doName={q(do)} daName={q(da)} intAddr={q(addr)} '
                             f'serviceType="GOOSE" srcLDInst="LD0" srcCBName={q(src)}/>')
            lines.append('            </Inputs>')
        lines.append('          </LN0>')
        for prefix, lncls, inst in LNS[role]:
            lines.append(f'          <LN prefix={q(prefix)} lnClass={q(lncls)} inst={q(inst)} lnType={q(lncls + "_T")}/>')
        lines += ['        </LDevice>', '      </Server>', '    </AccessPoint>', '  </IED>']

    lines += ['  <DataTypeTemplates>', '    <LNodeType id="LLN0_T" lnClass="LLN0"/>']
    for cls in sorted({c for v in LNS.values() for _p, c, _i in v}):
        lines.append(f'    <LNodeType id="{cls}_T" lnClass="{cls}"/>')
    lines += ['  </DataTypeTemplates>', '</SCL>', '']
    return "\n".join(lines)


if __name__ == "__main__":
    out = Path(__file__).with_name("demo_substation.scd")
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
