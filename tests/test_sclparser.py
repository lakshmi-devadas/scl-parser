from pathlib import Path

import pytest

from sclparser.checks import run_checks
from sclparser.parser import goose_matrix, parse
from sclparser.report import excel_bytes

DEMO = Path(__file__).parent.parent / "sample" / "demo_substation.scd"
NS = 'xmlns="http://www.iec.ch/61850/2003/SCL"'


@pytest.fixture(scope="module")
def demo():
    m = parse(DEMO)
    return m, run_checks(m)


def scl(body: str, ns: bool = True) -> bytes:
    return f'<SCL {NS if ns else ""} version="2007"><Header id="T"/>{body}</SCL>'.encode()


# ---------- demo file ----------

def test_demo_inventory_counts(demo):
    m, _ = demo
    assert m.ieds["IED"].nunique() == 6
    assert len(m.goose) == 6 and len(m.reports) == 6
    assert len(m.subscriptions) == 17


def test_demo_ip_and_goose_addresses_joined(demo):
    m, _ = demo
    inc1 = m.ieds.set_index("IED").loc["P_INC1"]
    assert inc1["IP"] == "10.10.1.11" and inc1["SubNetwork"] == "StationBus"
    g = m.goose.set_index("IED").loc["P_FDR1"]
    assert g["MAC"] == "01-0C-CD-01-00-04" and g["APPID"] == "3004"


def test_demo_finds_exactly_the_two_planted_errors(demo):
    _, c = demo
    errors = c[c["Severity"] == "ERROR"]
    assert set(errors["Check"]) == {"Duplicate IP address", "Subscribed to an IED that is not in the file"}
    assert len(errors) == 2


def test_demo_subscriptions_matched_to_goose_blocks(demo):
    m, _ = demo
    ok = m.subscriptions[m.subscriptions["Status"] == "OK"]
    assert len(ok) == 16
    assert set(ok[ok["Publisher"] == "P_FDR1"]["Via GoCB"]) == {"GCB_PROT"}
    assert m.goose.set_index("IED").loc["P_BC", "Subscribers"] == "P_INC1, P_INC2"


def test_goose_matrix(demo):
    m, _ = demo
    mx = goose_matrix(m)
    assert mx.loc["P_FDR1", "P_INC1"] == 2      # Str + OpEx
    assert mx.loc["P_INC1", "P_BC"] == 1
    assert mx.loc["P_FDR4", "P_FDR3"] == 1      # the planted missing publisher still appears


def test_excel_export_has_all_sheets(demo, tmp_path):
    from openpyxl import load_workbook
    m, c = demo
    p = tmp_path / "out.xlsx"
    p.write_bytes(excel_bytes(m, c))
    assert load_workbook(p).sheetnames == ["Summary", "Checks", "IEDs", "GOOSE", "Subscriptions",
                                           "GOOSE matrix", "Datasets", "Reports", "Logical nodes"]


# ---------- edge cases ----------

def test_file_without_namespace_is_accepted():
    m = parse(scl('<IED name="A" type="X"><AccessPoint name="AP1"/></IED>', ns=False))
    assert list(m.ieds["IED"]) == ["A"]


def test_rejects_non_scl_xml():
    with pytest.raises(ValueError, match="Not an SCL file"):
        parse(b"<root/>")


def test_external_entities_are_not_resolved(tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET")
    xxe = (f'<?xml version="1.0"?><!DOCTYPE SCL [<!ENTITY x SYSTEM "file://{secret}">]>'
           f'<SCL {NS}><IED name="&x;"/></SCL>').encode()
    with pytest.raises(Exception, match="external entity"):
        parse(xxe)


def _ied(name, ld_body, ip=None):
    return f'<IED name="{name}"><AccessPoint name="AP1"><Server><LDevice inst="LD0">{ld_body}</LDevice></Server></AccessPoint></IED>'


def test_goose_block_without_comm_address_and_missing_dataset():
    body = _ied("A", '<LN0 lnClass="LLN0" inst=""><GSEControl name="G1" datSet="NOPE" appID="x"/></LN0>')
    c = run_checks(parse(scl(body)))
    assert "GOOSE block has no Communication/GSE address" in set(c["Check"])
    assert "GOOSE block references a missing dataset" in set(c["Check"])


def test_duplicate_mac_and_out_of_range_mac():
    comm = ('<Communication><SubNetwork name="S">'
            '<ConnectedAP iedName="A" apName="AP1"><GSE ldInst="LD0" cbName="G1"><Address>'
            '<P type="MAC-Address">01-0C-CD-01-00-01</P><P type="APPID">0001</P></Address></GSE></ConnectedAP>'
            '<ConnectedAP iedName="B" apName="AP1"><GSE ldInst="LD0" cbName="G1"><Address>'
            '<P type="MAC-Address">01-0c-cd-01-00-01</P><P type="APPID">0002</P></Address></GSE>'
            '<GSE ldInst="LD0" cbName="G2"><Address><P type="MAC-Address">01-0C-CD-04-00-01</P>'
            '<P type="APPID">0003</P></Address></GSE></ConnectedAP></SubNetwork></Communication>')
    ln0 = '<LN0 lnClass="LLN0" inst=""><DataSet name="D"/><GSEControl name="G1" datSet="D"/>{}</LN0>'
    body = comm + _ied("A", ln0.format("")) + _ied("B", ln0.format('<GSEControl name="G2" datSet="D"/>'))
    c = run_checks(parse(scl(body)))
    assert "Duplicate GOOSE MAC address" in set(c["Check"])       # case-insensitive match
    assert any("outside" in x for x in c["Check"])


def test_subscription_to_signal_not_in_goose_dataset():
    pub = _ied("P", '<LN0 lnClass="LLN0" inst=""><DataSet name="D"><FCDA ldInst="LD0" prefix="" lnClass="PTOC" '
                    'lnInst="1" doName="Str" daName="general" fc="ST"/></DataSet><GSEControl name="G" datSet="D"/></LN0>')
    sub = _ied("S", '<LN0 lnClass="LLN0" inst=""><Inputs><ExtRef iedName="P" ldInst="LD0" prefix="" '
                    'lnClass="PTOC" lnInst="1" doName="Op" daName="general" intAddr="x"/></Inputs></LN0>')
    m = parse(scl(pub + sub))
    assert m.subscriptions["Status"].iloc[0] == "NOT IN ANY GOOSE DATASET"
    assert "Subscribed signal is not published by GOOSE" in set(run_checks(m)["Check"])
