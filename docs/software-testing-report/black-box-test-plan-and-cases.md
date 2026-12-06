# Black-Box Testing Plan and Test Cases: CookLens

This document supports **Deliverable 2** of the HaUI Software Testing assignment ([Course Assignment, slide 2](materials/lectures/c0_course%20assignment.pdf#page=2)):
1. Draw up a test plan
2. Write the test cases
3. Execute the tests
4. Report the results

Vũ Xuân Hùng owns the test plan, case sheet, execution evidence, defects, and requirement-to-case map for Chapter 3. Deliver these together after four weeks. [Team plan](README.md#3-four-week-plan-for-three-members)

Use the API contract for API expectations and the ICT report for product requirement IDs. [API contract](../contracts/mvp-v1.md) · [ICT report Tables 1.3 and 1.4](materials/ict/Report_CookLens_EN.pdf#page=18)

---

## 1. Test Plan

### 1.1. Objective and System Under Test (SUT)
- **System** — CookLens `v2.1.0`, source commit `ad15482`. Record the runtime versions shown by the target instance when running against deployed images.
- **Objective** — Evaluate the photo-to-recipe workflow and cooking state changes using externally observable behavior. Document which requirements the executed cases cover.

### 1.2. Scope
- **Core cases** — `BB-01`–`BB-07`, `BB-09`–`BB-14`, `BB-19`, and `BB-20`. These cover upload and recognition, manual dish selection, dish-scoped recipe results and detail, client confidence labels, and the cooking session lifecycle.
- **Supplementary cases** — `BB-08` and `BB-15`–`BB-18`. Run these where fixtures, provider configuration, and time permit. Allow at least 24 hours before handoff when testing session expiry.
- **Additional environments** — Physical Android testing, aggregate model evaluation, and full non-functional acceptance are outside the core run. CookLens product exclusions are listed in [ICT Report §1.1.2.1](materials/ict/Report_CookLens_EN.pdf#page=18).

### 1.3. Test Environment
- **Real stack** — Use a team-accessible instance of the pinned release. Run the core web flow in Chromium and send requests to its public API for API-level cases. The [repository test guide](../testing.md) documents how to run Playwright against an existing instance.
- **Mocked client** — Use Playwright response fixtures for exact confidence values and client rendering. Record the fixture and distinguish the results from model or service behavior.
- **Optional mobile** — If a device and reachable API are available, record device, OS, app version, connection, and separately executed cases.

### 1.4. Entry and Exit Criteria
- **Entry** — The intended real stack reports `status: "ready"` from `/api/health`. Mocked client cases can start independently once their fixtures load. Record a missing or unhealthy real stack as an environment blocker.
- **Exit** — Every core case has an executed result or a documented block. Attach evidence to completed runs, record observed mismatches in the defect log, and link each retest to its original result. Identify blocked coverage in the report.

---

## 2. Black-Box Test Design Techniques Applied

Following [c2_black box testing.pdf](materials/lectures/c2_black%20box%20testing.pdf):

### 2.1. Equivalence Partitioning (EP) & Boundary Value Analysis (BVA)

| Feature / Input | Valid Partitions | Invalid Partitions | Boundary Values Tested |
| --- | --- | --- | --- |
| **Image format** (`POST /api/vision/predict`) | `image/jpeg`, `image/png` (single-frame) | GIF, WebP, text file, animated PNG/GIF, corrupted bytes | Valid JPEG, valid PNG, GIF renamed `.jpg` |
| **Image size** | Decodable JPEG/PNG up to `10 MiB` (`10,485,760 B`) | `0 B` (empty), `> 10 MiB` | `0 B`, `10 MiB`, `10 MiB + 1 B` |
| **Image resolution** | Decodable image within `25,000,000` pixels, subject to the other validation checks | `> 25,000,000` pixels | `5,000 × 5,000` px and `5,000 × 5,001` px |
| **Client confidence display** | A supported top prediction becomes `Món gợi ý` from `54%`, with labels from `70%` and `90%`. Other eligible predictions appear as possibilities from `7%`. | Values below `7%` are hidden. Real API rejection cases are tested separately. | `6.9%`, `7.0%`, `53.9%`, `54.0%`, `69.9%`, `70.0%`, `89.9%`, `90.0%` in mocked responses |
| **Recipe search `top_k`** (`POST /api/recipes/search`) | Integer `1..3` (default `3`) | `≤ 0`, `≥ 4`, float (`1.5`), boolean (`true`) | `0`, `1`, `3`, `4` |
| **Recipe search `query`** | `null`/blank (falls back to dish display name), `1..200` chars | `> 200` chars | `0` (blank), `1`, `200`, `201` chars |
| **Assistant `text`** (`POST .../messages`) | Non-blank, `1..2000` UTF-16 code units | Blank/whitespace-only, `> 2000` UTF-16 code units | `""`, `"   "`, `1`, `2000`, `2001` |

### 2.2. State Transition Testing: Cooking Session Lifecycle

| Current State | Event / Input | Guard / Condition | Next State | Expected Output |
| --- | --- | --- | --- | --- |
| *(none)* | `POST /api/assistant/sessions` | Valid `recipe_id`, matching `corpus_version`, and new `operation_id` | `ready` | `current_step = 0`, `version = 0` |
| `ready` | Action `start` (`Bắt đầu`) | `expected_version == current` | `cooking` | `current_step = 1`, `version + 1` |
| `cooking` | Action `next` (`Bước tiếp`) | `expected_version == current` | `cooking` | Increment the step up to `total_steps`, and increment the version |
| `cooking` | Action `previous` (`Bước trước`) | `expected_version == current` | `cooking` | Decrement the step down to `1`, and increment the version |
| `cooking` | Action `repeat` (`Nhắc lại`) | `expected_version == current` | `cooking` | `current_step` unchanged, `version + 1` |
| `ready` or `cooking` | Action `finish` (`Kết thúc`) | `expected_version == current` | `finished` | Step unchanged, `version + 1` |
| `cooking` | Action with stale `expected_version` | New `operation_id` and `expected_version != current` | `cooking` | HTTP `409` `SESSION_VERSION_CONFLICT`, with step and version unchanged |
| `cooking` | `POST .../messages` (Q&A) | Valid text, within 12 req/min & budget | `cooking` | Grounded answer; `current_step` unchanged |

---

## 3. Black-Box Test Cases Table

These are planned cases. For each executed fixture or boundary value, record a separate row in the run log with the case ID, fixture, build, date, environment, expected result, actual result, status (`Pass`, `Fail`, `Blocked`, or `Not Run`), and evidence. Use the historical references to select cases and fixtures.

| TC ID | Module / FR | Technique | Input / Action | Expected Output | Historical Reference |
| --- | --- | --- | --- | --- | --- |
| `BB-01` | Vision (`FR-01`) | EP | Upload valid sharp JPEG of *Phở* (`≤ 10 MiB`) | HTTP `200`, with three catalog predictions in descending confidence order. Record whether *Phở* is in the top three for this fixture. | Representative photo evaluation in `acceptance.md` |
| `BB-02` | Vision (`FR-01`) | EP | Upload a 0-byte file and a corrupted JPEG as separate fixtures | HTTP `400` `INVALID_IMAGE`, with Vietnamese feedback in the UI | Invalid-file evaluation in `acceptance.md` |
| `BB-03` | Vision (`FR-01`) | EP | Send a GIF or WebP to the upload API with its original media type | HTTP `415` `UNSUPPORTED_MEDIA_TYPE` | Invalid-format evaluation in `acceptance.md` |
| `BB-04` | Vision (`FR-01`) | BVA | Compare decodable JPEG fixtures of exactly `10 MiB` and `10 MiB + 1 B` | Size limit accepts `10 MiB` for further validation and rejects `10 MiB + 1 B` with `413` `UPLOAD_TOO_LARGE` | API contract and upload-limit history in `acceptance.md` |
| `BB-05` | Vision (`FR-01`) | BVA | Upload decodable PNG fixtures on each side of the pixel limit | Pixel limit permits `25 MP` for further validation and rejects `> 25 MP` with `400` `INVALID_IMAGE` | API contract and invalid-file evaluation in `acceptance.md` |
| `BB-06` | Vision (`FR-02`) | EP | Upload a motion-blurred dish photo | HTTP `422` `IMAGE_BLURRY`, with no dish suggestion and a retake prompt | ICT report Table 2.10 |
| `BB-07` | Vision (`FR-02`) | EP | Upload the non-food light-bulb fixture from Issue #49 | HTTP `422` `NON_FOOD` on epoch 5 and no dish suggestion | Epoch 5 light-bulb regression in `acceptance.md` |
| `BB-08` | Vision (`FR-02`) | EP | Upload a labeled out-of-catalog dish photo | Expect rejection for the labeled fixture. Record the returned code or the incorrectly suggested dish. | Epoch 5 detected 17/33 held-out `other_food` images in `acceptance.md` |
| `BB-09` | Catalog (`FR-03`) | EP | Search `"pho"` or `"bun dau"` without accents in the catalog picker | Matching dish is shown and can be selected | ICT report Table 2.25 |
| `BB-10` | Recipes (`FR-04`) | EP | Search the API with `confirmed_dish="pho"` and `top_k=3` | HTTP `200` with up to three *Phở* recipes from the seeded corpus, all for the confirmed dish | Retrieval evaluation in `acceptance.md` |
| `BB-11` | Recipes (`FR-04`) | BVA | Test `top_k` values `0`, `1`, `3`, `4` and query lengths `200` and `201`, varying one input at a time | Accept `1`, `3`, and `200` with otherwise valid inputs. Reject `0`, `4`, and `201` with `422` `VALIDATION_ERROR`. | API contract |
| `BB-12` | Recipes (`FR-05`) | EP | Open a recipe returned by `BB-10` | HTTP `200` with ingredients, sequential steps and source name, URL and license | Corpus validation and API contract |
| `BB-13` | Recipes (`FR-05`) | EP | Fetch a well-formed recipe ID absent from the corpus | HTTP `404` `RECIPE_NOT_FOUND` | Recipe error check in `acceptance.md` |
| `BB-14` | Assistant (`FR-06`) | State transition | Create a session for a multi-step recipe and send `start`, `next`, `previous`, `repeat`, and `finish` through the public actions API | Steps `0 → 1 → 2 → 1 → 1 → 1` and status `ready → cooking → finished`. Use a fresh operation ID and the latest version for each action. | Session action contract and Playwright regression |
| `BB-15` | Assistant (`FR-07`) | State / grounding | At step 2, ask a question answered by that step with an available provider | Compare the reply against the recipe and check that `current_step` stays at `2`. Record the provider and model. | ICT report Table 2.19 |
| `BB-16` | Assistant (`FR-08`) | Persistence | Reload during a session and check expiry after 24 hours as a separate run | Reload restores the active step. An expired API session returns `410` `SESSION_EXPIRED`. | `AssistantJvmRestartTest` and API contract |
| `BB-17` | Assistant (`FR-09`, `NFR-04`) | EP | Save BYOK settings through the client and check validation of a prohibited endpoint in a controlled test environment | Valid settings are accepted. A prohibited internal endpoint is rejected. | Existing endpoint guard regression |
| `BB-18` | Assistant (`NFR-05`) | BVA | With a configured provider, send twelve distinct valid questions and a thirteenth within a minute | The thirteenth request is rate-limited. Record the actual request and response times. | ICT report Table 3.3 |
| `BB-19` | Client (`FR-02`) | BVA | Mock valid sorted prediction responses at each confidence boundary in §2.1 | Suggestions start at `54%`, optional labels change at `70%` and `90%`, and possibilities are visible from `7%`. | Existing client and Playwright suites |
| `BB-20` | Assistant (`FR-06`) | State transition | In a cooking session, send a new action with a version from before the last successful action | `409` `SESSION_VERSION_CONFLICT`. A follow-up read returns the step and version that existed immediately before the rejected action. | Session action contract |

---

## 4. Defect Log and Regression References

For each observed mismatch, record the case ID, build, reproduction steps, expected and actual behavior, severity, status, and evidence. Earlier CookLens issues provide regression context for the new run.

| Defect ID | Summary | Expected vs. Actual | Severity | Resolution |
| --- | --- | --- | --- | --- |
| **Issue #49** | Non-food image (light bulb) suggested as *Bánh tét* (63.06%) on 30-class model | **Expected**: Reject non-food image with no dish suggestion. **Actual**: Suggested *Bánh tét* at 63.06%. | High | Raised 30-class threshold to 65%, then trained 32-class epoch 5 model with `NON_FOOD` class (returns `422 NON_FOOD`). |
| **Issue #66** | Custom BYOK LLM endpoint must block internal/loopback addresses | **Expected**: Reject `127.0.0.1` / private IPs (SSRF prevention). **Actual**: Verified blocked before outbound call. | High | Enforced by `OutboundEndpointGuard`; covered by `OutboundEndpointGuardTest`. |
| **Issue #67** | Multi-plate / low-light *Cơm tấm* photo rejected on the 30-class model | A later evaluation ranked *Cơm tấm* first for 4/5 related images at 25–49% on epoch 5. | Medium | Use a recorded fixture to check the selected release and identify which photo was tested. |
