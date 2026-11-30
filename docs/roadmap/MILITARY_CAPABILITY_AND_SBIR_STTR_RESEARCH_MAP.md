# Military AVA Capability Blueprint and SBIR/STTR Research Map

**Owner:** JGA Enterprises  
**Program:** AVA / OASIS  
**Status:** Research and architecture plan. This is not a deployment authorization, certification, or claim of completed implementation.  
**Last updated:** 2026-11-29

## 1. Executive objective

Develop and evaluate a local-first, evidence-governed platform that helps authorized military operators and administrators monitor, harden, investigate, and recover multiple heterogeneous computing systems. AVA coordinates approved capabilities; it does not replace command authority, existing mission systems, security officers, or human judgment.

The research proposition is **multi-system integrity and operational resilience**: make system state observable, information provenance traceable, faults containable, recovery candidates verifiable, and modular capabilities governable.

## 2. Scope and boundaries

In scope:
- Defensive system inventory, health, configuration, integrity, and dependency monitoring.
- Controlled ingestion and validation of authorized data.
- Detection and containment of simulated or observed faults.
- Evidence preservation and auditable incident timelines.
- Verification of backups/checkpoints before authorized restoration.
- Offline and degraded-mode continuity for explicitly approved local functions.
- Resource-aware workload and memory management.
- AI assurance, model/tool identity, output provenance, and permission enforcement.
- Modular Clip Brick development, qualification, admission, monitoring, update, and revocation.
- Human-supervised decision support, maintenance analysis, and continuity planning.

Out of scope:
- Autonomous weapons control, targeting, engagement, or lethal-force decisions.
- Offensive cyber operations, unauthorized access, exploitation, or persistence.
- Unsupervised command decisions or self-granted privileges.
- Classified, CUI, export-controlled, or otherwise restricted data in this repository.
- Claims of fielding, ATO, accreditation, certification, or production security absent formal evidence.

Experiments use isolated test environments, synthetic or explicitly authorized data, and documented safety controls.

## 3. Target architecture

### OASIS rooms
- **Controller Room:** coordinates authorized services, workload scheduling, status aggregation, alerts, and human approval workflows.
- **Proof Room:** stores verification results, test artifacts, provenance, audit records, baseline comparisons, and recovery evidence. It must be protected from the components it evaluates.
- **Braid Room:** executes admitted Clip Bricks and approved workloads through bounded interfaces.

These are logical security and responsibility boundaries; they may use separate machines or isolated processes. Logical separation alone does not prove independent failure domains.

### Component responsibilities

| Component | Intended responsibility | Evidence caveat |
|---|---|---|
| AVA | Analysis, correlation, explanation, recommendation, coordination | Model output is not authority or verified fact |
| OASIS | Local operating environment and room separation | Runtime integration remains to be demonstrated |
| BCT | Modular capability composition and governed data paths | Measure integration overhead |
| SB688 | Fail-closed containment boundary | Requires OS-enforced controls and adversarial testing |
| SB689 | Admission and verification boundary | Requires production identity, signatures, key custody, and revocation |
| SB690 | Controlled transaction boundary | Requires durable transaction and replay guarantees |
| SB712 | Independent witness/quorum concept | Witnesses must be independent; no self-certification |
| IronLink 3 | Governed communications/control plane | Requires authenticated IPC, freshness, replay protection, and network tests |
| Stitch | Persistent data, chunk integrity, provenance, and recovery support | Must prove durability and recovery through fault injection |
| Phoenix | Authorized restoration from verified checkpoints | Must never restore an unverified checkpoint |
| Watchdog / Patrol | Health, heartbeat, drift, and fault observation | Monitoring does not authorize remediation |
| Clip Bricks | Modular capabilities with bounded interfaces and permissions | Each Brick requires qualification and lifecycle controls |

## 4. Required capability areas

### 4.1 Multi-system hardening and asset visibility
Discover and inventory authorized nodes, services, software, devices, and dependencies. Establish approved baselines for configuration, identity, versions, permissions, and integrity. Detect unauthorized changes, unsupported components, vulnerabilities, and misconfigurations. Integrate with existing endpoint, identity, logging, vulnerability, and configuration-management systems rather than replacing them by default.

### 4.2 Monitoring and operational picture
Collect health, availability, resource, integrity, and security telemetry through documented interfaces. Correlate events across nodes while preserving source, timestamp, and confidence. Display healthy, degraded, disconnected, quarantined, recovery-pending, and failed states distinctly. Explain alerts with evidence, affected dependencies, uncertainty, and recommended next steps. Measure coverage, latency, dropped telemetry, and false-positive/false-negative rates.

### 4.3 Controlled ingestion and data integrity
Receive data into an untrusted boundary before it becomes operationally trusted. Authenticate source identity; validate signatures where supported; check hashes, schema, timestamps, freshness, provenance, classification markings, and policy. Detect duplicates, malformed records, inconsistencies, and suspicious values. Quarantine failed or unresolved inputs and preserve the evidence. Release only data that passes applicable verification, validation, and authorization policy.

### 4.4 Corruption and resilience testing
Use an isolated cyber range or lab to inject controlled faults into synthetic systems: file/database corruption, missing or duplicated records, invalid signatures, stale/replayed messages, configuration drift, application crashes, dependency failures, storage/network interruptions, bounded resource exhaustion, and Clip Brick faults. Record baseline, injection method, expected behavior, observed result, detection time, containment time, data loss, recovery time, and residual risk. Never run destructive tests against operational systems.

### 4.5 Quarantine, recovery, and continuity
Isolate through pre-approved bounded controls. Preserve forensic evidence before remediation where feasible. Identify candidate checkpoints and verify integrity, provenance, age, and dependencies. Require human approval for protected or mission-impacting restoration. Restore in a controlled sequence and independently verify before rejoining. Preserve failed attempts and incident history. Define recovery objectives with mission owners: RTO, RPO, service priorities, and acceptable degraded modes.

### 4.6 Offline and degraded operations
Continue only explicitly authorized local functions when central connectivity is unavailable. Enforce local identity, policy, and capability limits. Queue outbound synchronization safely. Revalidate freshness, signatures, provenance, and conflicts on reconnection. Make disconnected, stale-policy, degraded, and quarantine states visible. Define safe-stop behavior when local policy or trust material expires.

### 4.7 Drift and dependency monitoring
Compare current configuration and behavior against versioned approved baselines. Correlate changes with approved maintenance windows and signed updates. Map upstream/downstream dependencies and likely service impact. Distinguish expected change, unknown change, and confirmed policy violation. Recommend rollback only from known-good, verified states.

### 4.8 Resource-aware computing
Implement and benchmark COLD/WARM/HOT: COLD is persistent history/archive; WARM is staged/frequently used data on SSD; HOT is the active working set in RAM. Evaluate lazy loading, bounded caches, chunk retrieval, deduplication, compression, process lifecycle, and workload scheduling. Measure total overhead, including indexes, metadata, replicas, caches, CPU, storage I/O, and network traffic. Do not claim savings without repeatable before/after benchmarks on specified hardware and workloads.

### 4.9 AI assurance and human authority
Record model/provider/version, configuration, tool policy, and input provenance. Apply least privilege to models, tools, agents, and services. Separate observations, verified facts, inferences, predictions, and recommendations. Expose uncertainty and supporting evidence. Test prompt injection, data-exfiltration attempts, tool misuse, policy bypass, and model-update regressions in safe evaluation. Require independent policy enforcement for protected actions; the model cannot grant itself authority.

### 4.10 Software supply chain and Clip Brick lifecycle
Every Brick should carry a signed/versioned manifest, source and build provenance, SBOM, dependency list, permissions, resource/network limits, test evidence, rollback plan, and revocation status.

Qualification lifecycle:
1. Discover and quarantine.
2. Verify identity, signature, manifest, and provenance.
3. Inspect dependencies and SBOM.
4. Validate permissions, scope, resource limits, and network policy.
5. Run functional, security, fault, drift, and resource tests in isolation.
6. Verify compatibility and integration contracts.
7. Independently review evidence.
8. Obtain approval for the exact digest and version.
9. Admit with scoped, time-bounded capabilities.
10. Monitor continuously; requalify updates and revoke when required.

Passing a Brick's tests does not certify the overall platform.

### 4.11 Predictive maintenance and decision support
Analyze historical telemetry for degradation patterns. Provide forecasts with confidence, evidence, and limitations. Map recommendations to approved maintenance data and dependencies. Keep prediction distinct from confirmed fault. Mission priorities and consequential decisions remain with authorized personnel.

### 4.12 Incident evidence and audit
Preserve event time, source identity, system state, hashes, policy version, decisions, approvals, actions, and verification results. Protect logs against unauthorized alteration and deletion. Use trusted time and external anchoring where required. Export records for independent investigation. Test evidence completeness, tamper detection, retention, and clock uncertainty.

### 4.13 Interoperability and legacy integration
Use documented APIs and adapters with explicit schemas and version contracts. Validate data mappings and preserve provenance across transformations. Support staged integration with existing identity, logging, endpoint, backup, and configuration systems. Test failure isolation so an adapter cannot compromise the core. Avoid requiring wholesale replacement of existing mission systems.

## 5. Trust and operating flow

1. Authorized source submits data to an untrusted ingestion boundary.
2. Verify identity, signature, freshness, and integrity.
3. Validate schema, provenance, and policy.
4. Quarantine failures and unresolved inputs; preserve evidence.
5. Record verification results in the Proof Room.
6. Controller Room correlates findings and applies policy/human approval.
7. Braid Room executes only admitted Clip Bricks and approved workloads.
8. Monitor drift and health continuously.
9. On fault: contain, preserve evidence, verify checkpoint, obtain authorization, restore, independently verify, then rejoin.

## 6. SBIR/STTR research strategy

DoW SBIR/STTR proposals must respond to an active applicable solicitation/topic; unsolicited proposals are not accepted. The exact topic, BAA/CSO, component instructions, eligibility, deadlines, page limits, budget, and data-rights terms control. Verify all details in the official Defense SBIR/STTR Innovation Portal before submission.

### Proposed Phase I feasibility question
Can an evidence-governed architecture detect, contain, investigate, and recover from controlled integrity and availability faults across multiple heterogeneous nodes while maintaining bounded authority and measurable resource overhead?

Proposed work packages:
- WP1: Threat model, use cases, baseline architecture, acceptance criteria.
- WP2: Three-node isolated testbed and authenticated node identity.
- WP3: Ingestion, integrity verification, provenance, and quarantine.
- WP4: Configuration drift and cross-node health monitoring.
- WP5: Controlled fault injection, evidence preservation, checkpoint verification.
- WP6: Human-authorized recovery and independent post-recovery verification.
- WP7: Clip Brick admission and resource measurement.
- WP8: Independent evaluation, limitations, and Phase II plan.

Proposed deliverables: system/interface specification; threat model; reproducible test harness and synthetic datasets; fault-injection and recovery demonstration; raw test logs and evidence register; performance/resource benchmark; risk register; Phase II plan.

### Proposed Phase II
Develop a hardened multi-node prototype with authenticated IPC and key lifecycle, independent evidence anchoring, failure-domain separation, offline/degraded mode, controlled reconnection, expanded identity and supply-chain assurance, AI assurance, interoperability adapters, scalable monitoring, dependency mapping, resource scheduling, and independent cybersecurity assessment in an approved environment.

### Phase III transition
Phase III is not SBIR/STTR-funded. Pursue transition through an identified government customer, program office, prime contractor, procurement vehicle, or other authorized funding route. Establish sustainment, support, training, configuration control, security authorization, and data-rights terms before operational deployment.

### SBIR versus STTR
- **SBIR:** JGA leads the research and must satisfy the applicable small-business work-share and eligibility rules.
- **STTR:** JGA partners with a qualifying U.S. research institution and satisfies applicable small-business/research-institution work-share and management rules.
- Consider STTR for independent evaluation of distributed systems, AI assurance, fault tolerance, memory efficiency, and resilience measurement. Do not assume partner eligibility until verified.

## 7. Candidate research topic areas

Monitor topics involving defensive cyber resilience, traceable AI reasoning, low-SWaP/edge AI, memory-efficient inference, distributed integrity under degraded communications, software supply-chain assurance, data provenance, interoperability, and mission-system resilience.

These are search categories, not claims that AVA matches or qualifies for a particular solicitation. Match each proposal to exact topic objectives and evaluation criteria. Do not submit a generic AVA overview in place of a topic-specific technical response.

## 8. Three-node demonstration and metrics

Testbed:
- Node A: controller and policy interface.
- Node B: application/data workload.
- Node C: independent verifier/evidence witness.

Demonstration: establish a known-good baseline; authenticate nodes; ingest synthetic data; inject controlled corruption, drift, outage, and Brick failure; detect and classify; quarantine and preserve evidence; verify a recovery candidate; obtain human authorization; restore in the isolated lab; independently verify state and audit trail; measure resource and service impact; repeat and publish reproducible results.

Metrics:
- Detection and containment latency.
- Detection precision/recall and false-positive rate.
- Recovery time (RTO) and data loss (RPO).
- Integrity verification success and failure handling.
- Evidence completeness and tamper detection.
- Availability under defined fault scenarios.
- Offline operating duration and reconnection conflict rate.
- CPU, RAM, storage, I/O, and network overhead.
- Clip Brick qualification time and rejection accuracy.
- Policy-denial correctness and unauthorized-action test results.

Every metric must include environment, workload, method, sample size, raw artifact, and limitations. No target result is achieved until measured.

## 9. Deployment, assurance, and sustainment

Before operational use, determine and satisfy applicable requirements for system categorization and cybersecurity authorization (including RMF/ATO where applicable); secure development and supply-chain risk management; independent penetration testing and vulnerability management; identity, credentials, and key management; configuration and patch management; logging, trusted time, retention, and incident response; data classification and handling; hardware/software compatibility; operator and maintainer training; continuity and disaster recovery; lifecycle support; and government data rights, background IP, deliverable rights, and SBIR/STTR markings.

No ATO, certification, accreditation, or operational readiness is implied by this design document or component tests.

## 10. Evidence labels

- **DESIGN:** documented intent only.
- **IMPLEMENTED:** code exists at a named revision.
- **TESTED:** named test executed; retain raw result.
- **MEASURED:** quantitative benchmark with reproducible method.
- **INDEPENDENTLY REVIEWED:** named independent reviewer and scope.
- **AUTHORIZED/CERTIFIED:** formal approval from the applicable authority.
- **OPEN/BLOCKED:** not implemented, not tested, or unresolved.

Do not convert design into implementation claims. Unit tests are not end-to-end acceptance. A prototype is not military-ready.

## 11. Official references

- DoW SBIR/STTR solicitations: https://www.defensesbirsttr.mil/SBIR-STTR/Solicitations/
- DoW funding opportunities and topic instructions: https://www.defensesbirsttr.mil/SBIR-STTR/Opportunities/
- Defense SBIR/STTR Innovation Portal (DSIP): https://www.dodsbirsttr.mil/
- DARPA SBIR/STTR topics: https://www.darpa.mil/work-with-us/communities/small-business/sbir-sttr-topics
- DoD Cybersecurity Risk Management Framework: https://www.esd.whs.mil/Portals/54/Documents/DD/issuances/dodi/851001p.pdf

Solicitation status and requirements change. The official active topic and its complete BAA/CSO/component instructions are authoritative.
