# Tool Study: JUnit 5 in CookLens

This document supports **Deliverable 1** of the HaUI Software Testing assignment ([Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)): *Study and present a testing tool or platform that supports software testing*.

Trần Quang Tùng owns Chapter 2 and its evidence. Use an existing backend test for the tool example and include the command, build, execution output, and interpretation with the finished chapter. [Team plan](README.md#3-four-week-plan-for-three-members)

---

## 1. Overview and Purpose

**JUnit** is an open-source unit testing framework for Java, originally created by Erich Gamma and Kent Beck ([JUnit lecture slides, p. 2](materials/lectures/c5_junit.pdf#page=2)). CookLens uses **JUnit 5 (JUnit Jupiter)** via `spring-boot-starter-test` (Spring Boot 3.5.16, Java 21) in [backend/pom.xml](../../backend/pom.xml) to automate unit and integration tests for the API gateway, cooking session state machine, LLM pricing/admission guardrails, and outbound SSRF protection.

Key capabilities used in CookLens:
- **Test discovery and execution** via Maven Surefire (`mvn test`), producing both console summaries and machine-readable XML/TXT reports in `backend/target/surefire-reports/`.
- **Annotations** that separate test setup, execution, and resource cleanup without inheriting from a framework base class.
- **Assertions** (`org.junit.jupiter.api.Assertions.*`) that verify return values, state transitions, and expected exceptions (`ApiFailure`, `IllegalArgumentException`).
- **Temporary filesystem isolation** (`@TempDir`) for testing SQLite persistence (`SessionStore`) without polluting the workspace.
- **Mocking integration** with Mockito (`mock`, `when`, `verify`) to isolate `AssistantService` and `GatewayService` from external AI services and LLM providers.

---

## 2. JUnit 3/4 (Course Slides) vs. JUnit 5 (CookLens Backend)

The course slides ([c5_junit.pdf](materials/lectures/c5_junit.pdf)) introduce JUnit 3 and JUnit 4 concepts. CookLens uses JUnit 5 (Jupiter), which keeps the same core model while modernizing annotations and assertions:

| Concept | JUnit 4 (Lecture Slides) | JUnit 5 / Jupiter (CookLens) |
| --- | --- | --- |
| Test method | `@Test public void ...` | `@Test void ...` (package-private allowed) |
| Per-test setup | `@Before` | `@BeforeEach` |
| Per-test teardown | `@After` | `@AfterEach` |
| Class-level setup/teardown | `@BeforeClass` / `@AfterClass` | `@BeforeAll` / `@AfterAll` |
| Assertions class | `org.junit.Assert.*` | `org.junit.jupiter.api.Assertions.*` |
| Expected exception | `@Test(expected = ...)` | `assertThrows(ApiFailure.class, () -> ...)` |
| Temp directory | `@Rule TemporaryFolder` | `@TempDir Path tempDir` |

---

## 3. Structure of a JUnit 5 Test Class in CookLens

In [AssistantServiceTest.java](../../backend/src/test/java/com/cooklens/service/AssistantServiceTest.java#L31-L52):

1. **Test Fixture (`@TempDir` and `@BeforeEach`)**:
   - `@TempDir Path tempDir;` provisions a fresh temporary directory per test class/method.
   - `@BeforeEach void setUp()` initializes a clean SQLite database (`sessions.sqlite`), `RuntimeContract`, Jakarta `Validator`, and a mocked `RecipesClient` before every test case.
2. **Test Cases (`@Test`)**:
   - Each `@Test` method exercises one behavior or failure mode (e.g., creating a session, advancing steps, rejecting stale `expected_version`, expiring sessions after 24 hours).
3. **Custom Assertion Helper**:
   - `assertFailure(int status, String code, Runnable call)` wraps `assertThrows(ApiFailure.class, call::run)` and checks both HTTP status and error code.

In [ChatPricingTest.java](../../backend/src/test/java/com/cooklens/service/ChatPricingTest.java#L11-L90):
- Uses `assertEquals`, `assertTrue`, and `assertThrows` to verify token reservation math, verified Gemini/NVIDIA model allowlists, and BYOK zero-reservation behavior without external network calls.

---

## 4. Running JUnit and Inspecting Reports

### Command

```powershell
. ".\.venv-build\enter-tools.ps1"
mvn -B -q -f backend/pom.xml test
```

### Existing backend run for reference

The existing Surefire reports record **94 tests** across **11 test classes** with zero failures, errors, and skips. Capture the output of the chosen coursework run alongside the release commit.

| Test Class | Tests Run | Failures | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| `AssistantChatIntegrationTest` | 13 | 0 | 0 | 0 |
| `AssistantJvmRestartTest` | 1 | 0 | 0 | 0 |
| `OpenAiChatProviderTest` | 21 | 0 | 0 | 0 |
| `OutboundEndpointGuardTest` | 3 | 0 | 0 | 0 |
| `GatewayIntegrationTest` | 14 | 0 | 0 | 0 |
| `ChatAdmissionTest` | 5 | 0 | 0 | 0 |
| `AssistantServiceTest` | 23 | 0 | 0 | 0 |
| `AssistantTimingTest` | 1 | 0 | 0 | 0 |
| `ChatContextBuilderTest` | 5 | 0 | 0 | 0 |
| `ChatPricingTest` | 3 | 0 | 0 | 0 |
| `PersistedSessionValidatorTest` | 5 | 0 | 0 | 0 |
| **Total** | **94** | **0** | **0** | **0** |

Surefire stores per-class logs and XML results under `backend/target/surefire-reports/` (for example, `TEST-com.cooklens.service.AssistantServiceTest.xml`), which CI and evaluation scripts (`deploy/scripts/evaluate_assistant.py --junit ...`) consume directly.

---

## 5. Strengths and Limitations Observed in CookLens

- **Strengths**: Fast feedback for pure domain logic (`ChatPricingTest` ran in 0.028 s), deterministic persistence testing with `@TempDir` + SQLite, and clean contract verification via `assertThrows`.
- **Limitations** (matching [c5_junit.pdf, slides 25–26](materials/lectures/c5_junit.pdf#page=25)): JUnit does not test browser DOM rendering, mobile camera/gesture flows, or real AI model accuracy. CookLens complements JUnit with **Playwright** (`frontend/tests/flow.spec.ts`, `assistant.spec.ts`, `real-flow.spec.ts`) for UI/E2E testing and Python `unittest` + evaluation scripts for CV/RAG/LLM quality.
