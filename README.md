# GSMA FS.31 baseline: a forcing function to map your network honestly

The GSMA FS.31 Baseline Security Controls exist because the industry learned the hard way that operator security postures varied from excellent to nonexistent, and the weak ones were everyone's problem once interconnect made the signaling plane a shared resource. My thesis from inside a large mobile operator: the baseline is easy to satisfy on paper and hard to satisfy in a network accreting since 2G, because every control lands on a compromise between the modernization the control assumes and the installed base the network actually has. Working through FS.31 domain by domain is not compliance -- it forces the operator to draw, honestly, where its domains end, who operates each, and where a third party sits inside what the network actually trusts. Most operators cannot answer it before the baseline project starts.

## The domains are the useful part, not the control list

FS.31 organizes controls across network domains: access and core network, interconnect and roaming, IT and cloud systems serving network functions, the virtualization layer, physical sites, and the human and process layer. What makes the domain split analytically powerful is that each domain has a different attacker and a different failure mode. Access and core fail to signaling-plane abuse (the SS7/Diameter work under FS.11 and the FS.32 Diameter guidance); IT systems fail to the same web and credential attacks that plague every enterprise; virtualization fails to the same container and hypervisor weaknesses as any cloud; sites fail to physical and supply-chain access. When I assess an operator against the baseline, the domain-level finding I care most about is boundary hygiene: management interfaces leaking between domains, IT users able to reach network-element SSH, signaling elements reachable from the corporate LAN. Controls are easy to claim per domain; the seams are where reality disagrees with the diagram:

| Domain | Primary attacker | Dominant failure mode | Boundary signal to test |
|---|---|---|---|
| access/core | signaling peers, researchers | unauthorized MAP/Diameter ops | interconnect-zone reachability to HSS/HLR |
| interconnect/roaming | partner networks, hubs | IR.88 scope violations | CAT-1 ops answered silently |
| IT/cloud | commodity criminals | phishing, exposed admin planes | IT-to-O&M routability |
| virtualization | cloud-class attackers | mgmt-plane credential sprawl | NFV manager exposure |
| sites/supply chain | physical intruders, vendors | unescorted vendor access | OEM tunnel inventory |

## Three-state accounting: the mental model that keeps the baseline honest

The frame that organizes the whole program for me is **the three-state ledger**: every control in the baseline exists in exactly one of three states -- implemented-and-evidenced, claimed-but-unverified, knowingly-absent -- and the entire analytical value of the exercise lives in refusing to let the middle state pass as the first. The model matters because networks lie to themselves specifically in the middle state: a control that is written, attested, diagrammed, and never tested is functionally absent, but it carries the confidence of presence, and that confidence is more dangerous than open absence because it never reaches the risk register. I have lost count of management systems where the vendor attested hardening but the element answered on its default credentials, or where "segmented via VLANs" turned out to mean same-broadcast-domain with an ACL that was never tested. The model converts directly into program mechanics. Every control gets scored in one of the three states with the evidence artifact named -- a test result, a log sample, a signed review -- and the claimed-but-unverified column is not a failure to hide, it is the program's work queue: that column is where remediation budget flows first, because converting a claim into evidence is cheaper than building a missing control and more valuable than polishing one that works. The ledger also ages honestly: the evidenced state decays at the test cycle's speed, the claimed state has no decay clock because it was never alive, and the re-validation schedule should sample the evidenced column (controls drift) rather than re-arguing the absent ones nobody disputes. When I present the baseline to a board, I present the three counts, and the middle one -- "how much of your security posture is a claim" -- is the number nobody forgets.

## Applying it means scoring against reality, not vendor claims

The honest way to run a baseline program: for each domain, inventory the assets actually deployed, map each control to concrete evidence, and score in the three states above. The verification is empirical and cheap where it counts:

```
# evidence over attestation: three checks that embarrass vendor claims
snmpstatus -v 2c -c public <element>          # default community alive?
nmap -sV -p 22,443,8443 <element>             # mgmt plane exposed where?
nxc smb <it-range>/24 -u '' -p '' --gen-relay-list  # trust claims at the seam
```

The baseline's gap analysis, done properly, becomes the operator's first real detection-capable inventory -- an asset list with criticality and owner, which most operators lack in every domain. That inventory is also the artifact that outlives the program: monitors, patching scopes, and interconnect policy all reference it, which is why the middle-state discipline matters beyond the audit itself.

## The operator's decision path: running the program without lying to itself

The decision tree starts at scope, and the first fork determines whether the output is a map or a certificate. **Fork one: the deadline is real and hundreds of controls await scoring.** The tempting move is to score from documentation -- architecture diagrams, vendor attestations, policy documents -- and mark the review for later. That is the wrong turn, and its cost is the entire program: a documentation-scored baseline is a three-state ledger with the middle state painted green, and the certificate it produces will be the thing cited in the postmortem of the incident the untested control failed to stop. The right move is to score from evidence with sampling: verify every Tier-0 control empirically and sample the long tail on a rotation, accepting a partially-verified baseline over a fully-fabricated one, and say so on the cover page. **Fork two: a domain owner disputes a "claimed-but-unverified" score.** The tempting move is to soften to keep the program moving -- the owner is senior, the control is probably fine. Wrong turn: every softened score teaches the next owner that scores are negotiable, and within one cycle the ledger is back to being an opinion poll. The right move is to make verification cheap and immediate for disputes: "prove it this week with a test and the state changes today" -- which converts the dispute into a test session and usually improves the relationship, because owners who pass their own tests become the ledger's defenders. **Fork three, deep in the program: the element inventory keeps growing.** The tempting move is to freeze the list to finish the assessment on time. Wrong: a baseline scored against a frozen inventory is a snapshot of a fictional network -- elements appear continuously, and every unlisted one is a control scope hole wearing a completed checklist. The right move is to run the inventory diff against the OSS as a standing control and accept that the program's exit criteria are evidence-quality criteria, not a date.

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

## The arithmetic of a baseline program

The scale numbers explain why baselines fail as projects and succeed as programs. FS.31 and its companion documents specify controls in the low hundreds once you count domain-specific refinements, and at even thirty minutes of scoring per control that is a hundred hours of desk work before a single verification test -- which is why documentation-only scoring is so seductive, and why the sampling design matters more than the control count. My working split on a real program: roughly a tenth of controls carry the majority of the risk (interconnect-facing and management-plane), and those get full empirical verification; the middle band gets sampled verification on a quarterly rotation; the tail is scored from evidence artifacts where they exist and marked claimed where they do not. Run that honestly and a first-pass baseline is a quarter of a small team's time, not a year -- and the difference between those two figures is exactly where the middle-state rot creeps in when programs overrun. The verification tests themselves are cheap in a way that embarrasses the attestation economy: a default-credential check across a fleet of a hundred elements is an afternoon, and in my experience it finds something worth a finding in most estates -- which prices the alternative (trusting the OEM hardening attestation) at whatever an unauthenticated management plane costs.

## Where baseline programs fail, and the recovery

The failures have shapes you learn to recognize. **The gap analysis returns almost no gaps.** You notice when the first-pass scoring comes back 90 percent green. Wrong recovery: celebrate and close the project. Right recovery: audit the scoring method before believing the result -- a green-heavy first pass almost always means documentation scoring, and the honest move is to re-run the Tier-0 slice empirically and publish the delta between the two passes; that delta is the program's real baseline. **The asset inventory and the OSS disagree.** You notice when elements appear in network scans that no register lists. Wrong recovery: score the controls against the register. Right recovery: make the inventory diff itself a scored control -- elements unknown to the register are the highest-priority gap in whatever domain they surfaced in, because every other control silently excludes them. **A vendor refuses testing access to a management system.** Wrong recovery: score from the attestation and move on. Right recovery: record the control as claimed-but-unverified with the refusal named as the reason -- the refusal is itself a finding about the operator's standing with its supply chain, and it belongs in the report, not in a footnote. **The program completes and nothing re-tests.** You notice a year later when an incident contradicts a green cell. Wrong recovery: blame the incident response. Right recovery: convert the one-time project into a scheduled program -- quarterly sampled re-verification of the evidenced column, quarterly inventory diff, re-scoring triggered by architecture changes -- because a baseline is a statement about a network that changes under it monthly.

## The baseline is a floor, and the floor moves

Two dynamics keep the baseline a living document rather than a project. First, the technology substrate shifts under it: NFV and cloud-native cores move network functions onto infrastructure whose security model -- identity, workload isolation, CI/CD for network software -- the classic domain split only partially covers, and 5G SBA (service-based architecture per 3GPP TS 23.501/33.501, HTTP/2 interfaces, NRF registration, NEF exposure) adds an API attack surface that FS work is continuously catching up to. Second, the threat bar moves: the baseline frameworks respond to maturing research by tightening signaling expectations. An operator should therefore treat a completed baseline as a snapshot with an expiry, re-validated on architecture shifts (cloud migration, 5G rollout, virtualization of legacy switches) and after relevant research or incident disclosures. The failure pattern I see is the one-time compliance project, closed with a certificate, whose findings are never re-tested and whose asset inventory fossilizes on the day of the audit. The defender telemetry that keeps the baseline breathing instead: a quarterly diff of the element inventory against what the OSS actually manages (new boxes appear on the network before they appear in registers), session-level monitoring of vendor tunnels, and re-running the three-state evidence check on a rotating sample of controls rather than the whole list at once.

The takeaway I attach my name to: FS.31 is not a checklist to pass -- it is a forcing function to discover which parts of your network are operated by whom, reachable by what, and believed without evidence, and that map beats any certificate printed from it.

## The dialectic: the baseline regime at its strongest

The strongest version of this defense: FS.11/FS.32 testing cross-referenced, NESAS/SCAS assurance for the elements, a three-state ledger with quarterly empirical sampling, interconnect policy enforced at signaling firewalls, OEM channels folded into the framework with named owners and expiries. An operator running all of that holds against the classes these documents target -- I have seen one estate near that shape, and its interconnect surface was auditable in minutes. The bypass evolution ran against the regime's assumptions: the industry virtualized the network out from under the document -- element managers became containers, signaling functions became cloud-native workloads, the OEM tunnel became a kubectl context. Controls that assumed a box with a console port now guard an autoscaling pod, and the attestation economy moved to CI pipelines the security domain never reads. Second evolution: interconnect abuse moved from protocol-level attacks, which signaling firewalls now filter, to partner-level trust abuse -- roaming hubs and IPX providers whose own security the baseline cannot see past. Where it genuinely holds: attacks that must cross a documented, tested domain boundary. Where it honestly loses: anything inside a domain's own substrate -- virtualization, the vendor channel, the CI pipeline -- where the domain map and deployed reality have quietly diverged.

## End-to-end trace: one vendor session, five hops from contract to core

Follow one artifact: an established TCP session, 2026-02-11 03:14, from a vendor NOC range to an element manager's OAM interface, port 8443. Hop 1: the contract behind it -- a 2019 managed-services SOW granting "remote operations access," its security annex referencing a VPN decommissioned in 2022. Transition: commercial agreement to network access. Hop 2: the replacement path was a site-to-site tunnel from the vendor's shared NOC to the OAM zone, ticketed without a security signature. Transition: tunnel to enforcement, no owner attached. Hop 3: 03:14, the session authenticates with a shared account absent from every joiner-mover-leaver process; the credential predates three vendor staff rotations. Transition: network access to administrative control of the element manager. Hop 4: the element manager's audit trail shows a config push to forty base stations -- indistinguishable from the vendor's normal work, because it may be exactly that; the estate cannot tell, and that inability is the finding. Hop 5: my audit correlates the session source against the approved tunnel inventory -- no match. Five hops, each locally reasonable; the only control applied was the diff at hop 5.

## Actor tiers against an operator running the baseline

Script kiddie: scans the signaling firewall's outside, finds nothing, defaces the public website instead -- the interconnect surface is out of their weight class, a real defense result. Organized intrusion set: never touches the interconnect; they phish the IT domain, pivot to OAM through the seam the ledger would have caught, and calibrate tradecraft to look like vendor operations -- shared accounts, business hours, template pushes. Advanced/resourced actor: sits inside trust the baseline cannot inspect -- a roaming hub, an IPX relationship, the vendor's NOC -- exercising capabilities like subscriber-location queries that never cross a controlled boundary. What each tier predicts: nothing, insider-shaped noise in IT, then questions from peers months later. The empirical discipline covers tier two's path and has no sensor for tier three -- which is why partner assurance deserves its own workstream, not a ledger row.

## Detection engineering: the unlisted tunnel

```yaml
title: Session From Undocumented Vendor Range to OAM Zone
id: 2e8a4c71-93bd-4d0f-a5e2-6c1f8b3d7a44
status: stable
logsource:
    category: firewall
detection:
    selection:
        dst_zone: 'oam'
        src_zone: 'vendor-vpn'
    filter_documented:
        src_ip|contains: '%documented_noc_ranges%'
    condition: selection and not filter_documented
```

False-positive budget: legitimate vendor maintenance from undocumented ranges is the only noise source, and its existence is the point -- every hit is an unlisted session or a stale register entry -- either way a finding. With a real register the rule fires near zero; typically it fires weekly for a month, then converges as the register gets honest. I accept the standing triage; the miss case is administrative control of the core.

## What I would hunt next

Three surfaces the baseline's domain model implies but current programs rarely score. First, 5G SBA service discovery: NRF registration data maps which network function trusts which -- diff it against interconnect policy monthly. Second, NEF exposure: the capability API layer is the new interconnect and inherits none of the signaling firewall discipline. Third, CI pipelines for network software: virtualized elements ship through vendor build systems nobody assesses. The ledger has no column for "the element's own update path" -- I would score it claimed-unverified everywhere, because that is what it is.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
