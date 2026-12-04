# Resourcing and skills management in consulting and IT services firms

A study of how consulting firms, IT integrators and consultancies supply people to client work, and how to model it with the PCF. Reuse it for any services firm whose product is people's time and expertise.

## Contents
1. What APQC already has, and what it lacks
2. What the industry does (study findings)
3. How it is modelled (a worked structure)
4. Reliability of the evidence
5. Applying it

## 1. What APQC already has, and what it lacks
- **Cross-industry v8.0, 5.2 Manage service delivery resources:** demand forecasting (5.2.1: monitor pipeline, baseline and consensus forecasts, availability of skills, forecast accuracy), resource plan (5.2.2: skills taxonomy, create plan, match demand with capacity, skills and capabilities, collaborate with suppliers and partners, monitor capacity and availability) and enablement (5.2.3: training). Also 5.4.1.6 *Identify, select, and assign resources* and 5.4.3.4 *Release resources* within an engagement.
- **Other editions:** *Manage workforce scheduling* (ID 20132) with *Receive required resources/skills and capabilities* (20133) and *Manage resource deployment* (10517) appears in Healthcare Provider, Aerospace and Defense and Airline, not in cross-industry. It is the best APQC anchor for allocating people (graft it: `{"op":"graft","from":"aerospace-defense@7.2.2","ref":"7.6.6","under":"5.2"}`).
- **What is missing for consulting:** a skills *inventory* lifecycle (validation, expiry, trigger-based refresh), availability and roll-off forecasting, the request-to-booking workflow, bench management, utilization and pyramid management, and resource governance. The OSB glossary defines only call-centre agent utilization, not consultant utilization, so measures must be defined locally.

## 2. What the industry does (study findings)
- **Three delivery models:** project work (fixed scope; time-and-materials or fixed fee), **staff augmentation** (billed embedded capacity, not outcomes) and managed services (recurring retainer). The mix drives utilization and margin; targets differ by model.
- **"Body shopping"** is the Indian-IT-industry term (from the 1990s) for recruiting people and supplying them to clients on time-and-materials terms, often onshore; now often pejorative for supplying people without owning outcomes. It is positioning, not process: the allocation machinery is the same under any contract type. Model the *mix decision* in strategy, not a separate process.
- **Process shape (consistent across independent sources):** capture demand from pipeline as confirmed, tentative and speculative; compute role-level capacity net of leave and non-billable time; match on skills, availability, location and cost; test options against delivery risk, utilization and margin; use soft bookings before contracts and hard bookings after; confirm with engagement leadership and, in IT staffing, often the client; replan weekly.
- **Skills inventory:** taxonomy and proficiency scale; capture from self-assessment, manager review, certifications and project history; validate (self-reports alone are unreliable); track certification expiry; refresh at trigger events such as engagement close; role profiles define required skills.
- **Bench:** people available but not on billable work. Good practice allocates before bench begins (pre-bench alerts from roll-off dates), uses bench productively (training, certification, accelerators, pre-sales) and tracks duration, rate and cost. Some bench is deliberate.
- **Governance:** central allocation versus decentralised (team leads allocate); a weekly resource meeting with delivery, finance and sales; rules for subcontractor fill.

## 3. How it is modelled (worked structure)
Under 5.2 (APQC's 5.2.1 to 5.2.3 kept): 5.2.4 *Manage people skills inventory*; 5.2.5 *Manage people availability and capacity*; 5.2.6 *Manage workforce scheduling and allocation* (APQC 20132 renamed, with 20133 and 10517 and nine added steps); 5.2.7 *Manage bench and redeployment*; 5.2.8 *Manage utilization and team shape*; 5.2.9 *Govern resource management*. Strategy: *Decide the mix of project, staff-augmentation and managed-service work* (1.2.3). Delivery: *Define staffing and delivery models by engagement type* (5.1.2). HR keeps *Plan hiring, training and acquisition to close forecast skills gaps* (7.1) and APQC's *Manage examinations and certifications* (7.3.4.6). Finance keeps margin and pricing (9.1), not utilization. **One home per concept:** utilization, bench and certification tracking each live in one place; other areas link.

## 4. Reliability of the evidence
Nearly all sources are professional-services or skills-software vendors (Accelo, Rocketlane, Kantata, Planview, Birdview, KEBS, Workhint, MuchSkills, iMocha) plus two Wikipedia articles. They agree strongly on **process shape**, which is why it is used. Their **numbers** (utilization targets of 70 to 80%, an SPI Research industry average of 66.4% for 2025, bench-rate targets) are second-hand marketing figures: do not adopt them as a client's targets or quote them as benchmarks; point to SPI Research or TSIA directly if a benchmark is needed. Elements built from this study are tagged `evidence:industry` and still need the client's confirmation.

## 5. Applying it
1. Check what the base already has: `pcf.py tree 5.2 --depth 3`.
2. Graft APQC 20132 rather than inventing a scheduling element; add the consulting steps beneath it.
3. Give each concept one home and link the rest (one definition of utilization, one bench process).
4. Tag each addition with its evidence level and source; send the `evidence:industry` and `validate:internal` ones to the owners (resource managers, practice leads, HR, finance).
5. Run a SIPOC workshop on the allocation process (`pcf.py sipoc <ref>`), then model it in BPMN with the `bpmn` skill. The template caps a SIPOC at seven blocks; the allocation process has more candidate steps and must be grouped.
6. Define the measures locally (utilization, bench rate, time to staff, skills coverage, forecast accuracy) with the firm's own definitions.
