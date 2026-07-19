"""
Generate a realistic (fully synthetic) industrial document corpus for
OpsBrain — Unified Asset & Operations Intelligence.

Fictional facility: "Sagarmala Petrochem Complex, Unit-3 (Crude Distillation)"
All equipment tags, incidents, personnel and standards references are invented
but follow real-world Indian refinery conventions (OISD-style numbering,
ISA tag formats, permit-to-work practice).

Outputs into data/raw/:
  - work_orders.csv          (maintenance history, 60 records)
  - inspection_records.csv   (thickness/vibration inspections, 40 records)
  - incident_reports/*.md    (6 incident & near-miss reports)
  - sop/*.md                 (2 operating procedures)
  - standards/*.md           (2 internal safety standards, OISD-style)
  - oem_manuals/*.md         (1 pump manual excerpt)
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"

EQUIPMENT = {
    "P-101A": ("Centrifugal Pump", "Crude Charge Pump A", "KirloskarFlow KF-350"),
    "P-101B": ("Centrifugal Pump", "Crude Charge Pump B", "KirloskarFlow KF-350"),
    "E-204": ("Shell & Tube Exchanger", "Crude Preheat Exchanger", "ThermaxHX ST-1200"),
    "C-301": ("Distillation Column", "Atmospheric Column", "In-house"),
    "F-101": ("Fired Heater", "Crude Charge Heater", "FurnTech FH-90"),
    "V-215": ("Pressure Vessel", "Overhead Reflux Drum", "BharatVessels PV-40"),
    "K-401": ("Compressor", "Off-gas Compressor", "AirDyn RC-220"),
    "T-501": ("Storage Tank", "Naphtha Rundown Tank", "In-house"),
    "PSV-3021": ("Relief Valve", "Column Overhead PSV", "SafeRel SR-6"),
    "GD-117": ("Gas Detector", "H2S Detector - Pump House", "SenseGuard SG-2"),
}

FAILURE_MODES = [
    "mechanical seal leak", "bearing overheating", "excessive vibration",
    "tube bundle fouling", "corrosion under insulation", "instrument drift",
    "coupling misalignment", "valve passing", "lubrication failure",
    "cavitation", "flange leak", "high differential pressure",
]

TECHNICIANS = ["R. Sharma", "A. Iyer", "S. Banerjee", "M. Khan", "P. Nair", "V. Reddy"]
STATUS = ["Completed", "Completed", "Completed", "Open", "Deferred"]
PRIORITY = ["P1-Emergency", "P2-Urgent", "P3-Planned", "P3-Planned", "P4-Opportunity"]


def gen_work_orders(n=60):
    rows = []
    start = date(2024, 1, 5)
    for i in range(n):
        tag = random.choice(list(EQUIPMENT))
        etype, service, _ = EQUIPMENT[tag]
        fm = random.choice(FAILURE_MODES)
        d = start + timedelta(days=random.randint(0, 730))
        wo = f"WO-{2024 + (i // 40)}-{1000 + i}"
        rows.append({
            "work_order_id": wo,
            "date_raised": d.isoformat(),
            "equipment_tag": tag,
            "equipment_type": etype,
            "service_description": service,
            "problem_description": f"{fm.capitalize()} observed on {tag} ({service}).",
            "action_taken": random.choice([
                f"Replaced component and tested {tag} to normal duty.",
                f"Overhauled {tag}; alignment checked within 0.05 mm TIR.",
                "Cleaned and inspected; returned to service.",
                "Temporary clamp fitted; permanent repair planned in shutdown.",
                "Awaiting spares; equipment on standby.",
            ]),
            "failure_mode": fm,
            "priority": random.choice(PRIORITY),
            "status": random.choice(STATUS),
            "technician": random.choice(TECHNICIANS),
            "downtime_hours": random.choice([0, 0, 2, 4, 8, 12, 24, 48]),
            "permit_ref": f"PTW-{d.year}-{random.randint(100, 999)}",
        })
    # Pin story-critical records so incident report cross-references are exact
    pinned_wo = [
        {
            "work_order_id": "WO-2024-1004", "date_raised": "2024-02-25",
            "equipment_tag": "P-101A", "equipment_type": "Centrifugal Pump",
            "service_description": "Crude Charge Pump A",
            "problem_description": "Mechanical seal leak observed on P-101A; seal pot level falling ~12%/day.",
            "action_taken": "Awaiting spares; deferral risk assessment raised.",
            "failure_mode": "mechanical seal leak", "priority": "P3-Planned",
            "status": "Deferred", "technician": "R. Sharma",
            "downtime_hours": 0, "permit_ref": "PTW-2024-118",
        },
        {
            "work_order_id": "WO-2025-1041", "date_raised": "2025-05-24",
            "equipment_tag": "K-401", "equipment_type": "Compressor",
            "service_description": "Off-gas Compressor",
            "problem_description": "Bearing overheating on K-401 NDE bearing; replacement required.",
            "action_taken": "Bearing replaced. Alignment record incomplete - final TIR readings missing.",
            "failure_mode": "bearing overheating", "priority": "P2-Urgent",
            "status": "Completed", "technician": "M. Khan",
            "downtime_hours": 12, "permit_ref": "PTW-2025-341",
        },
        {
            "work_order_id": "WO-2025-1077", "date_raised": "2025-04-12",
            "equipment_tag": "PSV-3021", "equipment_type": "Relief Valve",
            "service_description": "Column Overhead PSV",
            "problem_description": "PSV-3021 removed for scheduled bench test per IS-SAF-012 cl. 7.1.",
            "action_taken": "Bench tested, set pressure verified, reinstalled. Post-reinstallation acoustic leak test performed and recorded - no passing detected.",
            "failure_mode": "valve passing", "priority": "P3-Planned",
            "status": "Completed", "technician": "P. Nair",
            "downtime_hours": 4, "permit_ref": "PTW-2025-290",
        },
    ]
    pinned_ids = {r["work_order_id"] for r in pinned_wo}
    rows = [r for r in rows if r["work_order_id"] not in pinned_ids] + pinned_wo
    rows.sort(key=lambda r: r["date_raised"])
    with open(RAW / "work_orders.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def gen_inspections(n=40):
    rows = []
    start = date(2024, 2, 1)
    for i in range(n):
        tag = random.choice(list(EQUIPMENT))
        d = start + timedelta(days=random.randint(0, 700))
        kind = random.choice(["UT thickness", "Vibration", "Thermography", "Visual + DPT"])
        result = random.choice(["Acceptable", "Acceptable", "Acceptable", "Monitor", "Reject"])
        rows.append({
            "inspection_id": f"INSP-{2024 + (i // 25)}-{500 + i}",
            "date": d.isoformat(),
            "equipment_tag": tag,
            "inspection_type": kind,
            "finding": {
                "Acceptable": "Readings within acceptance criteria.",
                "Monitor": "Localised thinning near nozzle N2; re-inspect in 6 months.",
                "Reject": "Reading below retirement thickness; repair recommended per IS-SAF-012.",
            }[result],
            "result": result,
            "inspector": random.choice(TECHNICIANS),
            "reference_standard": random.choice(["IS-SAF-012", "IS-SAF-034", "API-570-equivalent"]),
        })
    pinned_ins = [
        {
            "inspection_id": "INSP-2024-503", "date": "2024-02-15",
            "equipment_tag": "P-101A", "inspection_type": "Vibration",
            "finding": "Bearing housing vibration rising trend, 4.1 mm/s RMS (limit 4.5 per IS-SAF-034); re-check in 4 weeks.",
            "result": "Monitor", "inspector": "A. Iyer",
            "reference_standard": "IS-SAF-034",
        },
        {
            "inspection_id": "INSP-2024-512", "date": "2024-02-20",
            "equipment_tag": "E-204", "inspection_type": "UT thickness",
            "finding": "Localised thinning near tube-sheet; re-inspect in 6 months.",
            "result": "Monitor", "inspector": "S. Banerjee",
            "reference_standard": "IS-SAF-012",
        },
    ]
    pinned_ids = {r["inspection_id"] for r in pinned_ins}
    rows = [r for r in rows if r["inspection_id"] not in pinned_ids] + pinned_ins
    rows.sort(key=lambda r: r["date"])
    with open(RAW / "inspection_records.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    return len(rows)


INCIDENTS = {
    "IR-2024-011.md": """# Incident Report IR-2024-011 — Seal Leak & Small Fire, P-101A

**Date:** 2024-03-18 | **Area:** Pump House, Unit-3 | **Severity:** Level 2 (Minor Fire)
**Equipment involved:** P-101A (Crude Charge Pump A)

## Summary
During normal operation, the mechanical seal on P-101A failed, releasing hot crude
which auto-ignited on the bearing housing. Field operator activated the local
extinguisher; fire out in under 2 minutes. No injuries.

## Findings
1. Work order WO-2024-1004 (seal leak, P3-Planned) had been raised 22 days earlier
   and deferred due to spares unavailability.
2. Vibration inspection INSP-2024-503 had flagged rising bearing vibration on the
   same pump one month prior with result "Monitor".
3. Standby pump P-101B was available but changeover was not performed because the
   deferral risk assessment was not communicated to the shift team.

## Root Cause
Deferred seal replacement combined with missed escalation of a "Monitor" vibration
finding. Gap between maintenance planning and operations shift handover.

## Recommendations
- R1: Any P3 deferral on rotating equipment with an open "Monitor" inspection
  finding shall be escalated per IS-SAF-034 clause 6.2.
- R2: Changeover to standby pump mandatory when seal leak WO is deferred > 14 days.
- R3: Link CMMS deferrals to shift handover log automatically.
""",
    "IR-2024-019.md": """# Near-Miss Report IR-2024-019 — H2S Alarm During Hot Work, Pump House

**Date:** 2024-06-02 | **Area:** Pump House, Unit-3 | **Severity:** Near Miss
**Equipment involved:** GD-117 (H2S Detector), P-101B

## Summary
Hot work (welding) was in progress near P-101B under permit PTW-2024-233 when
gas detector GD-117 alarmed at 12 ppm H2S. Work stopped, area evacuated, source
traced to a passing drain valve on the adjacent flare knock-out line.

## Findings
1. The hot work permit and a simultaneous drain-flushing job were both active in
   the same fire zone — a dangerous simultaneous-operations (SIMOPS) combination.
2. Permit office had no automated view of overlapping permits by area.

## Recommendations
- R1: SIMOPS matrix check to be mandatory before permit issue (IS-SAF-012 cl. 4.5).
- R2: Digital permit board with geospatial overlap flagging recommended.
""",
    "IR-2024-027.md": """# Incident Report IR-2024-027 — Exchanger E-204 Tube Leak

**Date:** 2024-08-21 | **Area:** Preheat Train, Unit-3 | **Severity:** Level 3 (Process Loss)
**Equipment involved:** E-204 (Crude Preheat Exchanger)

## Summary
Crude carry-over detected in the cooling water return from E-204 indicating a tube
leak. Exchanger isolated; unit rate reduced 15% for 36 hours.

## Findings
1. UT inspection INSP-2024-512 six months earlier recorded localised thinning
   ("Monitor") near the tube-sheet.
2. Fouling-driven high differential pressure had been logged in three work orders
   in the preceding year, accelerating erosion-corrosion.

## Root Cause
Erosion-corrosion at tube inlet aggravated by chronic fouling; monitoring finding
not linked to the fouling history in maintenance records.

## Recommendations
- R1: Correlate "Monitor" findings with repeat fouling WOs automatically.
- R2: Advance retube of E-204 to next available window.
""",
    "IR-2025-004.md": """# Incident Report IR-2025-004 — Heater F-101 Tube Skin Excursion

**Date:** 2025-01-14 | **Area:** Charge Heater, Unit-3 | **Severity:** Level 2
**Equipment involved:** F-101 (Crude Charge Heater)

## Summary
Tube skin thermocouple on F-101 pass 3 exceeded 640 °C limit for 40 minutes during
feed ramp-up following pump changeover from P-101A to P-101B. Firing corrected by
panel operator; no tube damage confirmed by follow-up thermography.

## Findings
1. Feed disturbance during pump changeover was not compensated by the heater
   firing controls quickly enough.
2. The changeover procedure SOP-U3-102 lacks a step to pre-adjust heater firing.

## Recommendations
- R1: Revise SOP-U3-102 to include heater firing pre-adjustment before changeover.
- R2: Consider feed-forward control from pump discharge flow to heater firing.
""",
    "IR-2025-009.md": """# Near-Miss Report IR-2025-009 — PSV-3021 Found Passing

**Date:** 2025-03-30 | **Area:** Column Overhead, Unit-3 | **Severity:** Near Miss
**Equipment involved:** PSV-3021, V-215, C-301

## Summary
Routine acoustic survey found PSV-3021 (column overhead relief) passing to flare.
Valve had been reinstalled after test 5 months earlier. Passing relief valves both
lose product and mask genuine overpressure protection capability.

## Findings
1. Work order for the reinstallation recorded torque values but no leak test.
2. IS-SAF-012 clause 7.3 requires post-reinstallation leak verification — step was
   missed and the omission was not caught in any review.

## Recommendations
- R1: Add mandatory leak-test checklist item to PSV reinstallation WO template.
- R2: Compliance audit of last 12 PSV reinstallations against IS-SAF-012 cl. 7.3.
""",
    "IR-2025-015.md": """# Incident Report IR-2025-015 — K-401 Trip on High Vibration

**Date:** 2025-06-08 | **Area:** Gas Recovery, Unit-3 | **Severity:** Level 3
**Equipment involved:** K-401 (Off-gas Compressor)

## Summary
K-401 tripped on high vibration; off-gas routed to flare for 6 hours (reportable
flaring event). Inspection found coupling misalignment after a bearing replacement
performed two weeks earlier under WO-2025-1041.

## Findings
1. Alignment record for WO-2025-1041 was incomplete — final TIR readings missing.
2. The same technician crew had two prior WOs with incomplete alignment records;
   pattern was visible in CMMS but never surfaced.

## Root Cause
Quality gap in maintenance execution records; no systematic review of record
completeness against procedure requirements.

## Recommendations
- R1: Auto-check WO closure records for mandatory fields (alignment TIR, torque,
  leak test) before closure is accepted.
- R2: Trend record-completeness by crew and feed into toolbox talks.
""",
}

SOPS = {
    "SOP-U3-101.md": """# SOP-U3-101 — Crude Charge Pump Operation (P-101A/B)

**Unit:** 3 | **Rev:** 4 | **Approved:** 2024-11-02

## 1. Purpose
Safe start-up, changeover and shutdown of crude charge pumps P-101A and P-101B.

## 2. Pre-start Checks
1. Confirm suction valve full open, discharge valve cracked.
2. Verify seal flush plan operating; seal pot level 40–60%.
3. Bearing lube oil level at sight-glass midpoint; oil clear, no water.
4. Confirm H2S detector GD-117 healthy (self-test) — pump house entry rule.

## 3. Start-up
1. Start motor; observe discharge pressure rise within 5 seconds.
2. Slowly open discharge valve; watch amps against nameplate limit.
3. Check vibration ≤ 4.5 mm/s RMS at bearing housings within 10 minutes.

## 4. Normal Changeover (A ↔ B)
1. Notify panel; pre-adjust F-101 firing per SOP-U3-102 step 3.2.
2. Start standby pump per Section 3 with discharge cracked.
3. Balance flows over ≥ 10 minutes; avoid heater feed disturbance > 5%.
4. Stop outgoing pump; leave on auto-standby if seal condition healthy.

## 5. Alarm Response
- Seal pot level falling > 10%/hour: suspect seal leak — raise P2 WO, plan
  changeover within 14 days per IR-2024-011 recommendation R2.
- GD-117 H2S > 10 ppm: evacuate pump house, stop hot work, inform shift lead.
""",
    "SOP-U3-102.md": """# SOP-U3-102 — Crude Charge Heater F-101 Operation

**Unit:** 3 | **Rev:** 6 | **Approved:** 2025-02-20

## 1. Purpose
Operation of fired heater F-101 including firing control during feed disturbances.

## 2. Limits
- Tube skin temperature: max 640 °C (any pass), alarm at 620 °C.
- Arch draft: −2 to −5 mmH2O.
- Fuel gas pressure: 0.8–2.5 kg/cm².

## 3. Feed Disturbance Management
3.1 Anticipated disturbances (pump changeover, tank switch) require firing
    pre-adjustment: reduce firing 5% before the disturbance, restore gradually.
3.2 During P-101A/B changeover follow SOP-U3-101 Section 4 in parallel;
    added after incident IR-2025-004.

## 4. Trip Actions
On heater trip: close fuel gas, maintain feed 2 minutes for tube cooling,
then follow emergency procedure EP-U3-01.
""",
}

STANDARDS = {
    "IS-SAF-012.md": """# IS-SAF-012 — Internal Standard: Permit to Work & Pressure Systems Integrity

**Rev:** 3 | **Owner:** HSE, Sagarmala Petrochem | *(Aligned in intent with OISD
guidance on work permits and pressure relief systems; internal document.)*

## 4. Permit to Work
4.1 All hot work, confined space entry and line-breaking require a permit.
4.4 Gas testing mandatory before hot work and every 4 hours during work.
4.5 SIMOPS check: permits in the same fire zone must be reviewed together;
    hot work shall not proceed concurrently with hydrocarbon draining/venting
    in the same zone.

## 7. Pressure Relief Devices
7.1 Every PSV shall be tested at intervals not exceeding 24 months.
7.3 After reinstallation, a leak verification (acoustic or bubble test) is
    mandatory and shall be recorded in the work order before closure.
7.5 Passing relief valves shall be treated as loss of protection and rectified
    within 30 days or compensating measures documented.
""",
    "IS-SAF-034.md": """# IS-SAF-034 — Internal Standard: Maintenance Deferral & Condition Monitoring

**Rev:** 2 | **Owner:** Reliability, Sagarmala Petrochem

## 5. Condition Monitoring Classes
5.1 Rotating equipment vibration acceptance: ≤ 4.5 mm/s RMS (zone A/B).
5.2 A "Monitor" inspection result creates a tracked action with a due date.

## 6. Deferral Control
6.1 Deferral of P1/P2 work is not permitted without unit manager approval.
6.2 Deferral of P3 work on rotating equipment that also carries an open
    "Monitor" condition-monitoring finding shall be escalated to the
    Reliability Engineer and recorded in the shift handover log.
6.3 Deferrals exceeding 14 days require a documented risk assessment
    communicated to all shift teams.
""",
}

OEM = {
    "KF-350_pump_manual_excerpt.md": """# KirloskarFlow KF-350 — Installation, Operation & Maintenance (Excerpt)

*(Fictional OEM manual for demo purposes.)*

## 6. Mechanical Seal
6.1 Seal type: dual pressurised cartridge, Plan 53B.
6.2 Seal pot level must remain 40–60%; falling level indicates inboard leak.
6.4 Expected seal life 3 years continuous duty; replace on leak, never re-lap.

## 8. Bearings & Lubrication
8.1 Bearing type: DE 7311 angular contact pair, NDE 6310 deep groove.
8.2 Oil: ISO VG 68, change every 6 months or on water contamination.
8.4 Bearing housing vibration above 4.5 mm/s RMS requires investigation;
    above 7.1 mm/s stop the pump.

## 9. Alignment
9.1 Final coupling alignment ≤ 0.05 mm TIR; record readings in maintenance file.
""",
}


def write_group(dirname, files):
    d = RAW / dirname
    d.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (d / name).write_text(content)
    return len(files)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    n_wo = gen_work_orders()
    n_ins = gen_inspections()
    n_inc = write_group("incident_reports", INCIDENTS)
    n_sop = write_group("sop", SOPS)
    n_std = write_group("standards", STANDARDS)
    n_oem = write_group("oem_manuals", OEM)
    print(f"Corpus generated: {n_wo} work orders, {n_ins} inspections, "
          f"{n_inc} incident reports, {n_sop} SOPs, {n_std} standards, {n_oem} OEM manuals")


if __name__ == "__main__":
    main()
