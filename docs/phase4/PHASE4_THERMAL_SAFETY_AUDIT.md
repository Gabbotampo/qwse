# Phase 4 — Thermal safety audit (2026-11-20)

Authorised by the owner on 2026-11-20 ("Thermal Safety Audit and Automatic Thermal Guard"). The scope is thermal
diagnostics, guard code, synthetic tests and documentation only.

Method:
- read-only inspection: `/proc/cpuinfo`, `/sys/class/hwmon`, `/sys/class/thermal`, the kernel journal of the
  current boot, the local rr1 thermal log and the per-suite `env.txt` records;
- one short idle reading.

Not done:
- no benchmark, no Janas, no inference;
- no artificial load;
- no change to BIOS, firmware, fans, power limits, governor, kernel, drivers or any global setting.

Evidence tags: **[V]** verified, **[I]** interpretation, **[H]** hypothesis.

## 1. Processor

| | value | source |
|---|---|---|
| model | AMD Ryzen 7 4800H with Radeon Graphics | [V] `/proc/cpuinfo` |
| family / model / stepping | 23 (17h) / 96 (60h, Renoir) / 1 | [V] `/proc/cpuinfo` |
| logical CPUs | 16 | [V] `nproc` |
| **Tjmax** | **105 °C** ("Max. Operating Temperature (Tjmax)") | [V] AMD product page for the Ryzen 7 4800H (drivers and downloads), read 2026-11-20 |
| default TDP | 45 W | [V] the same page |
| machine | laptop, vendor HUAWEI, product KLVL-WXX9, BIOS 1.22 (2023-01-31) | [V] DMI |
| CPU frequency driver | acpi-cpufreq, governor schedutil, boost on | [V] sysfs |
| power at audit time | mains (ACAD online = 1), battery 79 % "Not charging" | [V] sysfs |

## 2. Temperature sensors

| hwmon | driver | label | sysfs path | measures | limits exposed |
|---|---|---|---|---|---|
| hwmon4 | **k10temp** (PCI 0000:00:18.3) | **Tctl** | `/sys/class/hwmon/hwmon4/temp1_input` | CPU (see below) | none |
| hwmon3 | amdgpu (PCI 0000:04:00.0) | edge | `/sys/class/hwmon/hwmon3/temp1_input` | integrated GPU edge | none |
| hwmon2 | nvme | Composite | `/sys/class/hwmon/hwmon2/temp1_input` | SSD | high 79.85 °C, crit 84.85 °C |
| hwmon0/1 | ACAD / BAT0 | — | — | power supply, no temperature | — |

All units are millidegrees Celsius [V]. The hwmon numbers are assigned at boot, so the guard finds the sensor by
driver name and label, not by number.

**Tctl, k10temp:**
- [V] It is the only CPU temperature exposed. k10temp shows no `Tdie` and no `Tccd*` on this CPU. Renoir is a
  monolithic APU, so per-CCD sensors are not expected.
- [V] The k10temp module (kernels 6.18-lts and 7.3.4 installed) contains a Tctl offset table naming only the Ryzen
  5 1600X, Ryzen 7 1700X, 1800X, 2700X and Threadripper 19xx/29xx. For those models the driver adds a `Tdie`
  reading. The 4800H is not in the table, and no `Tdie` appears.
- [I] Therefore the driver applies **no offset**, and Tctl is the processor's reported die/control temperature.
  This matches the meaning AMD gives Tctl as the control temperature compared against Tjmax. Whether the SMU adds
  an internal margin to Tctl on this part is not documented publicly. That is a limit of the evidence.
- [V] Update rate: 199 reads in 10 s at idle saw 53 changes, about every 0.1 s, with a resolution of 0.125 °C.
- [V] Noise: the reading moves fast. At idle it ranged 39.5–59.4 °C within one minute (mean 45.7 °C).

**No thermal zones:** `/sys/class/thermal` has no `thermal_zone*` [V]. The ACPI firmware publishes no OS-visible
trip points. It publishes 16 "Processor" cooling devices, all at state 0 of 3 [V]. CPU thermal protection on this
machine is handled by the processor's SMU and firmware, not by the Linux thermal framework [I].

**Fans:**
- [V] No fan is visible to the OS: no `fan*_input` in any hwmon, no ACPI fan device (PNP0C0B), no vendor platform
  driver loaded.
- [V] The owner confirmed that the external cooling base's fan was running during the runs ("si sente e vede").
  It is invisible to the OS.
- Fan speeds were therefore never measured.

## 3. Origin of the 95–107 °C values

**[V] Source.** All historical temperatures come from `scripts/rr1_thermal_log.sh`:
- every 60 s while an rr1 unit was active, `sensors | awk '/Tctl/'`;
- the only `Tctl` line `sensors` prints is k10temp's, so **every logged CPU value is k10temp Tctl, from the same
  sensor for all suites**;
- all logged runs are in one boot (2026-11-12 11:14, before the first logged sample on 2026-11-18), so the hwmon
  numbering was the same;
- the `edge` column is the GPU, not the CPU. Its maximum was 85 °C.

The per-suite `env.txt` records taken before each suite show idle Tctl values of 40.8–54.8 °C [V].

**[V] Per run** (60 s samples, `results/rr1_q36_35b/thermal.log`, 1 875 samples, 2026-11-18 19:37 → 2026-11-20 11:31):

| unit | samples | Tctl mean | Tctl max | samples ≥ 95 | ≥ 100 | ≥ 105 | mean MHz |
|---|---:|---:|---:|---:|---:|---:|---:|
| speed_30720 (janas-bench 32k) | 200 | 100.4 | **109.4** | 200 | 70 | 20 | 3 234 |
| reason_dev | 1 157 | 98.3 | 108.8 | 1 133 | 127 | 27 | 3 542 |
| agent_dev24_s2_rerun | 75 | 98.7 | 107.0 | 73 | 17 | 2 | 3 507 |
| agent_dev24_s1_rerun | 69 | 98.6 | 108.6 | 68 | 11 | 2 | 3 534 |
| code_hard_dev_rerun (stopped at user request) | 6 | 94.1 | 98.5 | 5 | 0 | 0 | 3 607 |
| code_hard_dev_rerun2 | 73 | 94.7 | 104.1 | 42 | 3 | 0 | 3 585 |
| humaneval_dev | 30 | 96.5 | 103.9 | 27 | 4 | 0 | 3 649 |
| think_screen | 94 | 97.5 | 105.1 | 92 | 4 | 2 | 3 664 |
| zh_dev | 37 | 97.5 | 103.1 | 36 | 2 | 0 | 3 688 |
| refusal_dev | 48 | 97.7 | 99.0 | 47 | 0 | 0 | 3 663 |
| ctx32k_dev_v2 | 48 | 100.1 | 106.6 | 47 | 18 | 2 | 3 176 |
| no rr1 unit active (between runs) | 38 | 53.8 | 86.6 | 0 | 0 | 0 | 1 724 |

- **The maximum is 109.4 °C, not 107 °C.** It was logged on 2026-11-18 22:10:46 in the janas-bench 32k speed run.
  The 106.6 °C quoted in the regression report is the maximum of that batch (ctx32k-dev-v2, 2026-11-20 11:12:15).
- In all, 55 of 1 875 samples (2.9 %) read ≥ 105 °C, in 6 of the 11 units.
- **[V] The peaks are isolated samples.** The five highest (109.4, 108.8, 108.6, 108.6, 108.4) all have 60-s
  neighbours of 97–101 °C, for example 98.0, 98.6, **109.4**, 99.0, 98.5. The sustained level under load is a
  plateau of about 97–100 °C.
- **[I] What this means:**
  - Tctl, the sensor AMD compares with the 105 °C Tjmax, read above 105 °C in single samples.
  - Under sustained all-core load it sat 2–8 °C below Tjmax for hours.
  - A 60-s sampler cannot tell how long each excursion lasted. With a sensor that moves ~10 °C within seconds even
    at idle, single high samples are consistent with short spikes.
  - It is **not established** that the die stayed above Tjmax for any length of time. The samples are isolated
    and the SMU's internal margin is undocumented.
  - The readings do establish that the processor ran at, and briefly beyond, its rated limit throughout the rr1
    sessions.
- **[V] No kernel record of thermal or hardware trouble** in the current boot, which covers every rr1 run:
  - no MCE / machine-check / hardware-error lines;
  - no critical-temperature or thermal-shutdown messages;
  - no unexpected reboot (uptime since 2026-11-12).
  - AMD processors do not log SMU thermal throttling to the kernel, so its absence there proves nothing about
    throttling. Throttling could not be measured: no MSR access, no throttle counters were used.
- **[I] Frequencies.** All-core 3.2–3.7 GHz was sustained near 98 °C. At the peak samples the mean frequency
  ranged from 1 970 to 3 655 MHz. The firmware evidently lets the CPU boost up to its thermal limit and regulates
  there. This is typical of a laptop thermal policy that uses temperature, not power, as the binding limit. The
  OEM's exact limit is not visible to the OS.

## 4. Idle reading now

[V] 2026-11-20 20:06, 60 s at 2 s intervals, no QWSE or Janas process, a browser open (about 2 % total CPU use):

| | mean | min | max |
|---|---:|---:|---:|
| CPU Tctl | 45.7 °C | 39.5 °C | 59.4 °C |
| GPU edge | 39.3 °C | 38.0 °C | 41.0 °C |
| SSD Composite | 34.4 °C | 33.9 °C | 34.9 °C |
| mean core frequency | 1 717 MHz | 1 505 MHz | 2 040 MHz |
| CPU utilisation | 2.1 % | 1.5 % | 3.2 % |

- Mains power; load average 0.56.
- No ambient temperature sensor exists.
- **The idle state is normal.** The machine is not hot at rest, and its idle readings match the pre-suite
  `env.txt` values of 40.8–54.8 °C. There was no reason to stop any activity.

## 5. Comparison with Tjmax

| | Tctl | margin to Tjmax 105 °C |
|---|---:|---:|
| idle now (mean) | 45.7 °C | 59.3 °C |
| sustained rr1 plateau (per-unit means) | 94.1–100.4 °C | 4.6–10.9 °C |
| single-sample peaks | up to 109.4 °C | −4.4 °C |

The owner's thresholds have to be read against these historical levels (90 warning, 95 for 10 s, 100 immediate;
see PHASE4_THERMAL_GUARD_SPEC). Applied to the logged 60-s samples:
- every rr1 suite of the last three days would have reached the warning within its first minute;
- the 95 °C / 10 s stop would have triggered within 1–4 minutes of the start. The first two consecutive samples ≥ 95
  °C fell 1–4 min in.
- With 2-s sampling the stop would come at least as early.

**[I] Under the cooling conditions of 2026-11-18/20, no heavy rr1 suite can complete under the guard.** This is a
consequence of the thresholds, which are the owner's. It is not changed here.

## 6. Cooling system: what software can and cannot say

- [V] The idle temperatures are normal. The load plateau of 97–100 °C is reached within ~1 minute of a heavy
  suite. Frequencies stay high (3.2–3.7 GHz) at that temperature.
- [H] Two explanations fit and cannot be told apart in software:
  - (a) the OEM's firmware policy, which lets the 45 W part boost until Tctl reaches ~95–100 °C and holds it
    there. This is common in thin laptops.
  - (b) reduced cooling capacity: dust in the heatsink fins or intake, a weak or failing internal fan, or aged
    thermal paste. This forces the firmware to its limit sooner and makes the spikes larger.
- There is no evidence of a hardware fault: no errors, no shutdowns, normal idle. **No hardware problem is
  declared.**
- **Physical checks for the owner or a technician:**
  1. Listen to and look at the internal fan under load. It should audibly ramp up within seconds of a heavy start.
  2. Inspect the air intakes and exhausts for dust and blockage. Make sure the cooling base does not cover the
     laptop's intake.
  3. If the laptop is out of warranty, or a technician agrees, check the fins and fan for dust. Consider renewing
     the thermal paste. The BIOS dates from 2023, and the paste's age is unknown.
  4. Compare with the manufacturer's tool or BIOS options, if any exist for a performance or quiet mode. Changing
     them is the owner's decision; nothing was changed here.

## 7. Limits of the evidence

- Historical sampling was every 60 s, so peak durations are unknown.
- The SMU's internal Tctl margin and the OEM thermal limit are not visible to the OS.
- No fan telemetry exists. The internal fan's state was never measured.
- No throttle counters or package power history were recorded. The SoC power `PPT` read 8 W at idle and was not
  logged historically.
- No ambient temperature was recorded.
- The k10temp offset reasoning rests on the driver's table and labels, not on an AMD statement about the 4800H.
