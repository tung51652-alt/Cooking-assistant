# Chapter 4: White-Box Testing of `CookingCommands.parse`

This chapter delivers **Deliverable 3** of the HaUI Software Testing assignment ([Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)): *Choose a small program or module whose source code you can study, and carry out white-box testing on it.*

- **Owner**: Hoàng Tấn Minh ([Team plan](README.md#3-four-week-plan-for-three-members) · [4-week work plan](white-box-work-plan.md) · [Word deliverable](Chapter4_WhiteBox_CookingCommands.docx))
- **Target Release**: CookLens `v2.1.0` (source commit `ad15482`; `CookingCommands.java` verified byte-identical with `0` diff lines, SHA-256 `D58549C84BCD1516698B64D6FCAF0D094AB7B6830A256F96D67325805685AE8C`)
- **Methodology**: Follows [c3_white box testing.pdf](materials/lectures/c3_white%20box%20testing.pdf) (control-flow and data-flow analysis, 4-method cyclomatic complexity including Graph Matrix, 5-step test derivation on slide 74, coverage levels 1–4, and limitations on slide 7), [c5_junit.pdf](materials/lectures/c5_junit.pdf), and Vietnamese university Software Testing report conventions ([samples/README.md](samples/README.md)).

---

## 4.1. White-Box Testing Plan and Module Under Test

### 4.1.1. Objectives, Scope, and Exit Criteria
White-box (structural) testing examines the internal logic, control flow, and data flow of a bounded program unit to verify every statement, branch, and linearly independent execution path. **Table 4.1** defines the scope, environment, and exit criteria for this chapter, following Vietnamese university Software Testing report conventions.

*Table 4.1. White-box testing plan summary for `CookingCommands.parse`*

| Field | Specification |
| --- | --- |
| **System / Release** | CookLens `v2.1.0` (source commit `ad15482`, production code unmodified) |
| **Module / Function** | `com.cooklens.service.CookingCommands.parse(String text)` (`22` lines) |
| **Performed By** | Hoàng Tấn Minh |
| **Execution Date** | `2026-12-09` |
| **Environment & Tools** | Windows 11 (`amd64`), Temurin OpenJDK `21.0.9+10-LTS`, Apache Maven `3.9.11`, JUnit Jupiter `5.12.2`, Maven Surefire `3.5.6`, JaCoCo `0.8.12` |
| **Techniques Applied** | Control-flow graph, cyclomatic complexity (4 methods), basis path testing, branch/condition testing, data-flow (`def–use`) inspection, special normalization cases |
| **Exit Criteria** | Statement coverage `100%` (target `≥ 85%`); branch coverage `100%` (target `≥ 80%`); all `7/7` basis paths covered; `100%` test pass rate; `0` unresolved functional defects |

### 4.1.2. Role in CookLens and Production Call Sites
Source file: [CookingCommands.java](../../backend/src/main/java/com/cooklens/service/CookingCommands.java)

`CookingCommands.parse(String text)` translates Vietnamese step-control commands typed in the cooking assistant chat into deterministic `AssistantModels.Action` enum constants (`start`, `next`, `previous`, `repeat`, `finish`) defined in [AssistantModels.java#L12-L18](../../backend/src/main/java/com/cooklens/dto/AssistantModels.java#L12-L18). It is a pure, stateless utility method with zero network or database I/O, making it well suited for bounded white-box testing.

The method is invoked from two production call sites in `cooklens-backend`:
1. **[AssistantService.java#L350](../../backend/src/main/java/com/cooklens/service/AssistantService.java#L350)**: When a user submits `POST /api/assistant/sessions/{id}/messages`, `AssistantService.message(...)` calls `CookingCommands.parse(request.text())` first. If it returns a non-null `Action`, the server executes the step transition deterministically in SQLite **without calling the external LLM**, enforcing `FR-06` (step-by-step control) and `NFR-03` (step commands remain available without an API key or during LLM outages).
2. **[PersistedSessionValidator.java#L158](../../backend/src/main/java/com/cooklens/service/PersistedSessionValidator.java#L158) and [#L209](../../backend/src/main/java/com/cooklens/service/PersistedSessionValidator.java#L209)**: When restoring a persisted session from SQLite (`FR-08`), the validator re-parses stored `message_action` rows (`op.commandText()`) to confirm that persisted command text still resolves to the recorded `Action`.

> **Architectural note on baseline reachability**: For HTTP requests, `AssistantModels.SessionMessage` ([AssistantModels.java#L44](../../backend/src/main/java/com/cooklens/dto/AssistantModels.java#L44)) enforces `@NotBlank` on `text` before `AssistantService.message` runs, and `PersistedSessionValidator.java:156` checks `op.commandText() != null` before calling `parse`. Consequently, the existing 94-test backend suite never passes `null` into `CookingCommands.parse`, leaving the defensive `null` guard on line 11 uncovered until dedicated unit tests are executed (confirmed by JaCoCo in Section 4.5).

### 4.1.3. Numbered Source Listing (`CookingCommands.java`)

```java
 1  package com.cooklens.service;
 2
 3  import com.cooklens.dto.AssistantModels.Action;
 4  import java.text.Normalizer;
 5  import java.util.Locale;
 6
 7  final class CookingCommands {
 8      private CookingCommands() {}
 9
10      static Action parse(String text) {
11          if (text == null) return null;
12          return switch (Normalizer.normalize(text.trim(), Normalizer.Form.NFC)
13                  .toLowerCase(Locale.ROOT)) {
14              case "bắt đầu" -> Action.start;
15              case "bước tiếp" -> Action.next;
16              case "bước trước" -> Action.previous;
17              case "nhắc lại" -> Action.repeat;
18              case "kết thúc" -> Action.finish;
19              default -> null;
20          };
21      }
22  }
```

---

## 4.2. Control-Flow Graph, Cyclomatic Complexity, and Data-Flow Analysis

### 4.2.1. Control-Flow Graph
The Control-Flow Graph (CFG) in **Figure 4.1** follows [c3 slides 19–25](materials/lectures/c3_white%20box%20testing.pdf#page=19). Sequential statements without branching (`L12–L13` normalization) are grouped into a single processing node (`Node 4`), and decision nodes (`Node 2`, `Node 5`) fan out cleanly into each branch target before converging on the single exit (`Node 12`). **Table 4.2** defines each node.

![Figure 4.1. Control-flow graph of CookingCommands.parse](evidence/white-box/cfg-cooking-commands.png)

*Figure 4.1. Control-flow graph of `CookingCommands.parse(String text)` (`N = 12` nodes, `E = 17` edges).*

*Table 4.2. Node legend for the CFG of `CookingCommands.parse`*

| Node | Type | Source Line(s) | Description | Out-degree |
| :---: | --- | --- | --- | :---: |
| `1` | Entry | `L10` | Method entry `parse(String text)` | `1` |
| `2` | Decision | `L11` | `if (text == null)` | `2` |
| `3` | Return | `L11` | `return null` (`true` branch) | `1` |
| `4` | Process | `L12–L13` | `Normalizer.normalize(text.trim(), NFC).toLowerCase(Locale.ROOT)` | `1` |
| `5` | Multiway Decision | `L12` | `switch (normalized)` (5 cases + `default`) | `6` |
| `6` | Return | `L14` | `case "bắt đầu" -> Action.start` | `1` |
| `7` | Return | `L15` | `case "bước tiếp" -> Action.next` | `1` |
| `8` | Return | `L16` | `case "bước trước" -> Action.previous` | `1` |
| `9` | Return | `L17` | `case "nhắc lại" -> Action.repeat` | `1` |
| `10` | Return | `L18` | `case "kết thúc" -> Action.finish` | `1` |
| `11` | Return | `L19` | `default -> null` | `1` |
| `12` | Exit | `L21` | Method exit / return to caller | `0` |

### 4.2.2. Four-Method Cyclomatic Complexity Proof ($V(G) = 7$)
Following [c3 slides 24–27, 38, 43, 46–48](materials/lectures/c3_white%20box%20testing.pdf#page=24), the cyclomatic complexity of `CookingCommands.parse` is verified using four independent methods:

1. **Method 1 (Edges and Nodes)**:
   - Nodes $N = 12$ (`1`–`12`), Edges $E = 17$ (`1→2`, `2→3`, `2→4`, `4→5`, six edges `5→6..11`, seven edges `3,6..11→12`).
   - $$V(G) = E - N + 2 = 17 - 12 + 2 = 7$$
2. **Method 2 (Planar Regions)**:
   - In Figure 4.1, the 7 non-crossing return paths into `Node 12` enclose $6$ bounded regions (`R1` between `3→12` and `6→12`; `R2`–`R6` between adjacent `switch` arms `6..11→12`), plus $1$ unbounded outer region (`R7`).
   - $$V(G) = 6 + 1 = 7$$
3. **Method 3 (Predicate Decisions, Out-Degree Rule)**:
   - A decision node with out-degree $k$ contributes $(k - 1)$ binary-equivalent decisions: `Node 2` (`if`, $k = 2$) contributes $2 - 1 = 1$; `Node 5` (`switch`, $k = 6$) contributes $6 - 1 = 5$.
   - $$V(G) = \sum (k_i - 1) + 1 = (1 + 5) + 1 = 7$$
4. **Method 4 ($12 \times 12$ Graph Matrix, [c3 slides 46–48](materials/lectures/c3_white%20box%20testing.pdf#page=46))**:
   - In **Table 4.3**, cell $(i, j) = 1$ iff edge $i \to j$ exists. For each non-exit row, the connection weight is $(\text{row sum}) - 1$; summing all weights and adding $1$ yields $V(G)$.

*Table 4.3. $12 \times 12$ Graph matrix for `CookingCommands.parse`*

| From \ To | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | Row Sum | Weight ($\text{Sum}-1$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | | 1 | | | | | | | | | | | 1 | 0 |
| **2** | | | 1 | 1 | | | | | | | | | 2 | **1** |
| **3** | | | | | | | | | | | | 1 | 1 | 0 |
| **4** | | | | | 1 | | | | | | | | 1 | 0 |
| **5** | | | | | | 1 | 1 | 1 | 1 | 1 | 1 | | 6 | **5** |
| **6** | | | | | | | | | | | | 1 | 1 | 0 |
| **7** | | | | | | | | | | | | 1 | 1 | 0 |
| **8** | | | | | | | | | | | | 1 | 1 | 0 |
| **9** | | | | | | | | | | | | 1 | 1 | 0 |
| **10** | | | | | | | | | | | | 1 | 1 | 0 |
| **11** | | | | | | | | | | | | 1 | 1 | 0 |
| **12** | | | | | | | | | | | | | 0 | N/A |

$$V(G) = (1 + 5) + 1 = 7$$

All four methods converge on **$V(G) = 7$** and match JaCoCo’s instrumented `Cxty = 7` in Section 4.5.

### 4.2.3. Basis Set of 7 Linearly Independent Paths
Applying [c3 slide 28](materials/lectures/c3_white%20box%20testing.pdf#page=28) (choose the shortest baseline path, then flip each predicate outcome in turn):

1. **Path 1 (Baseline)**: `1 → 2 → 3 → 12` (`text == null` is `true`)
2. **Path 2**: `1 → 2 → 4 → 5 → 6 → 12` (`text == null` is `false`, `switch` matches `"bắt đầu"`)
3. **Path 3**: `1 → 2 → 4 → 5 → 7 → 12` (`text == null` is `false`, `switch` matches `"bước tiếp"`)
4. **Path 4**: `1 → 2 → 4 → 5 → 8 → 12` (`text == null` is `false`, `switch` matches `"bước trước"`)
5. **Path 5**: `1 → 2 → 4 → 5 → 9 → 12` (`text == null` is `false`, `switch` matches `"nhắc lại"`)
6. **Path 6**: `1 → 2 → 4 → 5 → 10 → 12` (`text == null` is `false`, `switch` matches `"kết thúc"`)
7. **Path 7**: `1 → 2 → 4 → 5 → 11 → 12` (`text == null` is `false`, `switch` hits `default`)

Verification ([c3 slide 18, Step 4](materials/lectures/c3_white%20box%20testing.pdf#page=18)): $7 \text{ basis paths} \le V(G) = 7$.

### 4.2.4. Data-Flow Analysis (Definition–Use Lifecycle)
Per [c3 slides 4 and 67](materials/lectures/c3_white%20box%20testing.pdf#page=4) and Vietnamese university white-box testing reports, **Table 4.4** checks variable definition (`d`), computational/predicate use (`c-use` / `p-use`), and kill (`k`) across every path of `CookingCommands.parse`:

*Table 4.4. Data-flow (`def–use`) lifecycle check in `CookingCommands.parse`*

| Data Item | Defined (`d`) | Predicate Use (`p-use`) | Computation Use (`c-use`) | Killed (`k`) | Anomaly Check |
| --- | --- | --- | --- | --- | --- |
| Parameter `text` | `L10` (method entry) | `L11` (`text == null`) | `L12` (`text.trim()`, only when `L11` is `false`) | `L11` / `L21` (return) | Clean (`d→p-use→k` on P1; `d→p-use→c-use→k` on P2–P7; `0` undefined-use or dead-def anomalies) |
| Normalized `String` (switch selector) | `L12–L13` (return value of `Normalizer.normalize(...).toLowerCase(...)`) | `L12–L19` (`switch` case dispatch) | None | `L20–L21` (return) | Clean (`d→p-use→k` on P2–P7; never null because `L11` guards `text`) |

All `def–use` pairs (`all-defs` and `all-uses`) are exercised by `WB-01`–`WB-07`, and no data-flow anomalies (`~u`, `dd`, or `dk`) exist.

---

## 4.3. White-Box Test Case Design

Following the 5-step white-box synthesis procedure in [c3 slide 74](materials/lectures/c3_white%20box%20testing.pdf#page=74):

1. **Step 1 (Basis Path Testing)**: Cases `WB-01` through `WB-07` directly exercise Paths `1` through `7`.
2. **Step 2 (Branch & Condition Testing, Coverage Levels 1–4)**: **Table 4.5** maps every decision point and outcome in `CookingCommands.parse` per [c3 slides 10–12, 68–72](materials/lectures/c3_white%20box%20testing.pdf#page=10).
   - **Level 1 (Statement Coverage)**: All 9 executable lines (`L11`–`L19`) are executed by `WB-01`–`WB-07`.
   - **Level 2 (Branch / Decision Coverage)**: All 8 decision outcomes (`B1`–`B8`) are executed by `WB-01`–`WB-07`.
   - **Levels 3 & 4 (Condition / Decision-Condition Coverage)**: `CookingCommands.parse` contains **no compound Boolean expressions** (`&&`, `||`). Because `text == null` is atomic, satisfying Branch Coverage (Level 2) simultaneously satisfies Condition Coverage (Level 3) and Decision/Condition Coverage (Level 4).
3. **Step 3 (Loop Testing)**: Per [c3 slides 61–65](materials/lectures/c3_white%20box%20testing.pdf#page=61), loop testing targets `for`, `while`, and `do-while` constructs. `CookingCommands.parse` contains **no loops**, so loop testing is **Not Applicable (N/A)**.
4. **Step 4 (Combined Structural Core)**: Merging Steps 1–3 yields the minimal structural core `WB-01`–`WB-07` (`7` cases achieving `100%` statement, branch, data-flow, and basis-path coverage).
5. **Step 5 (Special Feature Cases, `WB-08`–`WB-12`)**: Code inspection of `L12–L13` ([c3 slide 16](materials/lectures/c3_white%20box%20testing.pdf#page=16)) identifies three non-branching transformations (`trim()`, `Normalizer.Form.NFC`, `toLowerCase(Locale.ROOT)`) plus exact-match edge cases:
   - `WB-08`: `"  BẮT ĐẦU  "`, verifying leading/trailing ASCII whitespace trimming and `Locale.ROOT` case-folding of Vietnamese `Đ → đ`, `Ắ → ắ`, `Ầ → ầ`.
   - `WB-09`: `Normalizer.normalize("bước tiếp", Normalizer.Form.NFD)`, verifying decomposed combining diacritics (`NFD`, common on macOS/mobile keyboards) normalize to `NFC` before `switch` matching.
   - `WB-10`: `"   "`, verifying whitespace-only strings trim to `""` and take `default -> null`.
   - `WB-11`: `""`, verifying empty string takes `default -> null`.
   - `WB-12`: `"bắt đầu!"`, verifying exact-match semantics (punctuation does not falsely trigger an action).

*Table 4.5. Decision and branch outcome coverage table*

| Line | Decision / Predicate | Branch ID | Outcome | Covering Test Case(s) |
| :---: | --- | :---: | --- | --- |
| `L11` | `text == null` | `B1` | `true` | `WB-01` |
| `L11` | `text == null` | `B2` | `false` | `WB-02`–`WB-12` |
| `L12, L14` | `switch (normalized)` | `B3` | `"bắt đầu"` | `WB-02`, `WB-08` |
| `L12, L15` | `switch (normalized)` | `B4` | `"bước tiếp"` | `WB-03`, `WB-09` |
| `L12, L16` | `switch (normalized)` | `B5` | `"bước trước"` | `WB-04` |
| `L12, L17` | `switch (normalized)` | `B6` | `"nhắc lại"` | `WB-05` |
| `L12, L18` | `switch (normalized)` | `B7` | `"kết thúc"` | `WB-06` |
| `L12, L19` | `switch (normalized)` | `B8` | `default` | `WB-07`, `WB-10`, `WB-11`, `WB-12` |

*Table 4.6. Traceability matrix mapping `WB-01`–`WB-12` to basis paths, statements, branches, and JUnit 5 methods*

| Case ID | Basis Path | Statements Executed | Branches Covered | JUnit 5 Method |
| :---: | :---: | --- | --- | --- |
| `WB-01` | `P1` | `L11` | `B1` | `wb01_nullInputReturnsNull` |
| `WB-02` | `P2` | `L11, L12, L13, L14` | `B2, B3` | `wb02_startCommandReturnsStartAction` |
| `WB-03` | `P3` | `L11, L12, L13, L15` | `B2, B4` | `wb03_nextCommandReturnsNextAction` |
| `WB-04` | `P4` | `L11, L12, L13, L16` | `B2, B5` | `wb04_previousCommandReturnsPreviousAction` |
| `WB-05` | `P5` | `L11, L12, L13, L17` | `B2, B6` | `wb05_repeatCommandReturnsRepeatAction` |
| `WB-06` | `P6` | `L11, L12, L13, L18` | `B2, B7` | `wb06_finishCommandReturnsFinishAction` |
| `WB-07` | `P7` | `L11, L12, L13, L19` | `B2, B8` | `wb07_unknownQuestionHitsDefaultAndReturnsNull` |
| `WB-08` | `P2` | `L11, L12, L13, L14` | `B2, B3` | `wb08_trimAndUppercaseVietnameseNormalizesToStart` |
| `WB-09` | `P3` | `L11, L12, L13, L15` | `B2, B4` | `wb09_nfdDecomposedUnicodeNormalizesToNfcNext` |
| `WB-10` | `P7` | `L11, L12, L13, L19` | `B2, B8` | `wb10_whitespaceOnlyTrimsToEmptyAndReturnsNull` |
| `WB-11` | `P7` | `L11, L12, L13, L19` | `B2, B8` | `wb11_emptyStringHitsDefaultAndReturnsNull` |
| `WB-12` | `P7` | `L11, L12, L13, L19` | `B2, B8` | `wb12_commandWithTrailingPunctuationReturnsNull` |

---

## 4.4. JUnit 5 Implementation and Execution Results

### 4.4.1. JUnit 5 Test Class (`CookingCommandsTest.java`)
Source file: [samples/cooklens/CookingCommandsTest.java](samples/cooklens/CookingCommandsTest.java) (12 individual `@Test` methods, 1-to-1 with `WB-01`–`WB-12`, verified clean with `mvn -B -f backend/pom.xml spotless:check`).

```java
package com.cooklens.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.cooklens.dto.AssistantModels.Action;
import java.text.Normalizer;
import org.junit.jupiter.api.Test;

class CookingCommandsTest {

    @Test
    void wb01_nullInputReturnsNull() {
        assertNull(CookingCommands.parse(null));
    }

    @Test
    void wb02_startCommandReturnsStartAction() {
        assertEquals(Action.start, CookingCommands.parse("bắt đầu"));
    }

    @Test
    void wb03_nextCommandReturnsNextAction() {
        assertEquals(Action.next, CookingCommands.parse("bước tiếp"));
    }

    @Test
    void wb04_previousCommandReturnsPreviousAction() {
        assertEquals(Action.previous, CookingCommands.parse("bước trước"));
    }

    @Test
    void wb05_repeatCommandReturnsRepeatAction() {
        assertEquals(Action.repeat, CookingCommands.parse("nhắc lại"));
    }

    @Test
    void wb06_finishCommandReturnsFinishAction() {
        assertEquals(Action.finish, CookingCommands.parse("kết thúc"));
    }

    @Test
    void wb07_unknownQuestionHitsDefaultAndReturnsNull() {
        assertNull(CookingCommands.parse("làm sao để ninh xương?"));
    }

    @Test
    void wb08_trimAndUppercaseVietnameseNormalizesToStart() {
        assertEquals(Action.start, CookingCommands.parse("  BẮT ĐẦU  "));
    }

    @Test
    void wb09_nfdDecomposedUnicodeNormalizesToNfcNext() {
        String nfdNext = Normalizer.normalize("bước tiếp", Normalizer.Form.NFD);
        assertEquals(Action.next, CookingCommands.parse(nfdNext));
    }

    @Test
    void wb10_whitespaceOnlyTrimsToEmptyAndReturnsNull() {
        assertNull(CookingCommands.parse("   "));
    }

    @Test
    void wb11_emptyStringHitsDefaultAndReturnsNull() {
        assertNull(CookingCommands.parse(""));
    }

    @Test
    void wb12_commandWithTrailingPunctuationReturnsNull() {
        assertNull(CookingCommands.parse("bắt đầu!"));
    }
}
```

### 4.4.2. White-Box Test Summary Report and Detailed Results
All 12 unit tests were executed on `2026-12-09` in the local Java/Maven checkout (`v2.1.0` / `ad15482`, Windows 11 `amd64`, Temurin JDK `21.0.9+10-LTS`, Maven `3.9.11`) via:

```powershell
mvn -B -f backend/pom.xml clean org.jacoco:jacoco-maven-plugin:0.8.12:prepare-agent "-Dtest=CookingCommandsTest" test org.jacoco:jacoco-maven-plugin:0.8.12:report
```

**Table 4.7** presents the White-Box Test Summary Report (matching standard Vietnamese Software Testing report forms), **Figure 4.2** shows the Maven Surefire output, and **Table 4.8** records the full per-case results (also exported in [wb-test-cases-and-results.csv](evidence/white-box/wb-test-cases-and-results.csv)).

*Table 4.7. White-box test execution summary report*

| Metric | Result | Exit Criterion / Evaluation |
| --- | :---: | --- |
| Total Test Cases Designed | `12` (`WB-01`–`WB-12`) | `7` basis paths + `5` special cases |
| Executed / Passed / Failed / Skipped | `12 / 12 / 0 / 0` | Pass rate = **`100%`** (elapsed `0.154 s`) |
| Statement (Line) Coverage | `9 / 9` (`100%`) | Met (`≥ 85%` target) |
| Branch (Decision) Coverage | `8 / 8` (`100%`) | Met (`≥ 80%` target) |
| Basis Path / Complexity Coverage | `7 / 7` (`100%`) | Met (`7/7` paths) |
| Functional Defects / Code Observations | `0` defects / `1` observation | Low-severity `trim()` vs. `strip()` note (§4.5.2) |
| Overall Verdict | **PASS** | All exit criteria satisfied |

![Figure 4.2. Maven Surefire and JaCoCo execution output for CookingCommandsTest](evidence/white-box/surefire-run-screenshot.png)

*Figure 4.2. Maven Surefire execution summary (`12/12` passed in `0.154 s`) and JaCoCo `0.8.12` report generation.*

*Table 4.8. White-box test case and result form (`CookingCommands.parse`, `v2.1.0` / `ad15482`, `2026-12-09`)*

| Case ID | Module / Path | Input (`text`) | Expected Result | Actual Result | Status | Note |
| :---: | --- | --- | --- | --- | :---: | --- |
| `WB-01` | `parse` · `P1` (`L11` `null` true) | `null` | `null` | `null` | **Pass** | Closes missed `null` guard (`0.002 s`) |
| `WB-02` | `parse` · `P2` (`L14` `"bắt đầu"`) | `"bắt đầu"` | `Action.start` | `Action.start` | **Pass** | Exact start command (`0.077 s`) |
| `WB-03` | `parse` · `P3` (`L15` `"bước tiếp"`) | `"bước tiếp"` | `Action.next` | `Action.next` | **Pass** | Exact next command (`0.002 s`) |
| `WB-04` | `parse` · `P4` (`L16` `"bước trước"`) | `"bước trước"` | `Action.previous` | `Action.previous` | **Pass** | Exact previous command (`0.001 s`) |
| `WB-05` | `parse` · `P5` (`L17` `"nhắc lại"`) | `"nhắc lại"` | `Action.repeat` | `Action.repeat` | **Pass** | Exact repeat command (`0.001 s`) |
| `WB-06` | `parse` · `P6` (`L18` `"kết thúc"`) | `"kết thúc"` | `Action.finish` | `Action.finish` | **Pass** | Exact finish command (`0.002 s`) |
| `WB-07` | `parse` · `P7` (`L19` `default`) | `"làm sao để ninh xương?"` | `null` | `null` | **Pass** | Routed to LLM Q&A (`0.002 s`) |
| `WB-08` | `parse` · `P2` (`trim` + case) | `"  BẮT ĐẦU  "` | `Action.start` | `Action.start` | **Pass** | Trims spaces & folds `Đ → đ` (`0.001 s`) |
| `WB-09` | `parse` · `P3` (`NFD` → `NFC`) | `Normalizer.normalize("bước tiếp", NFD)` | `Action.next` | `Action.next` | **Pass** | Decomposed Unicode matched (`0.004 s`) |
| `WB-10` | `parse` · `P7` (blank) | `"   "` | `null` | `null` | **Pass** | Trims to `""` → `default` (`0.002 s`) |
| `WB-11` | `parse` · `P7` (empty) | `""` | `null` | `null` | **Pass** | Empty boundary (`0.001 s`) |
| `WB-12` | `parse` · `P7` (punctuation) | `"bắt đầu!"` | `null` | `null` | **Pass** | Exact-match check (`0.002 s`) |

Raw artifacts: [TEST-com.cooklens.service.CookingCommandsTest.xml](evidence/white-box/TEST-com.cooklens.service.CookingCommandsTest.xml), [com.cooklens.service.CookingCommandsTest.txt](evidence/white-box/com.cooklens.service.CookingCommandsTest.txt), [maven-test-output.txt](evidence/white-box/maven-test-output.txt), [env-info.txt](evidence/white-box/env-info.txt).

---

## 4.5. Coverage Analysis, Findings, and Limitations

### 4.5.1. Before vs. After Coverage Comparison (JaCoCo `0.8.12`)
To quantify the concrete value added by dedicated white-box testing, JaCoCo `0.8.12` was run on `CookingCommands` **before** (existing 94-test backend suite on `v2.1.0`) and **after** executing `CookingCommandsTest` (`12` white-box cases). **Table 4.9** compares the exact metrics extracted from `jacoco.csv`.

*Table 4.9. JaCoCo `0.8.12` coverage on `CookingCommands.parse(String)` before and after `CookingCommandsTest`*

| Metric (`CookingCommands.parse`) | Before (Existing 94 Tests) | After (`CookingCommandsTest`, 12 Tests) | Delta |
| --- | :---: | :---: | :---: |
| **Instructions** | `27 / 29` (`93.1%`, 2 missed) | **`29 / 29` (`100%`, 0 missed)** | `+2` (`+6.9%`) |
| **Branches** | `7 / 8` (`87.5%`, 1 missed) | **`8 / 8` (`100%`, 0 missed)** | `+1` (`+12.5%`) |
| **Cyclomatic Complexity (`Cxty`)** | `6 / 7` (`1` missed) | **`7 / 7` (`0` missed)** | `+1` (`100%`) |
| **Lines (`L11`–`L19`)** | `9 / 9` (`100%`, `L11` partial) | **`9 / 9` (`100%`, all green)** | Full branch cover |
| **Methods (`parse`)** | `1 / 1` (`100%`) | **`1 / 1` (`100%`)** | `0` (unchanged) |

> **Instrumentation note**: JaCoCo `0.8.12` automatically filters the empty `private CookingCommands() {}` utility constructor (`L8`) and `javac`'s synthetic `switch (String)` hash-code lookup branches, so its instrumented counts (`9` lines, `8` branches, `Cxty = 7`) align exactly with the manual CFG and Graph Matrix in Section 4.2.

**Before** ([HTML report](evidence/white-box/coverage-before/com.cooklens.service/CookingCommands.java.html)): `L11` shows a yellow diamond (`1 of 2` branches missed) because the existing 94 tests never invoke `CookingCommands.parse(null)`.

![Figure 4.3. JaCoCo Before coverage summary for CookingCommands](evidence/white-box/coverage-before-summary.png)
*Figure 4.3. JaCoCo `0.8.12` baseline summary on `CookingCommands` (existing 94 tests: `93%` instructions, `87%` branches, `1` missed complexity).*

![Figure 4.4. JaCoCo Before line-by-line coverage on CookingCommands.java](evidence/white-box/coverage-before-source.png)
*Figure 4.4. Baseline source highlighting showing the partially covered `null` guard on line 11.*

**After** ([HTML report](evidence/white-box/coverage-after/com.cooklens.service/CookingCommands.java.html)): every instruction (`29/29`), branch (`8/8`), line (`9/9`), and basis path (`7/7`) is fully covered (`100%`).

![Figure 4.5. JaCoCo After coverage summary for CookingCommands](evidence/white-box/coverage-after-summary.png)
*Figure 4.5. JaCoCo `0.8.12` summary after `CookingCommandsTest` (`100%` instructions, `100%` branches, `0` missed complexity).*

![Figure 4.6. JaCoCo After line-by-line coverage on CookingCommands.java](evidence/white-box/coverage-after-source.png)
*Figure 4.6. Post-test source highlighting showing full green branch coverage on both line 11 and line 12.*

### 4.5.2. Inspection Findings, Defect Summary, and White-Box Limitations
1. **Defect Summary**: `0` functional defects were found in `CookingCommands.parse` against the `v2.1.0` specification (`12/12` cases passed).
2. **Uncovered Defensive Guard Closed**: Baseline integration tests missed the `L11` `true` branch (`2` bytecode instructions). `WB-01` closes this gap and verifies `CookingCommands.parse(null)` returns `null` safely without throwing `NullPointerException`.
3. **Code Inspection Observation (`trim()` vs. `strip()`)**: On `L12`, `String.trim()` strips ASCII whitespace (`<= '\u0020'`) but leaves Unicode non-breaking spaces (`'\u00A0'`) or zero-width spaces intact. Copy-pasted or mobile-keyboard commands surrounded by Unicode whitespace fall through to `default -> null`. Using Java 11+ `String.strip()` would harden whitespace handling (logged as a low-severity improvement observation rather than a defect against `v2.1.0`).
4. **Structural Coverage Limitation ([c3 slide 7](materials/lectures/c3_white%20box%20testing.pdf#page=7))**: As emphasized in Chapter 3, *the structure of a program tells you what is there, not what is missing*. Achieving `100%` statement, branch, data-flow, and basis-path coverage confirms all implemented branches work as coded, but does not guarantee support for unimplemented variations such as synonyms (`"tiếp theo"`, `"quay lại"`), extra internal spaces (`"bắt   đầu"`), or trailing punctuation (`"bắt đầu!"`, confirmed to return `null` in `WB-12`).

---

## 4.6. Chapter 4 Summary

Chapter 4 performed end-to-end white-box testing on `CookingCommands.parse(String text)` in CookLens `v2.1.0` (`ad15482`):
- Defined a formal white-box test plan with explicit exit criteria (`Table 4.1`), constructed a 12-node, 17-edge control-flow graph (`Figure 4.1`), proved cyclomatic complexity $V(G) = 7$ across four independent methods (`Table 4.3`), and verified variable definition–use data flow with zero anomalies (`Table 4.4`).
- Derived 12 white-box test cases (`WB-01`–`WB-12`) using HaUI's five-step procedure: 7 basis-path cases achieving `100%` statement and branch coverage plus 5 special cases verifying Vietnamese case-folding, Unicode `NFD → NFC` normalization, and blank/punctuation boundaries.
- Executed all 12 JUnit 5 tests locally via Maven Surefire (`12/12` passed in `0.154 s`, `0` failures/errors/skipped; `Table 4.7` and `Table 4.8`) and measured JaCoCo `0.8.12` coverage before and after, raising instruction coverage from `93.1%` to `100%`, branch coverage from `87.5%` to `100%`, and cyclomatic complexity coverage from `6/7` to `7/7`.
