# Process management practice: the Seven Tenets, APQC's 2026 survey findings, and APQC resources

The PCF is the taxonomy (what processes exist and what to call them). These sources describe the **practice** of managing processes. Merge them in when the conversation is about governance, ownership, maturity, improvement programmes, end-to-end processes or how to make process work stick, not just where a process sits.

Sources (all APQC, user-supplied):
- **K06312**, *APQC's Seven Tenets of Process Management: Supporting Content and Best Practices*, February 2025.
- **K04202**, *Now in the Resource Library: Process and Performance Management (PPM)*, April 2026.
- *The 2026 Process & Performance Management Playbook: What's Working, What's Not, and Where to Focus Now* (2026; draws on a survey run in November 2025).

## Contents
1. How these relate to the PCF
2. The Seven Tenets, aligned to PCF nodes
3. Using the tenets in an engagement (skill guidance)
4. APQC's 2026 survey findings, with their limits
5. Other APQC survey research cited
6. APQC resources that complement the PCF (titles only)
7. Dating, consistency and caveats

## 1. How these relate to the PCF
- Category 13 of the PCF (*Develop and Manage Business Capabilities*) contains APQC's own description of process management as processes: **13.1 Manage business processes** (governance, frameworks, define, performance, improve) and **13.4 Manage change**. The Seven Tenets are the same content seen as a practice model. In the dataset, the tenets' activity lists match PCF 13.1 and 13.4 names almost word for word (see section 2); this is a useful consistency, not a coincidence to explain away.
- The tenets add what the taxonomy lacks: priorities, "value" statements and the claim that governance is the foundation. They do not add new PCF nodes or IDs.
- Run `python <skill-dir>/scripts/pcf.py tenets [--check]` to print the alignment with live node names and IDs; `--check` fails if any referenced node is missing from the loaded dataset.

## 2. The Seven Tenets, aligned to PCF nodes
The tenet names, activities and value statements are as printed by APQC. The PCF references are this skill's alignment (all verified to exist in v8.0). "Match" says how close the wording is.

| # | Tenet | APQC activities (as printed) | PCF v8.0 nodes | Match |
|---|---|---|---|---|
| 1 | **Strategic alignment** | Perform internal analysis; Establish strategic vision; Coordinate and align functional and process strategies | 1.1.3 Assess the internal environment; 1.1.4 Establish strategic vision; 1.2.4 Coordinate and align cross-functional and process strategies | near / conceptual |
| 2 | **Governance** | Define governance approach; Assign process owners; Perform governance activities | 13.1.1.1; 13.1.1.3 Assign and support process ownership; 13.1.1.4 | near |
| 3 | **Change management** | Plan for change; Design the change; Implement the change; Sustain the change | 13.4.1 Plan for change; 13.4.2 Design the change; 13.4.3 Implement change; 13.4.4 Sustain improvement | verbatim / near |
| 4 | **Process models** | Define and manage a process framework (establish and maintain one); Define processes (scope, analyze, map, publish) | 13.1.2 and 13.1.2.1; 13.1.3 with 13.1.3.1 Scope, 13.1.3.2 Analyze, 13.1.3.4 Model and document, 13.1.3.5 Publish | verbatim, except "map" vs "model and document" |
| 5 | **Process performance** | Manage process performance (provide training, support execution, measure and report performance) | 13.1.4 with 13.1.4.1, 13.1.4.2, 13.1.4.3 | verbatim / near |
| 6 | **Process improvement** | Improve processes; identify and select improvement opportunities; manage improvement projects; perform continuous improvement activities | 13.1.5 with 13.1.5.1, 13.1.5.3, 13.1.5.4 | verbatim |
| 7 | **Tools and technology** | Establish and maintain process tools and templates | 13.1.1.2 | verbatim, but the PCF files it under governance (13.1.1) |

At the centre of APQC's wheel sits **Performance results**.

What APQC says about each tenet (paraphrased):
- **Strategic alignment:** how well process management links to organisational objectives; strategy and process management should be integrated, with process measures helping leaders track progress and decide where to change strategy.
- **Governance:** assigns accountability; covers roles, responsibility, oversight, sponsorship and management structures; APQC calls it "the most important of the tenets", and says it often dictates how fast process management is embedded.
- **Change management:** proactively managing change and minimising resistance by engaging stakeholders, usually through a structured process.
- **Process models:** frameworks and models let an organisation see how supporting processes affect core process performance and coordinate improvement, measures and people.
- **Process performance:** measuring, monitoring and controlling processes; the tenet asks "how well do you know your processes" and "how effectively can you identify which changes need to be made".
- **Process improvement:** the goal of process management; improvement without process management "typically results in fragmented, random acts of improvement".
- **Tools and technology:** enable automation and standardisation, support maturity, and make performance trackable.

PCF 13.1 nodes the slides do not name: 13.1.2.2 Identify cross-functional processes; 13.1.3.2.1 Identify published best practices; 13.1.3.3 Identify and denote process control points; 13.1.4.3.1 Identify additional metrics as required; 13.1.5.2 Select process improvement methodology. Use them when scoping a capability review.

## 3. Using the tenets in an engagement (skill guidance)
- **Capability or maturity check.** Walk a client through the seven tenets and map each to its 13.1/13.4 nodes. For each, ask what exists, who owns it and how it is measured. Record findings against the PCF node ids so they roll up with `pcf.py rollup`.
- **Governance first.** APQC's own ranking puts governance on top. Before modelling a process with the `bpmn` skill, confirm a named process owner exists (PCF 13.1.1.3); put the owner in the register's *Process owner* column (`pcf.py export --register`). An unowned process model decays.
- **Process models tenet is where this skill and BPMN live.** Frameworks (13.1.2) are the PCF's job; scope/analyze/model/publish (13.1.3) is the BPMN skill's evidence-led workflow. APQC's "map processes" corresponds to PCF "Model and document processes".
- **Tag sources, not just processes.** When advice comes from these decks, say so: "APQC's Seven Tenets (Feb 2025)" or "APQC 2026 PPM survey", not "the PCF says".
- **Do not turn the tenets into a sequence.** They are a wheel around performance results, not stages.

## 4. APQC's 2026 survey findings, with their limits
Source: the 2026 Playbook and the PPM deck. APQC surveyed process and performance management practitioners in **November 2025**; the PPM deck reports **156 valid participants** and the Playbook says "150+". The Playbook is a summary ("highlights just a portion of the findings"); the complete report, KPI benchmarks and tools sit in APQC's research collection.

| Theme | What the Playbook reports |
|---|---|
| Top focus areas for 2026 | Process management 94%; continuous improvement 89%; data and measurement 76% |
| Three dominant tactical themes | End-to-end process visibility ("#1 priority year over year", driven by better customer experience and scalability); process-thinking culture (siloed functions to value-stream thinking, shared ownership); process maturity (ad hoc to structured, governed systems) |
| Process management challenges | Defining and mapping end-to-end processes 31%; moving to a process-thinking culture 30%; improving maturity 29% |
| Continuous improvement challenges | Building a continuous improvement culture 51%; systematically identifying opportunities 46%; aligning efforts across the organisation 34% |
| Technology | 82% are investing in digital tools and technologies, but most report only partial integration across functions; many BPM teams are still relatively new and most are seen as only "somewhat effective" |
| Measurement | Heavy reliance on financial results 74%, margins 66%, customer satisfaction 54%; innovation, idea quality and long-term value drivers are often under-measured; KPIs are used in decisions only "some of the time" by many |
| "The Big Shift" | functional optimisation to end-to-end thinking; projects to continuous improvement systems; tools to culture and behaviour change |
| What high performers do (APQC's four) | culture over compliance; end-to-end ownership ("the business owns the process", not "the process team"); portfolio-based prioritisation of improvement by value, risk and impact; measurement that drives decisions (KPIs aligned to strategy, real-time data) |
| APQC's headline | "This isn't a strategy problem. It's a system and culture problem." |

**How to quote these correctly.** They are *APQC survey results from a small practitioner sample*, reported without the question wording or whether respondents could choose several options in the documents supplied. Say "in APQC's November 2025 survey of 156 practitioners, 31% named defining and mapping end-to-end processes as a top challenge". Do not say "31% of organisations worldwide", do not add the figures together, and do not present them as benchmarks of a client's performance. The percentages are context for client conversations, not evidence about a particular client.

**Why this matters for the skill (guidance).** The most-cited process management challenge is defining and mapping end-to-end processes, and end-to-end visibility is APQC's reported number one priority. That is precisely where PCF classification (a shared language and a map of where work sits) plus BPMN (how it flows) earns its keep; lead with end-to-end processes when a client asks where to start, and show the business owner, not the process team, as accountable.

## 5. Other APQC survey research cited in the PPM deck
- Change management practices survey, August 2025 (report; articles on change readiness and the change equation; Change Management Toolkit).
- Strategic planning and organisational agility survey, July 2025 (report; top five methodologies; balanced scorecards).
- Best Practices in Applying Process Frameworks, run bi-annually, March 2025 edition (how organisations adopt and implement process frameworks).
- Best practices in organisational productivity (survey, plus articles and a webinar); process-driven project management (the "process-project intersection": shared practices include RACI and role clarity, risk analysis, stakeholder analysis, content and knowledge management, governance structures).
- Current/upcoming: *Knowledge and Process Productivity*; *Generative AI Practices*.
These are listed by title only in the supplied PPM deck, so do not describe their findings. One related APQC article (30 September 2026, organisational productivity research, N=672 on its charts) was supplied in full; its figures and a vendor-sponsored section are covered in `case-studies.md` section 4. Which report that article draws on is not stated in it.

## 6. APQC resources that complement the PCF (titles only)
The decks point to these; the supplied documents contain only titles and links. The Seven Tenets deck says its links go "mostly" to APQC **member-only** content that needs a registered login. Claude cannot open member content. Suggest a resource as a pointer when it fits, say its access may need membership, and never describe its contents.
- **PCF v8.0 in Excel and PDF**, and the **"PCF Version 8.0 Process Definitions and Key Measures Collection"** (this is where definitions and measures live; the loaded dataset has neither). The deck does not say whether these are free or member-only. If the user can supply the Excel, load the definitions per `industry-frameworks.md` section 5.
- **"How to Apply the Process Classification Framework"**, and a short article series on introducing, understanding, applying and leveraging the PCF, plus a PCF FAQ.
- **End-to-End Process Maps and Measures** collection: APQC describes end-to-end process maps *based on the PCF*, combined with KPIs and benchmarks for the most common end-to-end processes; plus "Applying End-to-End Processes", "Creating End-to-End Processes", and an infographic on governance and roles for end-to-end processes. (See the correction in `classification-method.md` section 5.)
- PCF-based tools mentioned in the tenets deck: a *Current State Assessment: How to Use a Process Classification Framework* guide; a *PCF-Based Risk Assessment Tool*; *Creating Process Definitions*, *Building Process Maps* and *Analyzing Processes* ("How to Use a Process Classification Framework").
- Other: *Measurement Alignment Worksheet*, *Common Process Management Roles*, *Change Management Toolkit*, the Seven Tenets "in Depth" content collection, a Certified Process Manager course and self-paced courses (Process Analysis Techniques, Designing End-to-End Processes, Process Framework Essentials, Process Design Essentials, Process Management Essentials).
- **Benchmark content:** the Sales, Marketing and Customer Service key benchmarks collections show median values from APQC's Open Standards Benchmarking (OSB) database; 25th/75th percentiles and extra peer-group cuts need a benchmark licence or the Benchmarks on Demand tool, depending on membership. Practice reports cover sales strategy, managing sales orders, marketing and customer service. Treat OSB as the benchmark source the PCF feeds; never quote benchmark values unless the user provides them. The terms behind OSB measures are defined in the OSB glossary (`osb-glossary.md`).

## 7. Dating, consistency and caveats
- The Seven Tenets deck is dated **February 2025**, before PCF v8.0 (February 2026). Its activity names align with the v8.0 names checked here; if a later PCF release renames 13.1 nodes, re-run `pcf.py tenets --check`.
- The decks' footers mix © years (2023 and 2025); treat the cover dates as the dates.
- Member-count wording differs across APQC documents: the PCF PDF says APQC partners with "more than 1,000 member organizations"; the PPM deck says "more than 500". Quote one only with its source, or avoid the number.
- The Playbook's stated sample ("150+") and the PPM deck's ("156 valid participants") are consistent; use 156 where you need a number and cite the PPM deck.
- None of these documents define PCF elements, supply measures, or change the dataset.
