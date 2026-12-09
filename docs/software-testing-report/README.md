# CookLens for HaUI Software Testing

This folder contains the course materials, report drafts, and four-week work plan for using CookLens in the HaUI Software Testing assignment. Use release `v2.1.0` (source commit `ad15482`) as the common test target.

---

## 1. HaUI Assignment Requirements

[Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2) specifies three deliverables. This plan assigns the work to the actual three-person team over four weeks. The supplied [slide 3](materials/lectures/c0_course%20assignment.pdf#page=3) lists 4–6 members and October 2025 dates. Check the current semester's group-size and submission instructions when finalizing the cover page.

| Deliverable | Work to document for CookLens | Prepared Material |
| --- | --- | --- |
| **1. Study and present a testing tool or platform** | Explain the purpose, lifecycle annotations, assertions, mocking, and Maven Surefire reporting of **JUnit 5** as used in `backend/` (contrasted with JUnit 3/4 in [c5_junit.pdf](materials/lectures/c5_junit.pdf)). | [tool-study-junit.md](tool-study-junit.md) |
| **2. Black-box testing of a software product** | Draw up a test plan, design test cases (EP, BVA, State Transition), execute them on CookLens (upload, dish confirmation, recipe lookup, cooking assistant), and report results & defects. | [black-box-test-plan-and-cases.md](black-box-test-plan-and-cases.md) |
| **3. White-box testing of a small program or module** | Inspect `CookingCommands.parse`, draw its control-flow graph, calculate cyclomatic complexity, derive basis-path cases, execute them, and document coverage. | [white-box-work-plan.md](white-box-work-plan.md) · [white-box-cooking-commands.md](white-box-cooking-commands.md) · [CookingCommandsTest.java](samples/cooklens/CookingCommandsTest.java) |

[Slide 2](materials/lectures/c0_course%20assignment.pdf#page=2) refers to attached test forms. Keep the case IDs and results in the working drafts so they can be transferred once the current class forms are available.

---

## 2. Proposed Report Outline

Adapted from the HaUI sample structure ([samples/README.md](samples/README.md)) and the CookLens ICT report ([Report_CookLens_EN.pdf](materials/ict/Report_CookLens_EN.pdf)):

- **Introduction**: Topic rationale, objectives, scope (`v2.1.0` Vision-RAG pipeline), and report structure.
- **Chapter 1: Overview of CookLens (System Under Test)**:
  - Five deployed services and the system boundaries relevant to testing. SQLite is part of the backend. [ICT Report §1.2](materials/ict/Report_CookLens_EN.pdf#page=20)
  - Functional requirements (`FR-01`–`FR-09`, [ICT Report Table 1.3](materials/ict/Report_CookLens_EN.pdf#page=18)) and non-functional requirements (`NFR-01`–`NFR-07`, [Table 1.4](materials/ict/Report_CookLens_EN.pdf#page=19)).
  - Existing QA baseline ([ICT Report §3.2](materials/ict/Report_CookLens_EN.pdf#page=65) & [acceptance.md](../acceptance.md)).
- **Chapter 2: Study of Testing Tool: JUnit 5** (from [tool-study-junit.md](tool-study-junit.md)):
  - JUnit lifecycle, assertions, test fixtures, and isolation. Demonstrate one existing CookLens test and explain the Maven Surefire output using the run evidence.
- **Chapter 3: Black-Box Testing of CookLens** (from [black-box-test-plan-and-cases.md](black-box-test-plan-and-cases.md)):
  - Test Plan (scope, environment, entry/exit criteria, risks).
  - Test Design using Equivalence Partitioning (EP), Boundary Value Analysis (BVA), and State Transition Testing.
  - Execution results, defect and retest records, and traceability to the tested requirements. Cite earlier CookLens issues as regression context.
- **Chapter 4: White-Box Testing of `CookingCommands.parse`** (from [white-box-cooking-commands.md](white-box-cooking-commands.md) · [Chapter4_WhiteBox_CookingCommands.docx](Chapter4_WhiteBox_CookingCommands.docx)):
  - White-box plan & exit criteria, source code listing, CFG, 4-method Cyclomatic Complexity ($V(G) = 7$, including Graph Matrix), data-flow check, 7 basis paths, special normalization/edge cases (`WB-01`–`WB-12`), JUnit 5 execution (`12/12` Pass), test summary report, and JaCoCo Before/After coverage (`87.5% → 100%` branches).
- **Conclusion & Appendices**: Summary of findings, limitations (e.g., real mobile device coverage, `other_food` recall), team task allocation, and test artifacts.

---

## 3. Four-week plan for three members

Each member gets one assignment package for the full four weeks. Everyone starts from `v2.1.0` (`ad15482`) and works in their own chapter draft and evidence files. Each owner decides the order of their work and delivers the complete package after four weeks.

| Member | Sole ownership | Final handoff |
| --- | --- | --- |
| **Trần Quang Tùng** | Write the introduction and CookLens overview. Own the JUnit study and tool presentation in Chapter 2, using an existing backend suite such as `AssistantServiceTest`. Prepare the report shell and assemble the submission at the final handoff. | Introduction, Chapters 1–2, a reproducible JUnit example with Surefire output, and the report shell for assembly |
| **Hoàng Tấn Minh** | Own Chapter 4 end to end. Analyze `CookingCommands.parse`, derive basis paths, execute the parser cases in a local Java/Maven checkout, and document case outcomes and coverage. | White-box chapter, control-flow graph, case-to-path map, JUnit source, execution results, and coverage evidence |
| **Vũ Xuân Hùng** | Own Chapter 3 end to end. Arrange access to the pinned CookLens instance, create fixtures and cases from its public behavior, execute them, and record findings and retests. | Black-box chapter, test plan, case and fixture lists, requirement-to-case map, run evidence, and defect log |

### Common inputs and final handoff

- **Start from this folder.** The release tag and chapter boundaries are fixed above. For each test run, record its case ID, build, environment, date, expected and actual result, status, and evidence file. Prefix black-box and white-box case IDs with `BB-` and `WB-` respectively.
- **Contact the group when a shared decision is needed.** A change to the target release, an updated course requirement, or a blocker that affects the final delivery warrants a short message. Each owner handles the rest within their package.
- **Hand over once at the end of four weeks.** Minh and Hùng send their finished chapters, evidence folders, and case totals. Tùng adds the introduction and JUnit study, combines findings into the conclusion, and checks references, numbering, the contribution page, and the exported PDF. Any content correction goes to the chapter's owner.

---

## 4. Supplied & Reference Materials

### Course Lectures & ICT Report
- [ICT Development Project report](materials/ict/Report_CookLens_EN.pdf): [Table 1.3 (FRs)](materials/ict/Report_CookLens_EN.pdf#page=18), [Table 1.4 (NFRs)](materials/ict/Report_CookLens_EN.pdf#page=19), [Section 3.2 (Testing)](materials/ict/Report_CookLens_EN.pdf#page=65)
- [c0 Course assignment](materials/lectures/c0_course%20assignment.pdf)
- [c1 Introduction to software testing](materials/lectures/c1_introduction%20to%20software%20testing.pdf)
- [c2 Black-box testing](materials/lectures/c2_black%20box%20testing.pdf)
- [c3 White-box testing](materials/lectures/c3_white%20box%20testing.pdf)
- [c4 The testing processes](materials/lectures/c4_the%20testing%20processes.pdf)
- [c5 JUnit](materials/lectures/c5_junit.pdf)
- [c6 Mobile application testing](materials/lectures/c6_mobile%20testing.pdf)

### CookLens Technical References
| Source | What it provides |
| --- | --- |
| [API contract](../contracts/mvp-v1.md) | Exact endpoints, JPEG/PNG & 10 MiB / 25 MP limits, `top_k` & `query` constraints, error codes, and assistant session rules. |
| [Test instructions](../testing.md) & [acceptance record](../acceptance.md) | Reproducible test commands, historical CV/RAG/LLM metrics, and documented limits. |
| [Browser tests](../../frontend/tests/flow.spec.ts), [assistant.spec.ts](../../frontend/tests/assistant.spec.ts), [real-flow.spec.ts](../../frontend/tests/real-flow.spec.ts) | Mocked and real-stack Playwright E2E specs for desktop and mobile viewports. |
| [CookingCommands.java](../../backend/src/main/java/com/cooklens/service/CookingCommands.java) & [AssistantServiceTest.java](../../backend/src/test/java/com/cooklens/service/AssistantServiceTest.java) | Target module for white-box analysis and existing JUnit 5 suite. |
| [Sample index](samples/README.md) | Previous HaUI/external reports, Triangle coursework, and CookLens sample artifacts. |
