# Phase 4 — hardware checklist U1–U7: results of the guided owner checks (started 2026-11-23)

**Status of this document:** in progress. Entries are added one check at a time, after the owner reports each
result. Phase 4 stays `OPEN — OUTCOME C`. **This document does not authorise P0** or any heavy session.

**Who does what:**
- The checks are done physically **by the owner**.
- The assistant cannot see or touch the hardware. It records only what the owner reports, or what is visible in
  photos the owner shares.

**Status words:** `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT_PERFORMED`, `REQUIRES_APPROVAL`.
- An uncertain result is never recorded as `PASS`.

## 1. Source checklist and versions

| document | sha256 | content | role here |
|---|---|---|---|
| `docs/phase4/PHASE4_THERMAL_HARDWARE_INSPECTION_GUIDE.md` (2026-11-20) | `15d8a93049ae133ea4d37f7e61be2eb9a7d7b34a14c0ef0a2910a398925f0fe1` | the IDs **U1–U7** (+ U6a) and T1–T6, the status table, and the "how / good / worrying" procedure of each check | **valid source**: it is the only version with the U1–U7 identifiers, and it defines itself as the practical companion that says *how* to do each check |
| `docs/phase4/PHASE4_THERMAL_HARDWARE_CHECKLIST.md` (2026-11-20) | `729c5118af93862a2f246b898ecc3768609bd952e68b3ab9b992bdef2b347406` | owner checks numbered 1–6 and technician checks 7–10, without U-identifiers | earlier companion; same intent |

**Differences between the two** (recorded, not resolved by editing either file):

| guide | checklist | difference |
|---|---|---|
| U1 | 1 | same check; the guide adds "photograph them" and a soft cloth under the laptop |
| U2 + U3 | 2 | the checklist merges surface and intake obstruction into one item; the guide splits them |
| U4 | 3 | the guide listens 10–20 cm from the exhaust for 1–2 min; the checklist listens near the exhaust for 30–60 s |
| U5 | 4 | the same (hand 2–3 cm from the exhaust) |
| U6, U6a | 5 | the guide separates "the base does not obstruct the intakes" (U6) from "the base fan runs" (U6a, already confirmed) |
| U7 | 6 | the same (room below about 26 °C, no sun or heater) |

**Conditions from the guide:**
- U1–U3: laptop **shut down and unplugged**.
- U4–U6: laptop **running normally**, light use only, no benchmark or stress tool.
- Tools: a torch and a phone camera.
- **Never open the laptop.**

## 2. Results

Initial state at the creation of this document (2026-11-23). Later dated entries below supersede it; this table is
kept as it was.

| # | item | status | date and time | owner's observations | photos | anomalies | action needed |
|---|---|---|---|---|---|---|---|
| U1 | air intakes and exhausts unobstructed | NOT_PERFORMED | — | — | — | — | — |
| U2 | laptop on a rigid, flat surface | NOT_PERFORMED | — | — | — | — | — |
| U3 | support / base does not block the air intake | NOT_PERFORMED | — | — | — | — | — |
| U4 | internal fan speeds up when needed | NOT_PERFORMED | — | — | — | — | — |
| U5 | air flow perceptible at the exhaust | NOT_PERFORMED | — | — | — | — | — |
| U6 | cooling base does not obstruct the intakes | NOT_PERFORMED | — | — | — | — | — |
| U6a | cooling base fan runs | (earlier) confirmed by the owner during the rr1 runs of 2026-11-18/19 (`PHASE4_THERMAL_SAFETY_AUDIT.md` §2) | 2026-11-18/19 | audible and visible | — | — | not repeated unless the owner wishes |
| U7 | room temperature not particularly high | NOT_PERFORMED | — | — | — | — | — |

### 2.1 Entry of 2026-11-23: U1–U3 (owner's report; laptop shut down)

**Evidence type:** **owner's declaration only.**
- No photographs were provided.
- The assistant saw nothing itself.
- No visual verification is documented beyond the owner's statements, which are quoted below.

**Date:** reported on 2026-11-23. The time of the session was not stated.

**Owner action outside the inspection procedure:**
- The owner states that **all grilles were cleaned with compressed air** during the session.
- Cleaning is not part of U1–U3. The guide only mentions it in a separate note ("About cleaning": laptop off, short
  bursts from outside, never let the jet spin the fan, only if the manufacturer's guidance allows it).
- **Whether those conditions were followed was not stated.**
- **The state of the grilles before cleaning was not reported and is not reconstructed here.**

| # | owner's statement (paraphrased from Italian) | status | basis | limitations |
|---|---|---|---|---|
| U1 | "All grilles are clean, without dust build-up or obstructions." | **PASS** (condition **after** cleaning) | owner's direct observation matches the guide's "good" criterion (grilles open, no dust layer) | per-zone results (underside, sides, rear, hinge area) not reported separately; the photographs asked for by the guide were not taken; **pre-cleaning state unknown**, so this result says nothing about the cooling condition during the rr1 runs of 2026-11-18/20 |
| U2 | "I consider the situation regular; I reported no problem with the support surface." | **INCONCLUSIVE** | the guide's criterion needs **what** the laptop stands on during work (desk or cooling base: rigid and flat). That was not stated | the U3 statement mentions the cooling base, but it does not say that this is the habitual support, nor whether other supports are used. Not inferred |
| U3 | "Underside air intake completely free, also with the laptop on the cooling base." | **PASS** | owner's direct observation matches the guide's "good" criterion (intake not pressed against a surface, not covered by the base frame or a foot) | the intake's position was not described; no photograph. Whether the intake sits over the base's fan area is **U6's** question, not settled here |
| U6a | — | unchanged: **confirmed earlier** (owner, rr1 runs of 2026-11-18/19) | not repeated, as instructed | — |

**Consequences recorded:**
- **The cleaning is an intervention.** The guide's §C allows only a **passive idle observation** after an
  intervention, without a new authorisation. Any heavy session still needs the owner's authorisation and the thermal
  guard.
- **Any later thermal result (for example P0) reflects the post-cleaning condition.** Because the pre-cleaning state
  is undocumented, an improvement against rr1 could not be attributed to the cleaning rather than to other factors.
- **No anomaly was reported for U1–U3,** so nothing reported so far calls for a technician before U4–U7.
  - The guide's "call a technician" triggers include an abnormal fan sound. **U4 is therefore the relevant next
    check after the compressed-air cleaning.**

**Still missing:**
- **U2:** the habitual support surface during work, and every other surface used (one line is enough).
- **Optional, for the record:** whether the fan was kept from spinning during the compressed-air cleaning.

### 2.2 Entry of 2026-11-23: U2 completed; U1 and U3 confirmed as recorded (owner's report)

**Evidence type:** **owner's declaration only.** No visual verification by the assistant; no photographs yet.

| # | owner's statement | status | basis | limitations |
|---|---|---|---|---|
| U2 | the owner confirms that the laptop habitually stands on a **raised cooling base** | **PASS** (supersedes INCONCLUSIVE of §2.1) | the guide's "good" criterion names the cooling base as a suitable support | owner's declaration; "rigid and flat" was not stated separately. No other surfaces were reported |
| U1 | — | unchanged: **PASS** (after cleaning), observations as in §2.1 | — | **photographs announced** by the owner for the afternoon of 2026-11-24. They will be added as a new entry when received; until then no visual verification exists |
| U3 | — | unchanged: **PASS**; the underside intake is declared free also on the base | — | as in §2.1 |
| U6a | — | unchanged: **confirmed earlier** (rr1, 2026-11-18/19) | — | — |

**Still open:**
- U4, U5, U6 and U7 (laptop running, light use only);
- the U1 photographs.

### 2.3 Entry of 2026-11-24: photographs received (owner)

**Files:**
- Three photographs provided by the owner, originals kept where the owner put them; not copied into the repository.
- They were converted to JPEG in a temporary folder **only for viewing**.

| file | sha256 (original HEIC) | size |
|---|---|---|
| `~/Scaricati/IMG_4353.HEIC` | `09854c532b07bd5bb45b5af4b6ce7f71cdd2ffdafd098aa96704d95542886b81` | 905 815 B |
| `~/Scaricati/IMG_4354.HEIC` | `34bb3494dd51c2712e84756aa67e8f9d4591871da3d5d6119cede5ebc7ea7cb4` | 758 112 B |
| `~/Scaricati/IMG_4355.HEIC` | `ea19b594285588ef7720db396a5a52a08f5ab39468188797101180ef4769ed78` | 375 108 B |

The files are dated 2026-11-24 14:10 on this machine (download time). The time the photos were taken was not read.

**What is visible** (description only; low light in all three):

| photo | visible | not visible |
|---|---|---|
| IMG_4353 (from above) | the laptop, lid closed (HUAWEI logo), resting on a black **KLIM** cooling base; the base on a white, flat shelf/desk; cables connected on both sides of the laptop; a mesh grille on the base's right edge | **none of the laptop's grilles** (underside, sides, rear, hinge area); the laptop's underside intake |
| IMG_4354 (from the side, at desk level) | the laptop on the base; the base **raised** on a black rear support above the white desk; cables at the left | the laptop's grilles and underside intake (too dark and at too shallow an angle) |
| IMG_4355 (from below, at desk level) | the underside of the base with a prop strut and its hinge; a slatted grille on the right; light passing between the base and the laptop's underside; a fibrous-looking patch near the strut hinge, top right | whether that patch is dust, lint or something else (**not determinable** in this light); the laptop's own intake grille |

**Effect on the results:**
- **U1:** the photographs **do not show the laptop's grilles**. So **U1 still has no visual verification**.
  - Its status stays **PASS on the owner's declaration only** (state after cleaning, §2.1).
  - The guide's "Photograph them" (line 52) refers to the grilles seen with the laptop turned over. That is still
    not documented.
- **U2:** IMG_4353 and IMG_4354 **show** the laptop on a raised cooling base standing on a flat desk surface. This
  is visual support for the owner's declaration (PASS, §2.2).
- **U3 / U6:** the laptop's underside intake and its position over the base's fan are **not visible**. The
  photographs neither confirm nor contradict U3 (PASS on declaration). They do not settle U6.
- **Unclear item:** the fibrous-looking patch in IMG_4355 is recorded as **unclear, not as an anomaly**. It is on or
  near the base, not demonstrably on the laptop's grilles.

**Still missing:**
- **Optional:** photographs of the laptop's own grilles, to give U1 a visual verification;
- U4–U7.

### 2.4 Entry of 2026-11-24 (reported about 14:14 CET): U7, room temperature (owner)

**Evidence type:** owner's reading, as stated: "temperatura 21.3 gradi c". No photograph.

| # | observation | status | basis | limitations |
|---|---|---|---|---|
| U7 | room temperature **21.3 °C** | **INCONCLUSIVE** (temperature part met) | the guide's "good" criterion has two parts: room below about 26 °C (**met**: 21.3 °C), **and** no direct sun or radiator nearby (**not reported**) | thermometer type not stated; time of the reading taken as the report time; one reading does not describe the conditions of the rr1 runs (days and nights, 2026-11-18/20). The photographs of §2.3 show the desk area in low light with no visible radiator or sunlight, but they were not taken for this purpose and are not used as evidence |

**To close U7 as PASS or FAIL, one item is missing:** whether the laptop's spot has direct sun or a radiator/heater
nearby.

### 2.5 Entry of 2026-11-24: U7 completed (owner)

| # | owner's statement | status | basis | limitations |
|---|---|---|---|---|
| U7 | no direct sun and no radiator or heater near the laptop ("no") | **PASS** (supersedes INCONCLUSIVE of §2.4) | both parts of the guide's "good" criterion are now met: 21.3 °C (< about 26 °C) and no sun or heat source nearby | owner's declaration; one reading; thermometer type not stated |

### 2.6 Context note of 2026-11-24 14:24 CET: reboot (owner)

This is not a checklist item. It is recorded because it changes the operating context of later checks and of any
future P0.
- **The owner rebooted the PC** after about 12 days of uptime (the earlier boot dated from 2026-11-12, the boot that
  produced every historical thermal sample).
- **Kernel after reboot: `7.3.5-arch1-1`.** The earlier session ran 7.2.15; the thermal safety audit named 7.2.x and
  7.3.4 as installed. It is a different kernel from the one of the rr1 runs.
- **One passive reading, 1 minute after boot** (load 1.80, boot activity):
  - k10temp still exposes only `Tctl` (no `Tdie`), so the frozen guard's sensor rule still holds;
  - Tctl 72 °C, GPU edge 51 °C;
  - swap used 0 B, memory available 11 GiB.
- **This single reading has no thermal meaning:** the machine was just booting.
- No QWSE process is running.

### 2.7 Entry of 2026-11-24 (after the reboot): U6 (owner)

| # | owner's statement | status | basis | limitations |
|---|---|---|---|---|
| U6 | "base fans under the intake, exhaust free" | **PASS** | matches the guide's "good" criterion (base fans under the intake, exhaust free; line 57) | owner's declaration; no photograph of the alignment; not stated whether the base fan was running during the check (U6a stays as confirmed earlier, not repeated) |

### 2.8 Entry of 2026-11-24 about 14:26 CET: U4 (owner); U5 not performed

| # | owner's statement | status | basis | limitations |
|---|---|---|---|---|
| U4 | "only the base can be heard" (light use, cooling base on) | **INCONCLUSIVE** | neither of the guide's criteria is met. "Good" needs an audible internal fan that rises and falls with use. "Worrying" needs silence **while the laptop clearly warms up**, or abnormal noises. The base's noise masked the internal fan, and the laptop was not warm (below) | the internal fan's state is unknown; abnormal noises (clicking, grinding, rattling) could not be judged under the base's noise |
| U5 | — | **NOT_PERFORMED** | the guide requires the internal fan to be audible (line 56); U4 did not establish that | — |

**Context reading (passive, not part of the guide):**
- 5 readings at 2-s intervals, 14:26:14–14:26:22 CET: Tctl **49.9 → 41.8 °C**; load average 0.62–0.67.
- The CPU was cool. Under such light use a laptop's internal fan may legitimately run slowly or stop.
- **Silence here is not evidence of a fault** [D].

### 2.9 Entry of 2026-11-24: U4, owner's additional statement

**Owner:** "si sente sempre quando sotto sforzo": the internal fan is always audible under load.

**Reading:**
- Together with §2.8 (fan not heard under light use, CPU cool, only the base audible), the statement describes a
  fan that **varies with use**: quiet at light load, audible under load.
- That matches the guide's "good" criterion **as a declaration of usual behaviour**.

| # | status | basis | limitations |
|---|---|---|---|
| U4 | **INCONCLUSIVE** (unchanged; one point open) | the "rising with use" part is declared by the owner | it is not stated **whether the fan has been heard under load since the compressed-air cleaning** (§2.1), nor whether it was **without abnormal noises** (clicking, grinding, rattling, changing pitch). These are the points U4 must cover after a cleaning (guide lines 55, 63, 70). It was not observed under load in this check, and the guide allows light use only |

**To close U4:** the owner's confirmation of both points. If confirmed, U4 → PASS on the owner's declaration.

### 2.10 Entry of 2026-11-24: U4 completed (owner)

**Owner, answering whether the fan has been heard under load since the cleaning and without abnormal noises:**
"tutto nella norma" (everything normal).

| # | status | basis | limitations |
|---|---|---|---|
| U4 | **PASS** (supersedes INCONCLUSIVE of §2.8–§2.9) | owner's declaration: the internal fan is quiet at light load, audible under load, heard after the cleaning, no abnormal noises; this meets the guide's "good" criterion (line 55) | owner's declaration; not observed under load during the guided check (the guide allows light use only); no recording |
| U5 | **NOT_PERFORMED** (unchanged) | requires the internal fan to be audible during the check (line 56) | — |

### 2.11 Entry of 2026-11-24: U5 (owner)

| # | owner's statement | status | basis | limitations |
|---|---|---|---|---|
| U5 | "flusso costante e caldo" (steady, warm flow) | **PASS** | matches the guide's "good" criterion (a steady, clearly warm flow; line 56) | owner's declaration. The load during the check, and the fan's audibility at that moment, were not described; the guide requires the fan to be audible (line 56) and the owner's earlier statement (§2.9–§2.10) says it is audible under load. No measurement of flow or temperature |

## 3. Final assessment (2026-11-24)

**Summary of U1–U7 (latest status of each):**

| # | item | final status | evidence | entry |
|---|---|---|---|---|
| U1 | air intakes and exhausts unobstructed | **PASS** | owner's declaration, state **after** the compressed-air cleaning; the photographs received do not show the laptop's grilles | §2.1, §2.2, §2.3 |
| U2 | laptop on a rigid, flat surface | **PASS** | owner's declaration (raised cooling base), **supported by photographs** IMG_4353 and IMG_4354 | §2.2, §2.3 |
| U3 | base / support does not block the intake | **PASS** | owner's declaration; intake not visible in the photographs | §2.1, §2.2 |
| U4 | internal fan speeds up when needed | **PASS** | owner's declaration (quiet at light load, audible under load, heard after the cleaning, no abnormal noise) | §2.8–§2.10 |
| U5 | air flow perceptible at the exhaust | **PASS** | owner's declaration | §2.11 |
| U6 | base fans under the intake, exhaust free | **PASS** | owner's declaration | §2.7 |
| U6a | cooling base fan runs | confirmed earlier (rr1, 2026-11-18/19), not repeated | owner's earlier confirmation | §2 |
| U7 | room temperature not particularly high | **PASS** | owner's reading 21.3 °C, no sun or heater nearby | §2.4, §2.5 |

**Problems found:**
- **None reported.**
- One unclear item: a fibrous-looking patch near the cooling base's strut hinge in IMG_4355. It is not determinable,
  not on the laptop's grilles, and not an anomaly.

**Not completed or not documented:**
- visual verification of U1: photographs of the laptop's grilles were not provided;
- technician checks T1–T6 (guide §B): **not verified**; they need the laptop opened and a separate decision.

**Interventions and context changes during the checklist:**
- **The owner's compressed-air cleaning of the grilles** (§2.1). The pre-cleaning state is unknown.
- **A reboot** after about 12 days of uptime, with a **new kernel 7.3.5** (§2.6).

**Residual risks [D]:**
- Every result except U2's photographic support rests on the **owner's declarations**.
- **None of these checks addresses the root of the thermal conflict.** The firmware appears to boost until Tctl
  reaches about 97–100 °C (`PHASE4_THERMAL_SAFETY_AUDIT.md` §3, §6). Clean grilles and good airflow may raise
  clocks rather than lower that plateau [H].
  - **The feasibility conclusion of `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` stays as written** until measured.
- A future P0 result reflects the post-cleaning, post-reboot, new-kernel state. **An improvement against rr1 could
  not be attributed to any single change.**

**Assessment:**
- **No hardware anomaly was reported** that would compromise thermal safety. Nothing found here argues against a
  controlled P0 from the hardware side.
- **This is not an authorisation.**

**Conditions before P0** (from `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §7–§9 and the owner's decisions):
1. **An explicit owner authorisation of P0** with the §7 parameters:
   - janas-bench short configuration on the local base `model.jns`;
   - at most 20 minutes;
   - frozen guard unchanged;
   - the defined data and stop criteria.
2. The machine idle, with **no heavy user job** running (preflight and idle wait).
3. **Optional, recommended in the feasibility audit (§8 item 5):** pin `rr1_guarded_scope.sh` and
   `run_rr1_regression.sh` before any real guarded run, by a separate decision.
4. **P0 results are diagnostics, not baselines.** C8, T1-a, T1-full, REAP, T3, M1 and E0–E9 stay not authorised
   (P4-OD-1, P4-OD-3).
