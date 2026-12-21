# Project Plan: Industrial AI Troubleshooting Assistant

**Team:** Ahmed Bayoumi Alsheikh (solo)

**Dataset / source:** Fraunhofer IWU causRCA — https://zenodo.org/records/15876410

**Project type:** LLM / agent


## 1. Goal & why

I want to build a simple tool that helps an engineer investigate industrial machine faults using event logs. The user uploads a log, and the tool highlights important events, suggests possible faults and recommends what to check next.
The output will be a short troubleshooting report with a possible fault category, important log events, supporting evidence, and suggested checks.

I chose this topic because I work with industrial automation and troubleshooting, and I want to explore how AI could support this kind of work. The tool will help with investigation, not replace an engineer or confirm that a physical component is faulty.

## 2. Data

- **Source:** The public causRCA dataset from Fraunhofer IWU. The dataset contains industrial controller logs, including fault scenarios tested using a digital twin connected to a real controller.
- **Size:** The full dataset contains 270 recordings. I will initially use 34 fault recordings and 8 normal recordings to test the system.
- **Target:** Identify the possible fault category from the log. For the first version, I will focus on work-position sensor faults, initial-position sensor faults, and probe movement failures, plus normal/no-alarm cases.
- **Known issues:** Some different faults produce the same alarm. Event timing needs careful interpretation. The dataset does not provide complete repair instructions, so recommendations must be presented as checks rather than confirmed solutions. Since I am using a limited number of cases, the results may not represent how the system performs on new faults.
- **Data split:** I will split the recordings into development and test sets by experiment. I will use the development set to build and improve the system, and keep the test set separate for final evaluation.

## 3. Success criteria

- **Metric:** I will evaluate four things separately: correct fault diagnosis, supporting evidence from the logs, useful troubleshooting checks, and whether the system clearly explains uncertainty. I will compare fault predictions with the dataset labels, check the evidence against the logs, and use a simple 0–2 scoring system to review the troubleshooting suggestions and uncertainty. I will use the held-out test set only for final evaluation.
- **Baseline:** I will start with a simple rule-based fault detector and compare its results with the AI-assisted approach.
- **“Good enough” means:** A working demo where I can upload a machine log, get a possible fault diagnosis, see the supporting evidence, and receive useful troubleshooting suggestions. The system should also make clear when there is not enough information to confirm a root cause.


## 4. Scope

- **In scope:** Reading causRCA probe logs, extracting relevant events, a basic diagnostic baseline, a local LLM using analysis tools, simple technical knowledge retrieval, a command-line demo, and evaluation. I will explore the expert knowledge graph provided with the dataset to retrieve relevant relationships between signals and alarms. Troubleshooting suggestions will be presented as diagnostic checks, not confirmed repairs. A Streamlit interface is optional if time allows.
- **Out of scope:** Connecting to live machines, controlling hardware, diagnosing every CNC subsystem, using company/customer data, or training a new ML model. PLC/EtherCAT integration could be future work.

## 5. Timeline & milestones

| Date | What is committed in the repo | How we can check it | Owner |
|---|---|---|---|
| Wed, Nov 25 | Initial plan and baseline work started | Project plan and first diagnostic examples | Ahmed |
| Mon, Nov 30 | Updated plan, EDA and initial log parser | Run the log parser and review the EDA notebook | Ahmed |
| Wed, Dec 2 | Dataset split, rule-based baseline and initial LLM integration | Run the demo and check the tool trace and references | Ahmed |
| Mon, Dec 7 | Evaluation, README and final demo preparation | Review results, tests and a complete example report | Ahmed |
| Wed, Dec 9 | Final presentation | Slides in the repo and live or recorded demo in class | Ahmed |

## 6. Risks & fallback

| Risk | Fallback |
|---|---|
| The local LLM is too slow or gives inconsistent answers | Keep the working offline log-analysis demo and show the LLM results separately |
| The LLM misunderstands the order of events | Compare its explanation with extracted timestamps and document the mistakes |
| Technical documents do not contain a confirmed repair procedure | Show possible diagnostic checks with sources, not a confirmed repair |
| Limited time for testing more fault scenarios | Focus on three probe fault categories and document what was not tested |

## 7. Plan changes
My first idea was to use manually written PLC and EtherCAT fault cases. After discussing the limitations of synthetic examples, I changed to the public causRCA dataset. This gives me recorded industrial controller events and known experimental fault scenarios for testing.

The trade-off is that the current project focuses on CNC probe faults rather than EtherCAT. The main goal is still the same: using AI to support industrial troubleshooting.

Based on the project feedback, I will focus more on evaluating the complete troubleshooting report, keeping a separate test set, and using technical knowledge only where it adds value. I will also prioritize a working command-line demo before adding a user interface.


### Implementation refinement (6 December 2026)
The original scope stays unchanged. After reviewing the first evaluation, the next version uses computed timing evidence, a symmetric baseline, a shorter response schema and two read-only LLM tools. The previous test recordings are now known; all new scores on them are retrospective, not independent held-out results. Original results remain archived.

### Final hybrid prototype (6 December 2026)

The final prototype retains four modes: the deterministic baseline, direct LLM, independent two-tool agent and three-tool hybrid. In the hybrid, the rule engine supplies the suspected fault and the LLM explains it; validation rejects disagreement. The final implementation was checked against archived outputs using regression tests, without claiming improved LLM accuracy. The original held-out results remain historical. All revised scores are retrospective because the former test scenarios informed the new rules. The 34 fault logs are covered; normal recordings, a full new independent evaluation, and comprehensive expert-scored report quality remain limitations. The optional interface and live machine integration are not implemented.
