# White-Box Testing Work Plan: Chapter 4 (`CookingCommands.parse`)

- **Owner**: Hoàng Tấn Minh (sole ownership of Chapter 4 and parser test evidence)
- **Target Release**: CookLens `v2.1.0` (source commit `ad15482`)
- **Module Under Test**: `CookingCommands.parse(String text)` in [CookingCommands.java](../../backend/src/main/java/com/cooklens/service/CookingCommands.java)
- **Duration & Handoff**: 4 weeks → final handoff to **Trần Quang Tùng** for report assembly ([team plan](README.md#3-four-week-plan-for-three-members))
- **Verified Local Toolchain** (via [enter-tools.ps1](../../.venv-build/enter-tools.ps1)): Windows 11 (`amd64`), Eclipse Adoptium Temurin OpenJDK `21.0.9+10-LTS`, Apache Maven `3.9.11`

---

## 1. Purpose and Alignment with HaUI Materials & Samples

This plan turns [white-box-cooking-commands.md](white-box-cooking-commands.md) and [CookingCommandsTest.java](samples/cooklens/CookingCommandsTest.java) into a complete, evidence-backed **Deliverable 3** submission ([c0_course assignment.pdf, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)).

| Reference Material / Sample | What It Contributes to Chapter 4 |
| --- | --- |
| [c0_course assignment.pdf](materials/lectures/c0_course%20assignment.pdf#page=2) | Requires studying source code of a small module, designing & executing white-box tests, and reporting cases/results in the course form. |
| [c3_white box testing.pdf](materials/lectures/c3_white%20box%20testing.pdf) | Governs methodology: CFG rules (slides 19–25), Cyclomatic Complexity via $E-N+2$, Regions, $P+1$, and **Graph Matrix** (slides 24–27, 38, 43, 46–48), Basis Path derivation (slides 18, 28), Coverage Levels 1–4 (slides 8–12, 68–72), 5-step synthesis procedure (slide 74), and structural testing limitations (slide 7). |
| [c5_junit.pdf](materials/lectures/c5_junit.pdf) | JUnit test structure, assertions (`assertEquals`, `assertNull`), and test runner reporting. |
| York Univ. CSE4313 BORG sample ([samples/README.md](samples/README.md#L17)) | Model for **Before vs. After coverage comparison** (existing backend suite vs. adding dedicated `CookingCommandsTest`). |
| Lab 3 White-Box Portfolio ([samples/README.md](samples/README.md#L18)) | Model for separating CFG/complexity/basis paths (Activity 1), coverage criteria comparison (Activity 2), and JUnit implementation (Activity 5). |
| Triangle Coursework ([TEST-CHECKLIST.md](samples/course-work/triangle/TEST-CHECKLIST.md), [TriangleTest.java](samples/course-work/triangle/TriangleTest.java)) | Model for clean 1-to-1 traceability between checklist Case IDs and JUnit `@Test` methods. |

---

## 2. Target Deliverables and Workspace Layout

Keep all generated evidence organized in one predictable folder for clean final handoff:

```text
docs/software-testing-report/
├── white-box-work-plan.md                 # This execution plan
├── white-box-cooking-commands.md          # Polished Chapter 4 draft (source of truth for assembly)
├── samples/cooklens/
│   └── CookingCommandsTest.java           # Refactored JUnit 5 suite (1 @Test per WB- case)
└── evidence/white-box/                    # Collected during Weeks 1–3
    ├── cfg-cooking-commands.puml          # CFG diagram source (legend-free, orthogonal layout)
    ├── cfg-cooking-commands.png           # Rendered upright orthogonal CFG
    ├── cfg-cooking-commands.svg           # Vector CFG
    ├── env-info.txt                       # Captured git commit, SHA-256, OS, JDK, Maven
    ├── maven-test-output.txt              # Full Maven Surefire + JaCoCo console log
    ├── TEST-com.cooklens.service.CookingCommandsTest.xml
    ├── com.cooklens.service.CookingCommandsTest.txt
    ├── surefire-run-screenshot.png        # Terminal pass summary (12/12 Pass, 0.154 s)
    ├── coverage-before/                   # JaCoCo 0.8.12 baseline HTML/XML/CSV (94 tests)
    ├── coverage-before-summary.png        # Baseline summary screenshot (93% inst / 87% branch)
    ├── coverage-before-source.png         # Baseline source screenshot (L11 yellow diamond)
    ├── coverage-after/                    # JaCoCo 0.8.12 post-test HTML/XML/CSV (12 tests)
    ├── coverage-after-summary.png         # Post-test summary screenshot (100% all metrics)
    ├── coverage-after-source.png          # Post-test source screenshot (all green)
    └── wb-test-cases-and-results.csv      # Tabular export ready to paste into HaUI form
```

> **Rule**: Do **not** modify `CookingCommands.java` or any production code in `v2.1.0` (`ad15482`). White-box tests must evaluate the pinned release as shipped.

---

## 3. Four-Week Execution Roadmap

### Week 1: Environment Lock, Code Audit, CFG, and Complexity Proof
**Objective**: Complete all static code analysis and lock reproducible metadata.

1. **Pin build & record environment**:
   - Verify checkout is at `v2.1.0` (`ad15482`) or confirm `CookingCommands.java` is byte-identical to `ad15482`.
   - Save toolchain metadata into `evidence/white-box/env-info.txt`:
     ```powershell
     . ".\.venv-build\enter-tools.ps1"
     git rev-parse --short HEAD
     git diff ad15482 -- backend/src/main/java/com/cooklens/service/CookingCommands.java
     java -version
     mvn -version
     ```
2. **Document module role & real call sites (Section 4.1)**:
   - Explain why `CookingCommands.parse(String text)` is an ideal white-box unit: pure static function, deterministic Vietnamese step-command parser, zero network/DB side effects.
   - Cite both callers in `backend/`:
     - [AssistantService.java#L350](../../backend/src/main/java/com/cooklens/service/AssistantService.java#L350): intercepts the 5 step commands in `POST /api/assistant/sessions/{id}/messages` so step navigation works deterministically without invoking the LLM (`FR-06`, `NFR-03`).
     - [PersistedSessionValidator.java#L158](../../backend/src/main/java/com/cooklens/service/PersistedSessionValidator.java#L158) and [#L209](../../backend/src/main/java/com/cooklens/service/PersistedSessionValidator.java#L209): validates persisted `commandText` in SQLite against stored `Action` values during session recovery (`FR-08`).
3. **Render the Control-Flow Graph (Section 4.2)**:
   - Export the 12-node, 17-edge CFG from [white-box-cooking-commands.md](white-box-cooking-commands.md#L46-L65) to `evidence/white-box/cfg-cooking-commands.png` (using Mermaid CLI, draw.io, or Visio).
   - Label every node with its ID (`1`–`12`) and source line (`L11`–`L19`), mark decision nodes clearly (`2`, `5`), and annotate the 7 planar regions (`R1`–`R6` enclosed between return edges, plus outer region `R7`).
4. **Prove Cyclomatic Complexity $V(G) = 7$ using all 4 HaUI methods**:
   - **Method 1 (Edges & Nodes)**: $N = 12, E = 17 \Rightarrow V(G) = E - N + 2 = 17 - 12 + 2 = 7$.
   - **Method 2 (Planar Regions)**: $6$ enclosed regions $+ 1$ outer region $= 7$.
   - **Method 3 (Predicate Decisions)**: `if (text == null)` contributes $1$ binary decision; the 6-way `switch` (5 cases + `default`) contributes $6 - 1 = 5$ binary-equivalent decisions $\Rightarrow V(G) = P + 1 = (1 + 5) + 1 = 7$.
   - **Method 4 (Graph Matrix, [c3 slides 46–48](materials/lectures/c3_white%20box%20testing.pdf#page=46))**: Construct the $12 \times 12$ adjacency table. Row connection weights (`ones_in_row - 1` for non-exit nodes):
     - Row 2 (`text == null`): $2 - 1 = 1$
     - Row 5 (`switch`): $6 - 1 = 5$
     - Rows 1, 3, 4, 6–11: $1 - 1 = 0$
     - Total: $V(G) = (1 + 5) + 1 = 7$.

**Week 1 Definition of Done**: `env-info.txt` saved, `cfg-cooking-commands.png` exported, Sections `4.1` and `4.2` (including Graph Matrix) drafted.

---

### Week 2: Structured Test Case Design (HaUI 5-Step Method)
**Objective**: Derive the complete `WB-` suite following [c3 slide 74](materials/lectures/c3_white%20box%20testing.pdf#page=74) and prepare traceability matrices.

Execute and document all 5 steps from **c3 slide 74**:

1. **Step 1 (Basis Path Testing)** ([c3 slides 18, 28](materials/lectures/c3_white%20box%20testing.pdf#page=18)):
   - Start with shortest baseline Path 1 (`1 → 2 → 3 → 12`), flip Node 2 (`false`), then enumerate each `switch` arm to obtain 7 linearly independent paths (`WB-01`–`WB-07`), confirming `7 paths <= V(G) = 7`.
2. **Step 2 (Branch & Condition Testing)** ([c3 slides 10–12, 68–72](materials/lectures/c3_white%20box%20testing.pdf#page=10)):
   - Write a HaUI-style **Predicate/Outcome Table** (`Line | Decision | Outcome | Covering TC`):
     - `L11`: `text == null` → `true` (`WB-01`), `false` (`WB-02`–`WB-07`)
     - `L12–L19`: `switch` → `"bắt đầu"` (`WB-02`), `"bước tiếp"` (`WB-03`), `"bước trước"` (`WB-04`), `"nhắc lại"` (`WB-05`), `"kết thúc"` (`WB-06`), `default` (`WB-07`).
   - Explain the coverage hierarchy explicitly: because `CookingCommands.parse` has **no compound Boolean expressions** (`&&`, `||`), achieving 100% Decision/Branch Coverage (Level 2) simultaneously satisfies Condition Coverage (Level 3) and Decision/Condition Coverage (Level 4).
3. **Step 3 (Loop Testing)** ([c3 slides 61–65](materials/lectures/c3_white%20box%20testing.pdf#page=61)):
   - Document explicitly that `CookingCommands.parse` has **no loop constructs** (`for`, `while`, `do-while`); therefore loop testing is **Not Applicable (N/A)**.
4. **Step 4 (Combine Structural Core)**:
   - Unify Steps 1–3 into the 7 minimal structural cases (`WB-01`–`WB-07`), giving 100% Statement (`9/9`) and 100% Source-Level Branch (`8/8`) coverage.
5. **Step 5 (Special Feature Cases)** (exercising non-branching transformations on `L12–L13` and boundary strings):

| TC ID | Category | Target Logic / Path | Input (`text`) | Expected Output |
| --- | --- | --- | --- | --- |
| `WB-01` | Basis Path 1 | `L11` (`text == null` → true) | `null` | `null` |
| `WB-02` | Basis Path 2 | `L14` (`case "bắt đầu"`) | `"bắt đầu"` | `Action.start` |
| `WB-03` | Basis Path 3 | `L15` (`case "bước tiếp"`) | `"bước tiếp"` | `Action.next` |
| `WB-04` | Basis Path 4 | `L16` (`case "bước trước"`) | `"bước trước"` | `Action.previous` |
| `WB-05` | Basis Path 5 | `L17` (`case "nhắc lại"`) | `"nhắc lại"` | `Action.repeat` |
| `WB-06` | Basis Path 6 | `L18` (`case "kết thúc"`) | `"kết thúc"` | `Action.finish` |
| `WB-07` | Basis Path 7 | `L19` (`default`: free-text question) | `"làm sao để ninh xương?"` | `null` |
| `WB-08` | Special (`L12–L13`) | `trim()` + `toLowerCase(Locale.ROOT)` | `"  BẮT ĐẦU  "` | `Action.start` |
| `WB-09` | Special (`L12`) | Unicode `NFD` → `NFC` normalization | `Normalizer.normalize("bước tiếp", NFD)` | `Action.next` |
| `WB-10` | Special (`L12`, `L19`) | Whitespace-only trims to `""` → `default` | `"   "` | `null` |
| `WB-11` | Special (`L19`) | Empty string → `default` | `""` | `null` |
| `WB-12` | Special (`L19`) | Trailing punctuation / non-exact match → `default` | `"bắt đầu!"` | `null` |

6. **Build Traceability Matrices**:
   - **Case-to-Path & Coverage Matrix**: `WB-01`..`WB-12` ↔ Basis Path (`P1`–`P7`) ↔ Statements (`L11`–`L19`) ↔ Branches (`B1`–`B8`) ↔ JUnit `@Test` method name.

**Week 2 Definition of Done**: All 12 `WB-` cases finalized, 5-step rationale documented, traceability matrices ready, and CSV export skeleton created in `evidence/white-box/wb-test-cases-and-results.csv`.

---

### Week 3: JUnit 5 Refactoring, Local Execution, and Before/After Coverage
**Objective**: Execute all 12 cases via Maven/JUnit 5 and collect verifiable Surefire + coverage artifacts.

1. **Upgrade `CookingCommandsTest.java` to 1-to-1 Method Mapping**:
   - Refactor [samples/cooklens/CookingCommandsTest.java](samples/cooklens/CookingCommandsTest.java) so each `WB-01`..`WB-12` case has its own `@Test` method (splitting `wb02_to_wb06_exactCommandsMapToActions` into 5 individual methods and adding `wb11` and `wb12`).
   - Result: Maven Surefire reports `Tests run: 12, Failures: 0, Errors: 0, Skipped: 0`, giving clean 1-to-1 traceability in XML/TXT reports and IDE screenshots.
2. **Measure "Before" Coverage (Baseline Existing Suite)**:
   - Inspection of the existing 94-test backend suite shows that `AssistantChatIntegrationTest` and `AssistantServiceTest` exercise `CookingCommands.parse` only indirectly through HTTP/service flows with valid non-null strings: **no existing test calls `CookingCommands.parse(null)`** (because DTO validation rejects `null` earlier).
   - Run the existing suite with JaCoCo (or IntelliJ "Run with Coverage") **before** adding `CookingCommandsTest.java` to record the exact baseline coverage on `CookingCommands.java` and save it under `evidence/white-box/coverage-before/`:
     ```powershell
     . ".\.venv-build\enter-tools.ps1"
     mvn -B -f backend/pom.xml org.jacoco:jacoco-maven-plugin:0.8.12:prepare-agent test org.jacoco:jacoco-maven-plugin:0.8.12:report
     ```
     *(If offline without cached JaCoCo plugin, use IntelliJ IDEA's built-in **Run with Coverage** on `backend/src/test/java` and export the HTML/screenshot report.)*
3. **Execute `CookingCommandsTest` Locally**:
   - Copy `CookingCommandsTest.java` into `backend/src/test/java/com/cooklens/service/` in your local checkout and run:
     ```powershell
     . ".\.venv-build\enter-tools.ps1"
     mvn -B -f backend/pom.xml -Dtest=CookingCommandsTest test
     ```
   - Archive `backend/target/surefire-reports/TEST-com.cooklens.service.CookingCommandsTest.xml` and `.txt` into `evidence/white-box/`, and take a clean terminal screenshot (`surefire-run-screenshot.png`).
4. **Measure "After" Coverage**:
   - Re-run JaCoCo (or IntelliJ Coverage) on `CookingCommandsTest` (and/or the full 106-test backend suite) and save the HTML report + screenshot under `evidence/white-box/coverage-after/`:
     ```powershell
     . ".\.venv-build\enter-tools.ps1"
     mvn -B -f backend/pom.xml org.jacoco:jacoco-maven-plugin:0.8.12:prepare-agent -Dtest=CookingCommandsTest test org.jacoco:jacoco-maven-plugin:0.8.12:report
     ```
   - **Verified Coverage Result (JaCoCo `0.8.12`)**:
     - JaCoCo `0.8.12` automatically filters the empty `private CookingCommands() {}` constructor (`L8`) and `javac`'s synthetic `switch (String)` hash-code branches, matching our manual CFG counts identically:
     - **Before** (existing 94 tests): `27/29` instructions (`93.1%`), `7/8` branches (`87.5%`, `L11` `text == null` true branch missed), `6/7` complexity (`Cxty`), `9/9` lines, `1/1` method.
     - **After** (`CookingCommandsTest`, 12 tests): `29/29` instructions (`100%`), `8/8` branches (`100%`), `7/7` complexity (`100%`), `9/9` lines (all green), `1/1` method.
5. **Code Style Verification**:
   - If keeping `CookingCommandsTest.java` inside `backend/src/test/`, verify formatting passes `mvn -B -q -f backend/pom.xml spotless:check`.

**Week 3 Definition of Done**: `12/12` JUnit tests passing, Surefire XML/TXT + screenshot archived, Before & After coverage evidence captured, `wb-test-cases-and-results.csv` populated with actual run outputs and dates.

---

### Week 4: Chapter 4 Writing, Form Alignment, QA Audit, and Handoff
**Objective**: Assemble the polished Chapter 4 draft and deliver the complete handoff package to Trần Quang Tùng.

1. **Write Chapter 4 following this exact section blueprint**:
   - **4.1. Overview of the Module Under Test (`CookingCommands.parse`)**
     - Role in CookLens (`FR-06`, `FR-08`, `NFR-03`), callers (`AssistantService`, `PersistedSessionValidator`), full numbered source listing (`L1`–`L22`).
   - **4.2. Control-Flow Graph and Cyclomatic Complexity**
     - Embedded `cfg-cooking-commands.png`, node/edge legend, 4-method $V(G)=7$ proof (including $12 \times 12$ Graph Matrix), and the 7 linearly independent basis paths.
   - **4.3. White-Box Test Case Design**
     - HaUI 5-step walkthrough (`c3` slide 74): Basis Path → Branch/Condition table → Loop (`N/A`) → Combined core → Special cases (`WB-08`–`WB-12`), plus Case-to-Path traceability matrix.
   - **4.4. JUnit 5 Implementation and Execution Results**
     - Full `CookingCommandsTest.java` listing, build/environment metadata (`v2.1.0` / `ad15482`, Windows 11, JDK `21.0.9`, Maven `3.9.11`, execution date), executed results table (`Case ID | Path/Target | Input | Expected | Actual | Status | Evidence File`), and Surefire screenshot.
   - **4.5. Coverage Analysis, Findings, and Limitations**
     - Source-level Statement (`9/9 = 100%`) and Branch (`8/8 = 100%`) coverage tables.
     - **Before vs. After** instrumented coverage table (highlighting the previously uncovered `null` guard branch at `L11` and explaining the `private` constructor + `switch (String)` bytecode note).
     - Limitations grounded in [c3 slide 7](materials/lectures/c3_white%20box%20testing.pdf#page=7): 100% structural coverage proves implemented branches behave correctly, not that missing requirements (e.g., typo tolerance, synonyms like `"tiếp theo"`, or punctuation stripping) are handled.
2. **Prepare Attached Form Transfer**:
   - Verify `evidence/white-box/wb-test-cases-and-results.csv` contains every required column (`Case ID`, `Build`, `Environment`, `Date`, `Input`, `Expected Result`, `Actual Result`, `Status`, `Evidence File`) so it drops straight into HaUI’s official white-box test form ([c0 slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)).
3. **Self-Audit & Handoff to Trần Quang Tùng**:
   - Cross-check every number across text, tables, CFG, and Surefire XML (`N=12`, `E=17`, `V(G)=7`, `7` basis paths, `12` cases, `12/12` Pass, `100%` source statement & branch coverage).
   - Deliver Chapter 4 draft, `CookingCommandsTest.java`, `evidence/white-box/`, and summary counts (`12 total / 12 pass / 0 fail`) to Tùng.

---

## 4. Risk Register and Pitfall Mitigations

| Risk / Pitfall | Impact | Mitigation |
| --- | --- | --- |
| **Grouped JUnit methods** (6 methods for 10 cases in initial sample) | Surefire count (`6`) mismatches checklist count (`10`–`12`), confusing graders. | Refactor to 1 `@Test` method per `WB-` ID (`12` methods = `12` cases). |
| **Ambiguity in counting `switch` predicates** | Grader may question why 2 decision nodes (`if`, `switch`) yield $V(G)=7$. | Present all 4 proofs, especially the **$12 \times 12$ Graph Matrix** ([c3 slides 46–48](materials/lectures/c3_white%20box%20testing.pdf#page=46)). |
| **JaCoCo bytecode branch % < 100% on `switch (String)`** | Looks like missed coverage if reported raw without context. | Report **source-level coverage** (`9/9` statements, `8/8` branches = `100%`) alongside JaCoCo, explicitly documenting compiler-generated hash-collision branches and the `private` constructor. |
| **Offline / proxy error fetching JaCoCo Maven plugin** | Blocks CLI instrumented coverage run. | Fall back to IntelliJ IDEA's built-in **Run with Coverage** (zero external downloads) and export HTML/screenshot. |
| **Accidental edit to `v2.1.0` production code** | Breaks target build integrity across the 3-member team. | Verify `git diff ad15482 -- backend/src/main/java/com/cooklens/service/CookingCommands.java` is empty before running tests. |
| **HaUI attached form distributed late** | Rework formatting tables at submission time. | Maintain `wb-test-cases-and-results.csv` with all standard fields from Week 2 onward. |

---

## 5. Final Handoff Sign-Off Checklist

- [x] Target release verified: `v2.1.0` (`ad15482`), `CookingCommands.java` unmodified (`0` diff lines)
- [x] `env-info.txt` recorded (Windows 11, Temurin JDK `21.0.9+10-LTS`, Maven `3.9.11`, SHA-256, `2026-12-09`)
- [x] High-res CFG diagrams (`cfg-cooking-commands.png` & `.svg`) exported from `cfg-cooking-commands.puml`
- [x] Cyclomatic complexity $V(G) = 7$ proved 4 ways (including $12 \times 12$ Graph Matrix)
- [x] All 5 steps of `c3` slide 74 documented (Basis Path, Branch/Condition, Loop N/A, Combined, Special Cases)
- [x] `CookingCommandsTest.java` refactored to 12 individual `@Test` methods (`WB-01`–`WB-12`, Spotless-clean)
- [x] Local Maven Surefire run passed (`12/12`, `0` failures/errors/skipped, `0.154 s`) with XML/TXT/console logs saved
- [x] Before (`93.1%` inst / `87.5%` branch) vs. After (`100%` inst / `100%` branch / `7/7` Cxty) JaCoCo `0.8.12` coverage & PNG screenshots captured
- [x] `wb-test-cases-and-results.csv` complete with actual outputs, durations, statuses, and evidence filenames
- [x] Chapter 4 Word document generated and visually verified ([Chapter4_WhiteBox_CookingCommands.docx](Chapter4_WhiteBox_CookingCommands.docx))
- [ ] Final handoff: paste `wb-test-cases-and-results.csv` into HaUI's attached form (when distributed) and send package to **Trần Quang Tùng**
