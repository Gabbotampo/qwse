# Phase 4 — Thermal hardware inspection guide (2026-11-20)

A practical companion to PHASE4_THERMAL_HARDWARE_CHECKLIST.md. It says **how** to carry out each check, and who
should do it.

**Background** (PHASE4_THERMAL_SAFETY_AUDIT; PHASE4_THERMAL_GUARD_E2E_VALIDATION §7):
- Under sustained rr1 load the CPU's Tctl held 97–100 °C, with isolated 60-s samples up to 109.4 °C. Tjmax is
  105 °C.
- At idle the machine is normal: 45.7 °C and 49.0 °C mean in two observations on 2026-11-20.

**What this does not establish:**
- Software readings cannot tell an aggressive manufacturer thermal policy from reduced cooling, and **no fault is
  established**.
- Nothing here says the paste must be replaced.
- Nothing here changes BIOS, firmware, voltages, governor, power limits or fan curves.
- Nothing here asks the owner to open the laptop.

**This guide does not authorise a heavy session.** The thermal guard (90 °C warning, 95 °C for 10 s stop, 100 °C
immediate stop) stays in force whatever the results. A heavy run to "test the fix" is not authorised.

## Verification status

At the start every physical item is **not verified**, except one with a documented confirmation.

| # | item | who | status | evidence |
|---|---|---|---|---|
| U1 | air intakes and exhausts unobstructed | owner | **not verified** | — |
| U2 | laptop on a rigid, flat surface | owner | **not verified** | — |
| U3 | support / base does not block the air intake | owner | **not verified** | — |
| U4 | internal fan speeds up when needed | owner | **not verified** | — |
| U5 | air flow perceptible at the exhaust | owner | **not verified** | — |
| U6 | cooling base does not obstruct the intakes | owner | **not verified** | — |
| U6a | cooling base fan runs | owner | **confirmed** (owner, during the rr1 runs of 2026-11-18/19: audible and visible) | PHASE4_THERMAL_SAFETY_AUDIT §2 |
| U7 | room temperature not particularly high | owner | **not verified** (no ambient sensor) | — |
| T1 | fan inspection | technician | **not verified** | — |
| T2 | fin cleaning | technician | **not verified** | — |
| T3 | heatsink check | technician | **not verified** | — |
| T4 | thermal contact | technician | **not verified** | — |
| T5 | thermal paste assessment | technician | **not verified** | — |
| T6 | mechanical problems | technician | **not verified** | — |

The cooling system is **not** declared fixed. Update this table only with a dated note of who checked what and
what was seen.

## A. Checks the owner can do (no tools, laptop not opened)

Allow about 15 minutes. Use a torch, and a phone camera for photos. Do U1–U3 with the laptop **shut down and
unplugged**. Do U4–U6 with it **running normally**: light use only, no benchmark or stress tool.

| # | how | good | worrying |
|---|---|---|---|
| U1 | Close the lid, turn the laptop over onto a soft cloth and shine the torch into every grille: underside, sides, rear and hinge area. Photograph them. | grilles open, the fins or fan behind them visible, no dust layer | grey felt or lint mats, blocked slots, crumbs, hair |
| U2 | Check what the laptop stands on during work. | a desk or the cooling base: rigid and flat | a bed, sofa, cushion, lap, cloth or soft mat |
| U3 | Look at where the underside intake grille is (U1), then at what touches it in the working position. | the intake faces open air or the cooling base's fan area | intake pressed against a surface, or covered by the base's frame or a rubber foot |
| U4 | Start light use (e.g. play a video in the browser) and keep an ear 10–20 cm from the exhaust for 1–2 minutes. | an audible fan, rising and falling with use | silence while the laptop clearly warms up; clicking, grinding, rattling, a sound that keeps changing pitch |
| U5 | Hold the back of your hand 2–3 cm from the exhaust while the fan is audible. | a steady, clearly warm flow | hardly any movement, or very hot air with little movement |
| U6 | With the laptop on the cooling base, check that the base's fans sit under the laptop's intake and do not blow across or against the exhaust. | base fans under the intake, exhaust free | base fan off or misaligned; the base frame covering intake grilles |
| U7 | Note the room temperature (any room thermometer) and the laptop's surroundings. | room below about 26 °C, no direct sun or radiator nearby | a warm room, sun on the laptop, a heater next to it |

**About cleaning:**
- Compressed air, used in short bursts into the grilles from outside, is a common owner-level clean. Do it with the
  laptop off, and only if the manufacturer's guidance allows it.
- Never let the air jet spin the fan.
- If unsure, leave cleaning to a technician.
- **Do not open the laptop** without the skills and tools for this model. Opening can affect the warranty and
  damage ribbon cables or the fan.

**When to call a technician instead:**
- any U-check is worrying;
- the fan sounds abnormal;
- the laptop is under warranty;
- the owner has not opened this model before.

## B. Checks for a technician (laptop opened by a qualified person)

Ask the technician to note each item as seen, with photos where possible, before and after any action.

| # | check | what to look for | what not to do |
|---|---|---|---|
| T1 | fan inspection | blades intact and clean; bearing play or wobble; free spin by hand; noise; connector seated; the fan reaching speed under normal load | no fan-curve or firmware change |
| T2 | fin cleaning | dust layer on the intake side of the fin stack (often hidden behind the fan); clean it with the method suited to the model | no liquids near electronics |
| T3 | heatsink | heat pipes straight, not crushed or dented; heatsink not warped; all screws present | no modification to the cooling hardware |
| T4 | thermal contact | screws tightened in the marked order; even paste spread on the CPU and GPU dies when lifted; pads present and placed on memory and VRMs | do not lift the heatsink only "to have a look" without being ready to renew the paste |
| T5 | thermal paste assessment | dry, cracked, pumped-out or very thin paste. **Renew only if the assessment shows it is needed**, with a suitable compound; the BIOS dates from 2023 and the paste's age is unknown | no automatic replacement; no liquid metal |
| T6 | mechanical | loose parts, a damaged fan cable, blocked internal ducts, foam or tape over vents, swollen battery | — |

Not in scope for anyone:
- BIOS or firmware changes;
- raised thermal or power limits;
- disabled hardware protection;
- undervolting or voltage changes;
- fan-curve changes without specific data;
- modifications the model does not support.

## C. After the checks

1. Fill in the status table: item, result, date, who, photo reference.
2. After any intervention, the only measurement allowed without a new authorisation is a **passive idle
   observation** of a few minutes (the method of PHASE4_THERMAL_GUARD_E2E_VALIDATION §7), with no load.
3. Whether and how heavy work resumes is the owner's decision, in a new authorisation. Any heavy rr1 session still
   starts only through the thermal guard.
