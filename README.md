# GSMA FS.31 baseline: a forcing function to map your network honestly

The GSMA FS.31 Baseline Security Controls exist because the industry learned the hard way that operator security postures varied from excellent to nonexistent, and the weak ones were everyone's problem once interconnect made the signaling plane a shared resource. My thesis from running security inside a large mobile operator: the baseline document is easy to satisfy on paper and genuinely hard to satisfy in a network that has been accreting since 2G, because every control lands on a compromise between the modernization the control assumes and the installed base the network actually has. The value of working through FS.31 domain by domain is not compliance -- it is that the exercise forces the operator to draw, honestly, where its network domains end, who operates each, and where a third party sits inside what the network actually trusts. Most operators cannot answer that before the baseline project starts, and that answer alone changes the risk picture.

## The domains are the useful part, not the control list

FS.31 organizes controls across network domains: access and core network, interconnect and roaming, IT and cloud systems serving network functions, the virtualization layer, physical sites, and the human and process layer. What makes the domain split analytically powerful is that each domain has a different attacker and a different failure mode. Access and core fail to signaling-plane abuse (the SS7/Diameter work under FS.11 and the FS.32 Diameter guidance); IT systems fail to the same web and credential attacks that plague every enterprise; virtualization fails to the same container and hypervisor weaknesses as any cloud; sites fail to physical and supply-chain access. When I assess an operator against the baseline, the domain-level finding I care most about is boundary hygiene: management interfaces leaking between domains, IT users able to reach network-element SSH, signaling elements reachable from the corporate LAN. Controls are easy to claim per domain; the seams are where reality disagrees with the diagram:

| Domain | Primary attacker | Dominant failure mode | Boundary signal to test |
|---|---|---|---|
| access/core | signaling peers, researchers | unauthorized MAP/Diameter ops | interconnect-zone reachability to HSS/HLR |
| interconnect/roaming | partner networks, hubs | IR.88 scope violations | CAT-1 ops answered silently |
| IT/cloud | commodity criminals | phishing, exposed admin planes | IT-to-O&M routability |
| virtualization | cloud-class attackers | mgmt-plane credential sprawl | NFV manager exposure |
| sites/supply chain | physical intruders, vendors | unescorted vendor access | OEM tunnel inventory |

## Applying it means scoring against reality, not vendor claims

The honest way to run a baseline program: for each domain, inventory the assets actually deployed, map each control to concrete evidence, and score in three states -- implemented and evidenced, claimed but unverified, not implemented. The middle state is where networks lie to themselves. How often does anyone test the claim behind a control that is already marked green? I have lost count of management systems where the vendor attested hardening but the element answered on its default credentials, or where "segmented via VLANs" turned out to mean same-broadcast-domain with an ACL that was never tested. The middle state is also where remediation budget should flow first: a control you believed you had is more dangerous than one you knowingly lack, because the knowingly-lacking one is in the risk register while the unverified one is guarding your architecture diagrams. The verification is empirical and cheap where it counts:

```
# evidence over attestation: three checks that embarrass vendor claims
snmpstatus -v 2c -c public <element>          # default community alive?
nmap -sV -p 22,443,8443 <element>             # mgmt plane exposed where?
nxc smb <it-range>/24 -u '' -p '' --gen-relay-list  # trust claims at the seam
```

The baseline's gap analysis, done properly, becomes the operator's first real detection-capable inventory -- an asset list with criticality and owner, which most operators lack in every domain. That inventory is also the artifact that outlives the program: monitors, patching scopes, and interconnect policy all reference it, which is why the middle-state discipline matters beyond the audit itself.

## Prioritize by interconnect exposure, not by control count

A baseline program that tries to implement all controls everywhere stalls. Prioritization should follow attacker economics: everything attached to the interconnect and roaming path first -- HLR/HSS, MSC/MME, STP/DEA, signaling firewalls -- because those are reachable from the outside world of trusted peers. Second, everything an insider or a compromised IT host can reach in the management plane. Third, the long tail. This ordering follows from how telecom incidents actually happen: the 2014 SS7 research and the FS.11-driven testing era showed pre-auth, remote, subscriber-scale impact from the interconnect; nothing in the physical-domain control set competes with that blast radius. The quieter benefit of exposure-first ordering is that it produces a defensible remediation roadmap for the board -- "we fixed what the outside world can reach first" is an argument, while "we completed 40% of controls" is a statistic. When I present this ordering, I attach the blast radius to each domain explicitly, because it is the sentence that survives into the budget meeting.

## The virtualization and management domains are where telecom meets enterprise

The FS.31 domains covering virtualization and IT deserve special attention from assessors, because they are where telecom-specific controls end and generic cloud hygiene begins -- and generic hygiene is usually worse. Network functions virtualized on shared infrastructure inherit every cloud failure mode: hypervisor escape surface, management-plane credential sprawl, container image provenance, and CI/CD pipelines for network software that were never treated as security-relevant. The management and orchestration layer is the real concentration of power: whoever controls MANO or the element managers controls the network's configuration, and in practice this layer is administered by integration vendors with shared accounts and standing remote access. An assessment should test the orchestration plane the way you would test a cloud control plane -- who can change what, with whose credentials, logged where. The recurring finding: OEM support channels -- remote-access gateways, vendor back-to-back tunnels -- bypass every domain boundary the baseline describes, because they were installed for operations and never brought inside the control framework. Map those channels first; they are the network's real federation. The pattern that keeps repeating: the vendor tunnel inventory in the security team's documentation and the actual established tunnels in the firewall session tables disagree, and the firewall is right -- sessions from vendor NOC ranges to element managers that appear on no diagram. Reconcile the tunnel list against live sessions, not against the diagram:

```
# vendor tunnel reconciliation: sessions vs documentation
grep -E "vendor-noc|oam-vpn" fw-sessions.log | awk '{print $3, $5}' | sort -u
# then diff against the approved tunnel inventory; any session whose
# source or destination is absent from the inventory is an unlogged
# federation into your core -- treat it as a segment, because it is one
```

## The baseline is a floor, and the floor moves

Two dynamics keep the baseline a living document rather than a project. First, the technology substrate shifts under it: NFV and cloud-native cores move network functions onto infrastructure whose security model -- identity, workload isolation, CI/CD for network software -- the classic domain split only partially covers, and 5G SBA (service-based architecture per 3GPP TS 23.501/33.501, HTTP/2 interfaces, NRF registration, NEF exposure) adds an API attack surface that FS work is continuously catching up to. Second, the threat bar moves: the research that demonstrated interconnect abuse kept maturing, and the baseline frameworks respond by tightening signaling and data-security expectations. An operator should therefore treat a completed baseline as a snapshot with an expiry, re-validated on architecture shifts (cloud migration, 5G rollout, virtualization of legacy switches) and after relevant research or incident disclosures. The failure pattern I see is the one-time compliance project, closed with a certificate, whose findings are never re-tested and whose asset inventory fossilizes on the day of the audit. The defender telemetry that keeps the baseline breathing instead: a quarterly diff of the element inventory against what the OSS actually manages (new boxes appear on the network before they appear in registers), session-level monitoring of vendor tunnels, and re-running the three-state evidence check on a rotating sample of controls rather than the whole list at once.

The takeaway I will put my name on: FS.31 is not a checklist to pass -- it is a forcing function to discover which parts of your network are operated by whom, reachable by what, and believed without evidence, and that map is worth more than any certificate you print from it.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
