# Classifying a process against the PCF: method, boundaries and end-to-end maps

Everything here is **skill guidance** (practitioner method), not APQC text. Node numbers and IDs were checked against the loaded v8.0 dataset; re-check with `pcf.py show` before quoting after a dataset change.

## Contents
1. Principles
2. The seven-step procedure
3. Which level to map to
4. Cross-category boundary rules (where classification usually goes wrong)
5. End-to-end flows mapped onto the functional PCF
6. Multi-mapping and roll-up rules
7. When nothing fits
8. The classification record (output template)
9. Worked example

## 1. Principles
1. **Classify at the level the evidence supports.** A one-line description earns a Level 2 or 3 mapping, not a Level 5 one. Precision you cannot defend is a defect.
2. **Names are generic, verb-first and industry-neutral.** Match on meaning, not keywords. "Chase overdue invoices" is *Manage and process collections* (9.2.4).
3. **Primary plus secondary.** Most real processes straddle nodes. Pick one primary (where most of the work or ownership sits) and list secondaries.
4. **The user's own hierarchy, if they have one, is the master.** Map theirs to the PCF; do not force their structure into the PCF's.
5. **Never fabricate.** Numbers, IDs and names come from the dataset (`pcf.py show/search`). If a node is not in the loaded dataset, say so.
6. **Say how sure you are**, and what would change your mind.

## 2. The seven-step procedure
0. **Choose the framework first, and ask if it is not known** (SKILL.md, "First, which framework?"; `pcf.py choose "<description>" --json` gives the options to put to the user). Use cross-industry unless the client's sector has its own edition (or the derived IT services framework fits) and the client wants it (`industry-frameworks.md`; `pcf.py bases "<description>"` short-lists candidates). Say which framework and edition you used; every number you quote belongs to one. Add `--framework <name>` to every command. If nothing fits the sector, classify against cross-industry and record the misfits: they are the raw material for local elements (`building-frameworks.md`).
1. **Understand the process in plain words**: trigger, outcome, who does it, what it handles (goods, services, money, people, data, risk). If the description is thin, ask one question that separates the plausible categories, or classify at a higher level and flag it.
2. **Generate candidates** with several phrasings: `python scripts/pcf.py search "<verb-noun phrasing>" --level 2,3`. Search twice with different vocabulary (business wording, then PCF-style verbs such as *manage, define, develop, establish, process, perform*). Use `--cat N` or `--scope X.Y` to test a hypothesis.
3. **Confirm the neighbourhood**: `pcf.py tree X.Y --depth 2`. Read the siblings and the children. The right node usually makes its siblings look obviously different.
4. **Apply the boundary rules** (section 4) when two categories compete.
5. **Choose the level** (section 3).
6. **Record** primary/secondary, confidence and rationale (section 8).
7. **Validate** references: `pcf.py validate <file>`; and re-run `show` on any node you will quote.
8. **Workshop sequence (optional):** for group classification work, the Pearson case study's top-down order (agree the PCF section with the sponsor; Level 1; Level 2 for the landscape; drill into one group; map actions to PCF numbers with owners) is a proven pattern; see `case-studies.md`.
9. **Scope for modelling (optional):** once a process sits at Level 3, a SIPOC (`pcf.py sipoc <ref>`, `sipoc.md`) agrees its boundary, suppliers, customers and measures before any BPMN is drawn.

## 3. Which level to map to
| What you have | Map to | Notes |
|---|---|---|
| A department, domain or value-chain stage | Level 1 or 2 | Landscape / heat-map work |
| A named business process with an owner (Invoice customer, Manage employee onboarding) | **Level 3** | The normal home of one BPMN process diagram |
| A step or sub-process inside that process | Level 4 | Sub-process, call activity or key task |
| A detailed instruction or work element | Level 5 | Only where the branch has Level 5; do not invent depth |
| An end-to-end flow crossing functions | Several Level 3 nodes | See section 5 and 6 |

## 4. Cross-category boundary rules
Checked against v8.0. Where the PCF deliberately places similar-sounding work in several places, choose by *what the work is for*.

| Topic | Candidates | Rule of thumb |
|---|---|---|
| Payroll | 7.5.4 Administer payroll (10497); 9.5 Process payroll (10732) | Both exist. 9.5 is the transactional/accounting chain (time reporting, pay, payroll taxes). 7.5.4 is HR's administration of payroll within reward and retain. Map the transactional pay run to 9.5; the HR-owned programme/policy side to 7.5.4; note both if the client's process spans them. |
| Compliance | 11.2 Manage compliance (17467); 12.4.4 Ensure compliance (11047); 8.3.6 Conduct and analyze IT compliance assessments (20743); 9.8 Manage internal controls (10735) | Enterprise-wide compliance framework and regulatory compliance: 11.2. IT-specific assessments: 8.3.6. Financial internal controls over reporting: 9.8. Legal-function compliance programme: 12.4.4. |
| Risk | 11.1 Manage enterprise risk; 8.3 Develop and manage IT resilience and risk; 9.7.5 Monitor and execute risk and hedging transactions | Enterprise/business-unit risk: 11.1. IT and security risk: 8.3. Treasury market/FX/interest risk: 9.7.5. |
| Quality | 4.1.8 Develop quality standards and procedures; 4.3.3 Perform quality testing; 13.3 Manage enterprise quality (17471) | Product quality in manufacturing planning/testing: 4.1.8, 4.3.3. Enterprise quality management system, non-conformance and quality plans across the business: 13.3. |
| Training | 5.2.3 Enable service delivery resources; 7.3.4 Develop and train employees (10473); 8.6.5 Perform service and solution rollout; 8.7.5.4 Maintain service support learning | Workforce-wide learning: 7.3.4. Training that is part of a service delivery or an IT rollout sits in those branches. |
| Warranty | 2.3.4 Define warranty claims; 6.3.2 Process warranty claims (12669); 6.5.4 Evaluate and manage warranty performance | Define warranty terms: 2.3.4. Handle a claim: 6.3.2. Measure and improve: 6.5.4. |
| Recalls | 2.3.5 Develop recall strategy; 6.4 Manage product recalls and regulatory audits (20110) | Strategy at design time: 2.3.5. Running a recall: 6.4. |
| Analytics and information | 8.4 Manage information (20765); 13.8 Develop, manage, and deliver analytics (20959); 3.3.6 Analyze and respond to customer insight | Information architecture, governance and stewardship: 8.4. The analytics project lifecycle (needs to insight): 13.8. Customer-insight use in marketing: 3.3.6. |
| Strategy | 1.2 Develop business strategy; function strategies 3.2, 4.1.1, 5.1.2, 7.1.1, 8.2.1, 9.1.1 | Enterprise strategy: 1.x. A function's own strategy: that function's strategy node. |
| Architecture | 8.2.3 Define and maintain enterprise architecture (20668); 8.5.3 Develop and manage service/solution architecture (20799) | Enterprise architecture governance and principles: 8.2.3. Architecture of a specific service/solution: 8.5.3. |
| Assets | 8.7.7.4 Maintain IT asset records; 9.3.3 Perform fixed-asset accounting; 10.3 Maintain assets; 10.1.4 Manage facilities operations | IT inventory: 8.7.7.4. Ledger treatment: 9.3.3. Physical maintenance: 10.3. Facilities operations: 10.1.4. |
| Procure vs pay | 4.2 Procure materials and services (10216); 9.6.1 Process accounts payable (10756) | Sourcing, ordering, supplier management: 4.2. Paying the invoice: 9.6.1. A procure-to-pay flow touches both. |
| Contracts | 3.5.3 sales proposals/bids/quotes; 4.2.3.3 Negotiate and establish contracts; 12.4.9 Negotiate and document agreements/contracts | Sell-side bids: 3.5.3. Supplier contracts: 4.2.3. Legal drafting/negotiation function: 12.4.9. |
| Sustainability and EHS | 13.10 Manage sustainability; 1.2.3.2 Develop sustainability strategy; 13.9 EHS; 10.4.11 Waste and hazardous goods | Strategy statement: 1.2.3.2. Programme and reporting: 13.10. Safety/environment programme: 13.9. Disposal of hazardous goods at end of life: 10.4.11. |
| Physical products vs services | 4.0 vs 5.0 | Choose by what is delivered: goods through a supply chain (4.0), or a service through a delivery system (5.0). A firm doing both uses both. |
| Service/repair | 4.4.5 Deliver last mile delivery services; 6.3.4 Service products | These two branches mirror each other. Delivery of goods: 4.4.5. After-sales service and repair: 6.3.4. |
| Customer data | 3.5.2.5 Manage customer master data (14208); 6.x | Customer master data is a sales-plan activity (3.5.2.5). |
| Projects | 13.2.3 Manage projects (16410); 5.4 Deliver service to customer (20058) | Internal project-management discipline: 13.2.3. A project delivered to a customer as a service: 5.4. |

## 5. End-to-end flows mapped onto the functional PCF
The PCF is functional; end-to-end flows cut across categories. The table below is **this skill's starting map**, built from the v8.0 dataset: trim it to what the client actually does. APQC itself publishes end-to-end process maps based on the PCF, with related KPIs and benchmarks for the most common end-to-end processes (its *End-to-End Process Maps and Measures* collection, mostly member content that this skill has not loaded). Where the client has access, prefer APQC's maps and reconcile them to this table; never present this table as APQC's. End-to-end visibility is also the top priority and the most-cited process management challenge in APQC's 2026 survey (see `process-management-practice.md`).

| Flow | PCF nodes (v8.0) |
|---|---|
| Lead to order | 3.5.1 Manage leads/opportunities; 3.5.3 Develop and manage sales proposals, bids, and quotes; 3.5.2 Manage customers and accounts; 3.5.4 Manage sales orders |
| Order to cash | 3.5.4 Manage sales orders; 4.4.3 Operate warehousing; 4.4.4 Operate outbound transportation (physical goods) or 5.4 Deliver service to customer (services); 9.2.2 Invoice customer; 9.2.3 Process accounts receivable; 9.2.4 Manage and process collections; 9.2.5 Manage and process adjustments/deductions |
| Procure to pay | 4.2.1 Provide sourcing governance; 4.2.3 Select suppliers and develop/maintain contracts; 4.2.4 Order materials and services; 4.4.2 Plan and manage inbound material flow; 4.2.5 Manage suppliers; 9.6.1 Process accounts payable |
| Plan to produce | 4.1 Plan for and align supply chain resources; 4.3 Produce/Assemble/Test product |
| Record to report | 9.3.2 Perform general accounting; 9.3.4 Perform financial reporting; 9.3.1 Manage financial policies and procedures |
| Hire to retire | 7.2 Recruit, source, and select employees; 7.3 Manage employee onboarding, training, and development; 7.5 Reward and retain employees; 7.6 Redeploy and retire employees; 7.7 Manage employee information and analytics |
| Idea to launch | 2.2 Generate and define new product/service ideas; 2.3 Develop products and services; 2.1.2 Manage product and service life cycle |
| Issue to resolution (customer) | 6.2.2 Manage customer service problems, requests, and inquiries; 6.2.3 Manage customer complaints; 6.2.4 Process returns |
| Return to refund | 6.2.4 Process returns; 4.4.2.4 Manage flow of returned products; 9.2.5 adjustments/deductions |
| Incident to resolution (IT) | 8.7.8 Operate IT user support (incl. 8.7.8.1 triage, 8.7.8.5 resolve); 8.7.5.9 Triage IT service delivery incidents; 8.7.6.5 Respond to unplanned operational issues |
| Request to fulfil (IT) | 8.7.8.3 Manage IT user requests; 8.1.5 Develop and manage IT service levels; 8.2.4.3 Define IT service catalog |
| Change and release (IT) | 8.6.1 Develop and manage service/solution deployment strategy; 8.6.3 Manage change deployment control; 8.6.4 Implement technology solutions |
| Identity and access (IT) | 8.3.8 Manage IT user identity and authorization |
| Strategy to execution | 1.2 Develop business strategy; 1.3 Develop and measure strategic initiatives; 13.2 Manage portfolio, program, and project; 13.7 Measure and benchmark |
| Risk to resilience | 11.1 Manage enterprise risk; 11.2 Manage compliance; 11.4 Manage business resiliency; 8.3 Develop and manage IT resilience and risk |
| Change management | 13.4 Manage change (13.4.1 Plan, 13.4.2 Design, 13.4.3 Implement, 13.4.4 Sustain) |

## 6. Multi-mapping and roll-up rules
- Record one **primary** mapping per item; the primary is what coverage counts use. Secondaries are for traceability.
- An end-to-end flow gets several Level 3 mappings; mark the owning function's node as primary.
- When a node's ID occurs at two numbers (see `source-quirks.md`), pick the number matching the surrounding context and record the ID; roll-ups by ID will deduplicate.
- Roll up by Level 2 for executives, Level 3 for programme leads. `pcf.py rollup <map.csv> --level 2 [--scope N]`.

## 7. When nothing fits
1. Say so plainly: "No exact node in v8.0."
2. Map to the nearest parent (usually a Level 3 or Level 2 node) and write why the children do not fit.
3. If a local extension is genuinely needed, label it a **local extension** under that parent (e.g. `9.2.2.x1 Local: ...`). Never allocate a 5-digit ID: only APQC issues those. Flag it for submission to pcf_feedback@apqc.org if it looks like a real gap.
4. Check the other candidate categories once before concluding there is a gap: the PCF repeats concepts in several categories.

## 8. The classification record (output template)
| Item | Primary PCF | Level | Secondary | Confidence | Rationale | Alternatives rejected | Open question |
|---|---|---|---|---|---|---|---|
| (client's name for it) | `9.2.4 [10745] Manage and process collections` | 3 | 9.2.5 | High / Medium / Low | one sentence on why | what and why not | what would raise confidence |
Cite as `APQC PCF v<version> <number> [<id>] <name>`. Mention the version once in prose too.

## 9. Worked example
*"Our team contacts customers whose invoices are 30+ days late, agrees payment plans, and writes off small balances."*
- Search: `pcf.py search "chase overdue invoices payment plan write off" --level 3,4` returns 9.2.4 Manage and process collections (10745) and its children.
- Neighbourhood: 9.2.3 AR is about receiving and applying cash; 9.2.5 is adjustments/deductions disputes; 9.2.4 children cover delinquent-account analysis, correspondence/negotiation, adjustments/write-offs.
- Record: primary 9.2.4 (Level 3, high); secondary 9.2.5 (Level 3, low: only if disputes are handled by the same team). Activity-level hints: 9.2.4.3 Correspond/Negotiate with delinquent accounts; 9.2.4.5 Process adjustments/write off balances. No definitions are available, so these are matches on names, not definitions.
