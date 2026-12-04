# SIPOC: scoping a process between the PCF and BPMN

Source: *SIPOC Template* for "Curating Digital Content", 8 pages, filed under resource number **K08431** (user-supplied). The text carries no APQC branding or copyright line, and the worked example is a school-district content-curation case dated 12/11/14. Use it for the **method and template**; it is not part of the PCF and its example is not PCF content. No reuse licence is stated, so quote sparingly.

Sections marked **Skill guidance** are this skill's mapping, not the template's.

## Contents
1. What SIPOC is for (as stated)
2. The ten steps (as stated, condensed)
3. Template details worth keeping
4. From high-level SIPOC to process maps
5. The worked example and its caveats
6. Skill guidance: SIPOC and the PCF
7. Skill guidance: SIPOC to BPMN
8. Skill guidance: workflow and quality rules
9. Command

## 1. What SIPOC is for (as stated)
An "at a glance" overview of a process that can be **linked to core processes of the organisation**, giving the big picture of the system the process sits in. The template lists these purposes: define the start and stop boundaries (and project scope); clarify upstream suppliers and their inputs; identify downstream customers (internal and external) and the outputs they seek; identify unintended waste output by the process; identify key input, process and output measures; help identify process ownership; help with day-to-day roles and responsibilities.

## 2. The ten steps (as stated, condensed)
1. **Name the process** succinctly in the title.
2. **Define scope**: the beginning and end, so the team stays on the suspect process without drifting too far upstream or downstream.
3. **List outputs and their customers**: a product, report or service; does it feed another process? Customers may be people, departments or processes; stakeholders may have a stake without being direct customers.
4. **Identify customer requirements**: do not guess; get direct input from the primary users or recipients, include internal customers, and translate the Voice of the Customer into measurable terms.
5. **List suppliers and inputs**: ask "if I don't have this, we cannot complete the process". Inputs are consumables that change during the process. Mark suppliers internal or external, and note whether the team can influence a supplier whose input falls short.
6. **Identify guides and enablers** (section 3).
7. **List requirements for inputs** and confirm they have been communicated to the supplier.
8. **Draw a high-level flow chart**: major steps only; **more than 7 blocks means too detailed**; use simple verb-noun descriptions.
9. **Validate** with people who know the process well: the process, inputs, outputs and customers.
10. **Identify key measures**: quality of input and output; capability of the process to meet customer requirements; Voice of the Customer feedback on whether outputs met requirements.

## 3. Template details worth keeping
- **Columns:** Suppliers | Inputs | Process Steps | Outputs | Customers. The worked example marks each supplier **(I)** internal or **(E)** external, and customers likewise.
- **Guides** (this template's extension of plain SIPOC): anything that describes the when, why or how of a process or activity. The events that start or end the process are guides, as are policies, regulations and standards.
- **Enablers:** the resources or assets used to turn inputs into outputs: human resources, systems, facilities, tools, equipment, any reusable resource.
- **Closing sheet (page 8):** three small tables to complete after the SIPOC: *Input requirement / Key performance indicator*, *Output requirement / Key performance indicator*, and *Process capability / Key performance indicator*.
- **Wording:** steps are simple verb-noun blocks (PCF names are already verb-noun).

## 4. From high-level SIPOC to process maps
- A SIPOC normally covers only the very high-level steps of a complex process. If the process is complex, run a SIPOC for **each** high-level step, to reach the level where the sub-processes are clear.
- Two prompts in the template's picture: "Are we far enough into the high-level process to begin developing process flowcharts/maps?" and "What are the handoffs to the next process step?"
- Once the specific steps are known, put the **map into a swim-lane format** to show handoffs of inputs and outputs; deeper detail goes in **sub-process maps**. The template's sub-process example is a *Field Dispatch* swim lane (review service ticket, decision on whether a part is needed, approval, reassign or close the ticket) ending with "Is there a handoff for the next process?"

## 5. The worked example and its caveats
*Curating Digital Content* (10 suppliers, 14 inputs, 3 process steps, 4 outputs plus teacher-noted outputs, 7 customers):
- **Steps:** Aggregate objects (acquire/harvest internet content; develop internal content); Operationalize (select, tag, organise, deploy); Review objects.
- **Follow-on blank SIPOCs:** Aggregating, acquiring and developing objects (shown with *Review objects* and *Acquire objects*); Operationalizing content (*Tag, Organize, Deploy objects*); Reviewing content (*Collect feedback, Review usage data, Determine future use or discard object*).
- **Caveats:** it is an education/content-management case from 2014, with local terms (a content platform, state standards); it mixes inputs and enablers in one list (for example "Technology", "Training", "Assessment tools"), which the template's own guide/enabler distinction would separate; the step order differs between the overview and the follow-on page, which the note calls illustrative; the word "Venders" is a typo in the source. Copy the structure, not the content.

## 6. Skill guidance: SIPOC and the PCF
| SIPOC element | PCF link |
|---|---|
| Process name and boundary | A **Level 3 process** in the PCF; put the tag in the header (`APQC PCF v8.0 9.2.4 [10745] ...`). This is the "link to core processes" the template asks for |
| Process steps (major, up to 7, verb-noun) | The node's **Level 4 children** as a checklist of candidates. In v8.0, 202 of 362 Level 3 processes have 1 to 7 children (they fit the 7-block rule), 46 have more than 7 (group or choose), and 114 have none (list steps from evidence) |
| Suppliers and inputs | The upstream processes that produce the inputs: find the neighbouring PCF nodes (see the flow table in `classification-method.md` section 5), then confirm with the people involved |
| Customers and outputs | Downstream processes and recipients, mapped the same way; internal customers are often other PCF nodes |
| Key measures and KPIs | Define each measure with the OSB glossary where it has an entry (`pcf.py gloss "<term>"`); APQC measures for PCF nodes are in a separate collection not loaded here |
| Process ownership | Name the owner in the SIPOC header and the register (governance tenet; `process-management-practice.md` section 3) |
| One SIPOC per high-level step | The next level down: a SIPOC at Level 3 has Level 4 steps; a deeper SIPOC or a BPMN map can take a Level 4 node with its Level 5 tasks |

## 7. Skill guidance: SIPOC to BPMN
| SIPOC content | BPMN treatment |
|---|---|
| Start and stop boundary, start/end events (guides) | Start event and named end events (outcomes); keep the start trigger as the event definition |
| Suppliers and customers | Participants: external parties as separate pools with message flows; internal ones as lanes (this is what the (I)/(E) marking is for) |
| Inputs and outputs | Messages, data objects or data stores at the hand-offs; keep the SIPOC wording as the name |
| Policies, regulations, standards (guides) | Documentation or annotations on the process; a business rule task where a decision is codified |
| Enablers (people, systems, tools, facilities) | Lanes for roles; system participants or data stores for systems; annotations for tools and facilities |
| 3 to 7 high-level steps | A short overview process, or collapsed sub-processes that each drill down to a map |
| Hand-offs ("what are the handoffs to the next step?") | Message flows between pools; sequence flows across lanes within a pool |
| Requirements and KPIs | Analysis sidecar fields (for example `kpi`, `requirement`), tagged stated, observed or assumed |
| Validation (step 9) | The BPMN skill's evidence ledger and its open-questions list |

## 8. Skill guidance: workflow and quality rules
1. **Classify first:** place the process at Level 3 (`classification-method.md`).
2. **Generate the skeleton:** `pcf.py sipoc <ref>` (section 9).
3. **Fill suppliers, inputs, outputs, customers, requirements and KPIs from the people who run the process.** The template is explicit: do not guess requirements. A skeleton filled from imagination is worse than a blank one. If you must propose entries, mark them *inferred* and list them as open questions.
4. **Respect the 7-block limit** for the overview; keep the detail for the map.
5. **Validate** with people who know the process (step 9) before drawing BPMN.
6. **Then model** with the `bpmn` skill using the mapping in section 7; tag the diagram with the same PCF reference.
7. **Do not present** a SIPOC as a process model or as evidence of how work flows: it is a scoping and context tool.

## 9. Command
```bash
python <skill-dir>/scripts/pcf.py sipoc 9.2.4 -o sipoc_collections.md        # Markdown skeleton (default)
python <skill-dir>/scripts/pcf.py sipoc 3.5.3 -o sipoc_bids.xlsx             # workbook: SIPOC, KPIs, Notes sheets
```
The skeleton has the PCF tag, scope and owner lines, the five SIPOC columns (steps pre-filled from PCF children with their number and ID; everything else marked "from evidence"), guide and enabler prompts, and the three requirement/KPI tables from page 8 of the template. It warns when the node is Level 1 or 2 (too broad), has no children, or has more than 7 children, and carries the APQC attribution. The output format follows the file extension (`.md` or `.xlsx`).
