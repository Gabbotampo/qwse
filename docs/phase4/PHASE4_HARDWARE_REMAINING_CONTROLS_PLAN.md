# Phase 4 — plan for the remaining hardware controls U4–U7 (2026-11-23; preparation only)

**Status:**
- Phase 4 stays `OPEN — OUTCOME C`.
- **P0 is not authorised.**
- This document prepares the owner's physical checks. It runs nothing and records no result.
- Results go to `PHASE4_HARDWARE_CHECKLIST_RESULTS.md` only after the owner reports them.

**Sources:**

| file | sha256 | role |
|---|---|---|
| `docs/phase4/PHASE4_THERMAL_HARDWARE_INSPECTION_GUIDE.md` | `15d8a93049ae133ea4d37f7e61be2eb9a7d7b34a14c0ef0a2910a398925f0fe1` (checked) | **the official guide**. References below are to its "Verification status" table (lines 25–40), §A table (lines 50–58), "About cleaning" (60–66), "When to call a technician" (68–72), §B and §C (95–101) |
| `docs/phase4/PHASE4_HARDWARE_CHECKLIST_RESULTS.md` | `64626582a7f5e71008a023c2ae53a9f4df3ba937a6c75e2b4d9a0196a2912fde` (checked) | current results register |

The earlier `PHASE4_THERMAL_HARDWARE_CHECKLIST.md` is **not** used as a normative source.

## 1. Current state of U1–U7 (from the register; owner's declarations, no visual verification)

| # | guide item | register status | basis | open point |
|---|---|---|---|---|
| U1 | air intakes and exhausts unobstructed | **PASS** (state after the owner's compressed-air cleaning) | §2.1 and §2.2 | **photographs** announced for the afternoon of 2026-11-24; pre-cleaning state unknown; per-zone details not reported |
| U2 | laptop on a rigid, flat surface | **PASS** (raised cooling base) | §2.2 | "rigid and flat" not stated separately |
| U3 | support / base does not block the air intake | **PASS** | §2.1, §2.2 | intake position not described; alignment with the base's fan belongs to U6 |
| U4 | internal fan speeds up when needed | NOT_PERFORMED | — | this plan, §2 |
| U5 | air flow perceptible at the exhaust | NOT_PERFORMED | — | this plan, §2 |
| U6 | cooling base does not obstruct the intakes (procedure: base fans under the intake, exhaust free) | NOT_PERFORMED | — | this plan, §2 |
| U6a | cooling base fan runs | confirmed earlier (owner, rr1 runs of 2026-11-18/19) | initial table | **not repeated** |
| U7 | room temperature not particularly high | NOT_PERFORMED | — | this plan, §2 |

**Already done, not to be repeated:** the compressed-air cleaning. Any later thermal change must not be attributed
to it without data (register §2.1).

## 2. Instructions for U4–U7

**Operating conditions common to U4–U6** (guide §A, line 48):
- laptop **running normally**;
- **light use only, no benchmark or stress tool.**

**Practical consequence [D]:** no heavy job should run during U4–U6, including the owner's own builds. A heavy job
would make the fan sound and the air flow unrepresentative of "light use".

**Tools** (guide §A, line 47): a torch and a phone camera. A room thermometer for U7 (guide U7).

**Durations** (guide §A, line 47):
- the guide gives **about 15 minutes for all of part A (U1–U7)**;
- per check it states a duration **only for U4 (1–2 minutes)**;
- for U5–U7 none is given, and none is invented here.

### U4 — internal fan speeds up when needed (guide line 55)

> Start light use (e.g. play a video in the browser) and keep an ear 10–20 cm from the exhaust for 1–2 minutes.
> good: an audible fan, rising and falling with use. worrying: silence while the laptop clearly warms up; clicking,
> grinding, rattling, a sound that keeps changing pitch.

**Laptop:** on.

**Owner's steps:**
1. Start light use, for example a video in the browser.
2. Keep an ear **10–20 cm from the exhaust** (the outlet grille identified in U1).
3. Listen for **1–2 minutes**.

**What to listen for:**
- **good:** the fan is audible, and its sound rises and falls with use;
- **anomalous:**
  - silence while the laptop clearly warms up;
  - clicking, grinding or rattling;
  - a pitch that keeps changing.

**Recording rule:**

| status | when |
|---|---|
| **PASS** | fan audible and varying with use |
| **FAIL** | any "worrying" sign |
| **INCONCLUSIVE** | the fan cannot be told apart from the cooling base's noise; or the laptop did not warm up and the fan stayed silent (neither criterion is met) |

**Technician:** if the fan sounds abnormal (guide line 70), a technician check is recommended **instead of** any
owner action.

**Report:**
1. whether the fan is audible;
2. whether the sound rises and falls;
3. any abnormal noise;
4. listening time and the light use made;
5. whether the cooling base was on;
6. approximate date and time.

**Why it matters now [D]:**
- It is the first check after the compressed-air cleaning.
- The guide warns never to let the air jet spin the fan (line 63), and it is not recorded whether that was
  respected.

### U5 — air flow perceptible at the exhaust (guide line 56)

> Hold the back of your hand 2–3 cm from the exhaust while the fan is audible.
> good: a steady, clearly warm flow. worrying: hardly any movement, or very hot air with little movement.

**Laptop:** on, light use, **immediately after U4** while the fan is audible.

**Owner's steps:** hold the **back of the hand 2–3 cm from the exhaust**. Do not put fingers or objects into the
grille.

**Recording rule:**

| status | when |
|---|---|
| **PASS** | steady, clearly warm flow |
| **FAIL** | hardly any movement, or very hot air with little movement |
| **INCONCLUSIVE** | the fan was not audible (U4's condition not met), or the flow cannot be judged |

**Report:**
1. the flow felt: steady or weak;
2. how warm it was;
3. whether the fan was audible at the time;
4. approximate date and time.

### U6 — the cooling base does not obstruct the intakes (guide line 57)

> With the laptop on the cooling base, check that the base's fans sit under the laptop's intake and do not blow
> across or against the exhaust.
> good: base fans under the intake, exhaust free. worrying: base fan off or misaligned; the base frame covering
> intake grilles.

**Laptop:** on (guide line 48), standing on the cooling base in the working position.

**Owner's steps:**
1. Look from the side and, with the torch, between the laptop and the base.
2. Check that **the base's fans sit under the laptop's intake**.
3. Check that **they do not blow across or against the exhaust**.
4. A photograph from the side is useful.

**Separate from U6a:**
- U6a (the base fan runs) is already confirmed and **is not repeated**.
- If the owner happens to notice the base fan **off** during U6, that is **new evidence**. It is recorded as a U6
  anomaly, without rewriting U6a's history.

**Separate from U3:**
- U3 is recorded as "intake free, also on the base".
- U6 asks **where** the base's fans are relative to that intake, and whether the exhaust is free.

**Recording rule:**

| status | when |
|---|---|
| **PASS** | base fans under the intake, exhaust free |
| **FAIL** | fans misaligned, frame over intake grilles, flow against the exhaust |
| **INCONCLUSIVE** | the position cannot be seen |

**Report:**
1. the position of the base's fans relative to the intake;
2. whether the exhaust is free;
3. a photograph if possible;
4. approximate date and time.

### U7 — room temperature not particularly high (guide line 58)

> Note the room temperature (any room thermometer) and the laptop's surroundings.
> good: room below about 26 °C, no direct sun or radiator nearby. worrying: a warm room, sun on the laptop, a heater
> next to it.

**Laptop:** any state (visual and ambient only).

**Owner's steps:**
1. Read **any room thermometer**.
2. Note the surroundings: sun, radiator or heater nearby.

**Recording rule:**

| status | when |
|---|---|
| **PASS** | the reading is below about 26 °C, with no sun or heat source next to the laptop |
| **FAIL** | a warm room, sun on the laptop, or a heater next to it |
| **INCONCLUSIVE** | no thermometer available. The guide asks for a reading; "feels normal" is not a reading |

**Report:**
1. the temperature read and the thermometer used;
2. time of day;
3. the surroundings;
4. **whether this is the usual working spot and time** (rr1 ran over days and nights) [D].

**Limitation:** the machine has no ambient sensor (`PHASE4_THERMAL_SAFETY_AUDIT.md` §2, §7). One reading does not
describe the conditions of the rr1 runs.

## 3. Recommended order and dependencies

1. **U7 first,** at any time: independent, no laptop action.
2. **U6**, laptop on the base, running with light use: a visual check of the position.
3. **U4**, light use and listening for 1–2 minutes.
4. **U5 right after U4**, while the fan is audible: **depends on U4**.

U4 → U5 is the only hard dependency. U6 before U4 avoids moving the laptop after the listening.

**One session, laptop on, light use only.** Reporting all four results together is fine. The register records them
check by check.

## 4. Thermal safety classification [D]

| check | kind | load | in the thermal guard's scope? |
|---|---|---|---|
| U1–U3 | purely visual, laptop off | none | no |
| U7 | purely visual / ambient | none | no |
| U6 | visual, laptop on, light use | light (the owner's normal use) | no: not a QWSE session |
| U4, U5 | laptop on, light use (a browser video) | light | no: not a QWSE session |
| none | significant load | — | — |

**About this classification:**
- It rests on the **workload**, not on duration.
- A browser video is a light, user-level load. Its Tctl is not recorded here, and the guide asks for none.
- **No check requires a significant load.** If any step ever seemed to need one, it would be outside the guide and
  would need a separate authorisation.
- The thermal guard stays mandatory for every QWSE activity in its scope.
- Its thresholds, CPU boost, power limits and the fans are not touched.

## 5. Documentary check of the register

| # | finding | where | handling |
|---|---|---|---|
| R1 | U6a's status in the initial table is "(earlier) confirmed …", not one of the five status words | register §2, initial table | **recorded only.** If the owner wishes, a later entry can state it as `PASS` (historical, rr1 2026-11-18/19) without changing the original row |
| R2 | U1 is `PASS`, while the photographs the guide asks for ("Photograph them", line 52) are still pending | register §2.1, §2.2 | consistent with the register's own limitation note. To be completed by a new entry when the photos arrive (afternoon of 2026-11-24) |
| R3 | U2's guide criterion says "rigid and flat"; the owner stated "raised cooling base" | register §2.2 | recorded as a limitation in the register; no change |
| R4 | the guide's status-table title for U6 ("cooling base does not obstruct the intakes") is narrower than its procedure (fans under the intake, exhaust free) | guide lines 32 and 57 | the plan follows the procedure (§2, U6) |
| R5 | the guide's part A heading says "no tools", then asks for a torch and a phone camera | guide lines 45 and 47 | wording only; the tools are listed in this plan |
| R6 | no duplicated rows; dated entries §2.1 and §2.2 are in order; dates 2026-11-23; U1 photos due 2026-11-24 | register | consistent |
| R7 | durations per check are not in the guide (only U4) | guide | stated as "not specified" here |

**Information still missing (not already given by the owner):**
- U4–U7 results;
- the U1 photographs.

## 6. Anomalies and blocks

- **None reported so far.** Nothing in U1–U3 calls for a technician before U4–U7.
- **Possible blocks:**
  - an abnormal fan sound in U4 means technician (guide line 70), and P0 is not proposed until it is resolved;
  - weak flow in U5, or misalignment in U6, would need a corrective step by the owner, then a re-check.

## 7. Activities that need a separate authorisation

- **P0**, the controlled thermal test of `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §7.
- Any **technician** work (guide §B, T1–T6): it means opening the laptop, possibly affects the warranty, and is
  never assumed authorised.
- **Further cleaning.** The owner's compressed-air cleaning is already done; it is not repeated.
- After any intervention, the only measurement the guide allows without a new authorisation is a **passive idle
  observation** of a few minutes, with no load (§C item 2).
- **Out of scope for everyone** (guide lines 87–93):
  - BIOS or firmware changes;
  - raised thermal or power limits;
  - disabled hardware protection;
  - undervolting;
  - fan-curve changes without data;
  - unsupported modifications.
- **Not to be changed in this work** (brief): CPU boost, governor and the guard's thresholds. Each would need a new
  explicit owner decision.
