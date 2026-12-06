# White-Box Testing Analysis: `CookingCommands.parse`

This document supports **Deliverable 3** of the HaUI Software Testing assignment ([Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)): *Choose a small program or module whose source code you can study, and carry out white-box testing on it.*

It follows the white-box testing methods in [c3_white box testing.pdf](materials/lectures/c3_white%20box%20testing.pdf): Control Flow Graph (CFG), Cyclomatic Complexity, Basis Path Testing, Statement Coverage, and Branch Coverage.

Hoàng Tấn Minh owns Chapter 4 and the parser test evidence. The parser cases can run in a local Java/Maven checkout without the deployed CookLens stack. [Team plan](README.md#3-four-week-plan-for-three-members)

---

## 1. Module Under Test

Source file: [CookingCommands.java](../../backend/src/main/java/com/cooklens/service/CookingCommands.java)

`CookingCommands.parse(String text)` translates Vietnamese step-control commands sent by the user in chat (`AssistantService`) into deterministic `Action` enum values without invoking the LLM.

```java
package com.cooklens.service;

import com.cooklens.dto.AssistantModels.Action;
import java.text.Normalizer;
import java.util.Locale;

final class CookingCommands {
    private CookingCommands() {}

    static Action parse(String text) {
        if (text == null) return null;                                         // L11
        return switch (Normalizer.normalize(text.trim(), Normalizer.Form.NFC)  // L12
                .toLowerCase(Locale.ROOT)) {                                   // L13
            case "bắt đầu" -> Action.start;                                    // L14
            case "bước tiếp" -> Action.next;                                   // L15
            case "bước trước" -> Action.previous;                              // L16
            case "nhắc lại" -> Action.repeat;                                  // L17
            case "kết thúc" -> Action.finish;                                  // L18
            default -> null;                                                   // L19
        };
    }
}
```

---

## 2. Control Flow Graph (CFG)

```mermaid
flowchart TD
    N1["1: Entry parse(text)"] --> N2{"2: text == null (L11)"}
    N2 -- "true" --> N3["3: return null (L11)"]
    N2 -- "false" --> N4["4: normalize NFC + trim + lower (L12-13)"]
    N4 --> N5{"5: switch (L12)"}
    N5 -- "'bắt đầu'" --> N6["6: Action.start (L14)"]
    N5 -- "'bước tiếp'" --> N7["7: Action.next (L15)"]
    N5 -- "'bước trước'" --> N8["8: Action.previous (L16)"]
    N5 -- "'nhắc lại'" --> N9["9: Action.repeat (L17)"]
    N5 -- "'kết thúc'" --> N10["10: Action.finish (L18)"]
    N5 -- "default" --> N11["11: return null (L19)"]
    N3 --> N12["12: Exit"]
    N6 --> N12
    N7 --> N12
    N8 --> N12
    N9 --> N12
    N10 --> N12
    N11 --> N12
```

---

## 3. Cyclomatic Complexity and Basis Paths

### Cyclomatic Complexity $V(G)$
- **Nodes ($N$)**: $12$
- **Edges ($E$)**: $17$
- **Formula 1**: $V(G) = E - N + 2 = 17 - 12 + 2 = 7$
- **Formula 2 (Predicate Nodes)**:
  - `if (text == null)` contributes $1$ binary decision.
  - `switch` with $6$ outcomes (`5` cases + `default`) contributes $6 - 1 = 5$ decision predicates.
  - $V(G) = P + 1 = (1 + 5) + 1 = 7$.

### Basis Set of 7 Independent Paths
1. **Path 1**: `1 -> 2 -> 3 -> 12` (`text == null`)
2. **Path 2**: `1 -> 2 -> 4 -> 5 -> 6 -> 12` (`"bắt đầu"`)
3. **Path 3**: `1 -> 2 -> 4 -> 5 -> 7 -> 12` (`"bước tiếp"`)
4. **Path 4**: `1 -> 2 -> 4 -> 5 -> 8 -> 12` (`"bước trước"`)
5. **Path 5**: `1 -> 2 -> 4 -> 5 -> 9 -> 12` (`"nhắc lại"`)
6. **Path 6**: `1 -> 2 -> 4 -> 5 -> 10 -> 12` (`"kết thúc"`)
7. **Path 7**: `1 -> 2 -> 4 -> 5 -> 11 -> 12` (`default` — any non-matching string)

---

## 4. White-Box Test Cases

`WB-01` through `WB-07` are designed to exercise all seven basis paths. `WB-08` through `WB-10` check normalization and blank input. Record the actual result of each case during execution.

| TC ID | Basis Path / Target | Input (`text`) | Expected Output |
| --- | --- | --- | --- |
| `WB-01` | Path 1 (`text == null` true) | `null` | `null` |
| `WB-02` | Path 2 (`case "bắt đầu"`) | `"bắt đầu"` | `Action.start` |
| `WB-03` | Path 3 (`case "bước tiếp"`) | `"bước tiếp"` | `Action.next` |
| `WB-04` | Path 4 (`case "bước trước"`) | `"bước trước"` | `Action.previous` |
| `WB-05` | Path 5 (`case "nhắc lại"`) | `"nhắc lại"` | `Action.repeat` |
| `WB-06` | Path 6 (`case "kết thúc"`) | `"kết thúc"` | `Action.finish` |
| `WB-07` | Path 7 (`default`) | `"làm sao để ninh xương?"` | `null` |
| `WB-08` | Normalization (`trim` + `toLowerCase`) | `"  BẮT ĐẦU  "` | `Action.start` |
| `WB-09` | Normalization (NFD decomposed Unicode → NFC) | `Normalizer.normalize("bước tiếp", NFD)` | `Action.next` |
| `WB-10` | Empty / whitespace-only (`default`) | `"   "` | `null` |

> **Note on `WB-09`**: Decomposing `"bước tiếp"` with `Normalizer.Form.NFD` produces combining diacritics; `CookingCommands.parse` normalizes back to `NFC` before matching `case "bước tiếp"` and returning `Action.next`. See the concrete JUnit 5 test class in [samples/cooklens/CookingCommandsTest.java](samples/cooklens/CookingCommandsTest.java).

---

## 5. Execution and coverage evidence

Run the parser sample by placing it under `backend/src/test/java/com/cooklens/service/` in a local test checkout, then run `mvn -B -f backend/pom.xml -Dtest=CookingCommandsTest test` from the repository root. Keep the Surefire output and map the six JUnit methods to the ten case IDs. One method groups `WB-02` through `WB-06`.

For the source-level coverage analysis, map each executed basis path to its statements and decision outcomes. The target is all seven paths and all eight source-level outcomes in `parse` (two null-guard outcomes and six switch outcomes). Report any instrumented coverage with its tool and scope. The private constructor lies outside the method under test.
