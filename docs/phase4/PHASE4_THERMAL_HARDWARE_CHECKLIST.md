# Phase 4 — Thermal hardware checklist before heavy work resumes (2026-11-20)

**Why:**
- Under sustained rr1 load the CPU's Tctl sat at 97–100 °C, with isolated 60-s samples up to 109.4 °C
  (PHASE4_THERMAL_SAFETY_AUDIT).
- The Ryzen 7 4800H's Tjmax is 105 °C.
- At idle the machine is normal: 45–49 °C mean in two observations on 2026-11-20.

**What software can and cannot show:**
- Software cannot tell an aggressive OEM thermal policy from reduced cooling: dust, a weak fan, aged paste.
- No fan is visible to the operating system.
- **No fault is established.**
- These checks are physical and must be done by a person.
- The thermal guard (90 / 95 for 10 s / 100 °C) stays in force whatever they find.

**Not on this list, and not to be done:**
- BIOS changes, raised thermal or power limits, disabled hardware protection;
- undervolting or voltage changes;
- fan-curve changes without specific data;
- modifications the laptop model does not support.

## A. Checks the owner can do (no tools, laptop closed)

Do these with the laptop shut down and unplugged for cleaning-type checks; with it running for the airflow checks.

| # | check | how | good result | worrying result |
|---|---|---|---|---|
| 1 | air intakes and exhausts | look at every grille: underside, sides, rear hinge area; use a torch | grilles clear, no visible dust mats or lint | grey felt-like dust on grilles, blocked slots |
| 2 | what the laptop stands on | the base and the cooling base must leave the underside intake open; no cloth, bed, sofa or flat mat under the intake | intake grille faces open air or the cooling base's fan area | intake pressed against a solid or soft surface; base plate covering the intake |
| 3 | internal fan really spins | during normal use, put an ear near the exhaust; then start something light (a web page with video) and listen for 30–60 s | audible fan, rising with use | silence while the laptop gets hot, clicking, grinding or rattling |
| 4 | air coming out | hold the back of the hand 2–3 cm from the exhaust while the fan is audible | clear, warm-to-hot steady flow | weak flow, or very hot air with little movement |
| 5 | cooling base | check that its fan(s) spin and that its airflow is aimed at the laptop's intake, not across it | base fan directly under the intake | base fan off, or misaligned with the intake |
| 6 | room | note the room temperature; avoid direct sun and radiators | room below ~26 °C | warm room, laptop next to a heat source |

Compressed air, held upright, in short bursts **into the exhaust from outside**, with the fan held still or the
laptop off, is a common owner-level clean. Do it only if the manufacturer's guidance allows it. Never let the fan
spin up from the air jet. If unsure, leave it to a technician.

## B. Checks for a technician (opening the laptop)

Opening the chassis may affect the warranty and needs the right tools. A technician or the manufacturer's service
is the better choice when:
- any check in A is worrying;
- the laptop is under warranty;
- the owner has not opened this model before.

| # | check | what the technician looks for |
|---|---|---|
| 7 | heatsink fins and fan | a dust layer on the fin stack's intake side, lint on the fan blades, a worn fan bearing (wobble, noise), a fan connector properly seated |
| 8 | thermal contact of the heatsink | heatsink screws present and tightened in the correct order, no warped heat pipe, even contact on the CPU/GPU dies |
| 9 | thermal paste / pads | dried, cracked or pumped-out paste; misplaced or torn pads on the memory and VRMs. Renew with a suitable compound only if needed; the BIOS dates from 2023, and the paste's age is unknown |
| 10 | after any intervention | the owner re-runs **only** the passive idle observation (PHASE4_THERMAL_GUARD_E2E_VALIDATION §8 method). Any heavy session later still goes through the thermal guard |

## C. How to report back

For each check, write down: done or not, result (good / worrying / unclear), date, and who did it. Add a photo of
the grilles or fins if something is worrying.

A heavy rr1 session is not to be started without the thermal guard. These checks do not authorise one: the owner
decides whether to resume, and under which conditions, in a new authorisation.
