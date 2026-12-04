<?xml version="1.0" encoding="UTF-8"?>
<SCL xmlns="http://www.iec.ch/61850/2003/SCL" version="2007" revision="B" release="4">
  <Header id="DEMO_SUB_33_11" version="1" revision="A" toolID="scl-parser demo generator" nameStructure="IEDName"/>
  <Substation name="DEMO" desc="Fictional 33/11 kV substation (demo data)">
    <VoltageLevel name="E1" desc="11 kV switchboard"><Voltage unit="V" multiplier="k">11</Voltage>
      <Bay name="Q_INC1"/>
      <Bay name="Q_INC2"/>
      <Bay name="Q_BC"/>
      <Bay name="Q_FDR1"/>
      <Bay name="Q_FDR2"/>
      <Bay name="Q_FDR3"/>
    </VoltageLevel>
  </Substation>
  <Communication>
    <SubNetwork name="StationBus" type="8-MMS">
      <BitRate unit="b/s" multiplier="M">100</BitRate>
      <ConnectedAP iedName="P_INC1" apName="AP1">
        <Address>
          <P type="IP">10.10.1.11</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_POS">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-01</P>
            <P type="APPID">3001</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
      <ConnectedAP iedName="P_INC2" apName="AP1">
        <Address>
          <P type="IP">10.10.1.12</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_POS">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-02</P>
            <P type="APPID">3002</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
      <ConnectedAP iedName="P_BC" apName="AP1">
        <Address>
          <P type="IP">10.10.1.13</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_POS">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-03</P>
            <P type="APPID">3003</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
      <ConnectedAP iedName="P_FDR1" apName="AP1">
        <Address>
          <P type="IP">10.10.1.21</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_PROT">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-04</P>
            <P type="APPID">3004</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
      <ConnectedAP iedName="P_FDR2" apName="AP1">
        <Address>
          <P type="IP">10.10.1.22</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_PROT">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-05</P>
            <P type="APPID">3005</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
      <ConnectedAP iedName="P_FDR3" apName="AP1">
        <Address>
          <P type="IP">10.10.1.22</P>
          <P type="IP-SUBNET">255.255.255.0</P>
          <P type="IP-GATEWAY">10.10.1.1</P>
        </Address>
        <GSE ldInst="LD0" cbName="GCB_PROT">
          <Address>
            <P type="MAC-Address">01-0C-CD-01-00-06</P>
            <P type="APPID">3006</P>
            <P type="VLAN-ID">00A</P>
            <P type="VLAN-PRIORITY">4</P>
          </Address>
          <MinTime unit="s" multiplier="m">4</MinTime>
          <MaxTime unit="s" multiplier="m">1000</MaxTime>
        </GSE>
      </ConnectedAP>
    </SubNetwork>
  </Communication>
  <IED name="P_INC1" type="OCR-800" manufacturer="VendorA" configVersion="1.0" desc="11 kV Incomer 1 protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_POS">
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_POS" datSet="DS_POS" appID="P_INC1_GCB_POS" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
            <Inputs>
              <ExtRef iedName="P_FDR1" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR1" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR2" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR2" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR3" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR3" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR1" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR1" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR2" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR2" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR3" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR3" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_BC" ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" intAddr="BC_Pos" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_POS"/>
            </Inputs>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTOC" inst="2" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="RBRF" inst="1" lnType="RBRF_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
          <LN prefix="BB" lnClass="PIOC" inst="1" lnType="PIOC_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <IED name="P_INC2" type="OCR-800" manufacturer="VendorA" configVersion="1.0" desc="11 kV Incomer 2 protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_POS">
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_POS" datSet="DS_POS" appID="P_INC2_GCB_POS" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
            <Inputs>
              <ExtRef iedName="P_FDR1" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR1" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR2" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR2" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR3" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="BlkBB_P_FDR3" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR1" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR1" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR2" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR2" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_FDR3" ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" intAddr="BFTrip_P_FDR3" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
              <ExtRef iedName="P_BC" ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" intAddr="BC_Pos" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_POS"/>
            </Inputs>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTOC" inst="2" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="RBRF" inst="1" lnType="RBRF_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
          <LN prefix="BB" lnClass="PIOC" inst="1" lnType="PIOC_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <IED name="P_BC" type="BCU-300" manufacturer="VendorB" configVersion="1.0" desc="11 kV Bus coupler control and protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_POS">
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_POS" datSet="DS_POS" appID="P_BC_GCB_POS" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
            <Inputs>
              <ExtRef iedName="P_INC1" ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" intAddr="P_INC1_Pos" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_POS"/>
              <ExtRef iedName="P_INC2" ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" daName="stVal" intAddr="P_INC2_Pos" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_POS"/>
            </Inputs>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="CILO" inst="1" lnType="CILO_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <IED name="P_FDR1" type="FPR-200" manufacturer="VendorA" configVersion="1.0" desc="11 kV Feeder 1 protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_PROT">
              <FCDA ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_PROT" datSet="DS_PROT" appID="P_FDR1_GCB_PROT" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTOC" inst="2" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="RBRF" inst="1" lnType="RBRF_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <IED name="P_FDR2" type="FPR-200" manufacturer="VendorA" configVersion="1.0" desc="11 kV Feeder 2 protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_PROT">
              <FCDA ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_PROT" datSet="DS_PROT" appID="P_FDR2_GCB_PROT" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTOC" inst="2" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="RBRF" inst="1" lnType="RBRF_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <IED name="P_FDR3" type="FPR-210" manufacturer="VendorC" configVersion="1.0" desc="11 kV Feeder 3 protection">
    <AccessPoint name="AP1">
      <Server>
        <Authentication none="true"/>
        <LDevice inst="LD0">
          <LN0 lnClass="LLN0" inst="" lnType="LLN0_T">
            <DataSet name="DS_PROT">
              <FCDA ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="RBRF" lnInst="1" doName="OpEx" daName="general" fc="ST"/>
            </DataSet>
            <DataSet name="DS_MEAS">
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="A" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="MMXU" lnInst="1" doName="TotW" fc="MX"/>
              <FCDA ldInst="LD0" prefix="" lnClass="XCBR" lnInst="1" doName="Pos" fc="ST"/>
              <FCDA ldInst="LD0" prefix="" lnClass="PTRC" lnInst="1" doName="Tr" fc="ST"/>
            </DataSet>
            <GSEControl name="GCB_PROT" datSet="DS_PROT" appID="P_FDR3_GCB_PROT" confRev="1"/>
            <ReportControl name="RCB_MEAS" datSet="DS_MEAS" rptID="" confRev="1" buffered="true" intgPd="10000">
              <TrgOps dchg="true" qchg="true" period="true"/>
              <OptFields seqNum="true" timeStamp="true" reasonCode="true" dataSet="true"/>
              <RptEnabled max="4"/>
            </ReportControl>
            <Inputs>
              <ExtRef iedName="P_FDR4" ldInst="LD0" prefix="" lnClass="PTOC" lnInst="1" doName="Str" daName="general" intAddr="Spare_Blk" serviceType="GOOSE" srcLDInst="LD0" srcCBName="GCB_PROT"/>
            </Inputs>
          </LN0>
          <LN prefix="" lnClass="PTOC" inst="1" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTOC" inst="2" lnType="PTOC_T"/>
          <LN prefix="" lnClass="PTRC" inst="1" lnType="PTRC_T"/>
          <LN prefix="" lnClass="RBRF" inst="1" lnType="RBRF_T"/>
          <LN prefix="" lnClass="XCBR" inst="1" lnType="XCBR_T"/>
          <LN prefix="" lnClass="CSWI" inst="1" lnType="CSWI_T"/>
          <LN prefix="" lnClass="MMXU" inst="1" lnType="MMXU_T"/>
        </LDevice>
      </Server>
    </AccessPoint>
  </IED>
  <DataTypeTemplates>
    <LNodeType id="LLN0_T" lnClass="LLN0"/>
    <LNodeType id="CILO_T" lnClass="CILO"/>
    <LNodeType id="CSWI_T" lnClass="CSWI"/>
    <LNodeType id="MMXU_T" lnClass="MMXU"/>
    <LNodeType id="PIOC_T" lnClass="PIOC"/>
    <LNodeType id="PTOC_T" lnClass="PTOC"/>
    <LNodeType id="PTRC_T" lnClass="PTRC"/>
    <LNodeType id="RBRF_T" lnClass="RBRF"/>
    <LNodeType id="XCBR_T" lnClass="XCBR"/>
  </DataTypeTemplates>
</SCL>
