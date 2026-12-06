# CookLens for HaUI Software Testing

This folder collects the course materials and report examples for using CookLens as the system under test.

## What HaUI asks for

[Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2) specifies three deliverables.

| Deliverable | Work to document for CookLens |
| --- | --- |
| Study and present a testing tool or platform | Explain the purpose, setup, assertions and reporting of a tool used in the assignment. JUnit is a candidate because it is covered in class and already used in the CookLens backend. |
| Black-box testing of a software product | Define scope and environment in a test plan. Derive cases from observable requirements, execute them, and report expected and actual results. CookLens photo upload, dish confirmation and recipe lookup provide a connected workflow with documented behavior. |
| White-box testing of a small program or module | Inspect a bounded module, derive test cases from the implementation, then execute and report the results. `CookingCommands.parse` is a candidate with a null guard, command branches and a default path. |

[Slide 3](materials/lectures/c0_course%20assignment.pdf#page=3) describes a 4–6 person group, a 3–4 week duration and assessment of both the team's output and individual contributions. Its October 2025 dates belong to the supplied brief. Slide 2 refers to attached test templates for the black-box and white-box work. The supplied slide folder and PDFs did not contain those forms.

## Supplied materials

- [ICT Development Project report](materials/ict/Report_CookLens_EN.pdf). Start with [Table 1.3 on printed page 9](materials/ict/Report_CookLens_EN.pdf#page=18) for functional requirements and [Section 3.2 on printed pages 56–58](materials/ict/Report_CookLens_EN.pdf#page=65) for the original project test plan, testing levels and results.
- [c0 Course assignment](materials/lectures/c0_course%20assignment.pdf)
- [c1 Introduction to software testing](materials/lectures/c1_introduction%20to%20software%20testing.pdf)
- [c2 Black-box testing](materials/lectures/c2_black%20box%20testing.pdf)
- [c3 White-box testing](materials/lectures/c3_white%20box%20testing.pdf)
- [c4 The testing processes](materials/lectures/c4_the%20testing%20processes.pdf)
- [c5 JUnit](materials/lectures/c5_junit.pdf)
- [c6 Mobile application testing](materials/lectures/c6_mobile%20testing.pdf)

## CookLens references for designing the tests

| Source | What it provides |
| --- | --- |
| [API contract](../contracts/mvp-v1.md) | Expected inputs, outputs and error codes. The JPEG/PNG rules, upload size limit and recipe query constraints can support equivalence partitioning and boundary value analysis. Check the contract against the build selected for the report. |
| [Test instructions](../testing.md) and [acceptance record](../acceptance.md) | Existing run commands and historical evidence with documented limits. Record the selected build, environment, fixtures and actual observations for the Software Testing execution. |
| [Browser tests](../../frontend/tests/flow.spec.ts) and [real-stack browser tests](../../frontend/tests/real-flow.spec.ts) | Examples of UI assertions and fixtures. Label which runs use mocked responses and which exercise the real service. |
| [Command parser source](../../backend/src/main/java/com/cooklens/service/CookingCommands.java) and [assistant service tests](../../backend/src/test/java/com/cooklens/service/AssistantServiceTest.java) | A small control flow to inspect and an existing JUnit suite to consult. Derive coverage from the selected implementation and the cases actually run. |

See the [sample index](samples/README.md) for previous reports, concrete test artifacts and a local JUnit exercise.
