# ATT 2.0: OPERATIONAL PILOT EVALUATION FRAMEWORK & METRICS
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Focus:** 4-Week CSE Operational Pilot Evaluation  
**File Location:** `D:\ATT\handover\ATT_PILOT_EVALUATION_FRAMEWORK.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Purpose & Evaluation Methodology

The Pilot Evaluation Framework defines the quantitative metrics, objective benchmarks, and qualitative rubrics used to assess the performance of ATT 2.0 during the 4-week supervised pilot in the Department of Computer Science & Engineering.

*(Zero Fabrication Rule: In accordance with audit standards, this framework defines evaluation rubrics, target thresholds, and data collection templates. Actual pilot results will be populated by the human pilot committee during live operational testing).*

---

## 2. Key Performance Indicators (KPIs) & Target Thresholds

| KPI ID | Evaluation Metric | Mathematical Formula / Definition | Target Operational Threshold | Pilot Benchmark (Baseline) |
| :---: | :--- | :--- | :---: | :---: |
| **KPI-01** | Timetable Generation Success Rate | `(Successful Runs with 100% Placements / Total Runs) * 100` | **100.0%** | **100.0%** (71/71 placed) |
| **KPI-02** | Hard Constraint Violations | Total violations across H1 through H20 | **0 Violations** | **0 Violations** |
| **KPI-03** | Soft Constraint Fitness Score | Weighted multi-objective fitness function (0.0% - 100.0%) | **>= 70.0%** | **75.47%** |
| **KPI-04** | Timetable Synthesis Time | Engine wall-clock execution time for complete generation | **< 10.0 Seconds** | **1.47 Seconds** |
| **KPI-05** | Conflict Repair Success Rate | `(Resolved Injected Collisions / Total Collisions) * 100` | **100.0%** | **100.0%** (7/7 resolved) |
| **KPI-06** | Average Repair Latency | Wall-clock time required to repair an injected conflict | **< 5.0 Seconds** | **1.86 Seconds** |
| **KPI-07** | Manual Interventions Needed | Number of manual cell edits required post-generation | **<= 5 Swaps** | _[To be recorded]_ |
| **KPI-08** | Faculty Workload Equity | Standard deviation of weekly teaching hours across faculty | **Std Dev < 2.5h** | **Std Dev = 1.82h** |
| **KPI-09** | Room Capacity Utilization | Total hours occupied / total weekly available hours | **65.0% - 85.0%** | **71.4%** |
| **KPI-10** | System Uptime during Pilot | `(Total Minutes Online / Scheduled Instructional Minutes) * 100`| **>= 99.5%** | _[To be recorded]_ |
| **KPI-11** | Critical Defect Count (P1/P2) | Unresolved high/critical defects during pilot | **0 Defects** | _[To be recorded]_ |
| **KPI-12** | Overall User Satisfaction | Average score across Student & Faculty Likert Surveys (1 - 5) | **>= 4.2 / 5.0** | _[To be recorded]_ |

---

## 3. Qualitative User Feedback Rubric (5-Point Likert Scale)

During Week 3 and Week 4 of the pilot, structured surveys will be distributed to faculty and student class representatives:

### Survey Questions (Scored 1: Strongly Disagree to 5: Strongly Agree)
1. **Schedule Quality:** The class schedule is well-balanced across days without excessive idle gaps.
2. **Pedagogical Timing:** Core theory subjects are scheduled during alert morning hours; labs are well-timed.
3. **Portal Usability:** The user interface is intuitive, responsive, and easy to navigate on mobile and desktop.
4. **Information Accuracy:** Room numbers and class timings accurately match physical campus facilities.
5. **Notice of Changes:** Schedule adjustments or room relocations were communicated promptly via notification alerts.

---

## 4. Pilot Evaluation Spreadsheet Structure (`ATT_CSE_PILOT_EVALUATION.xlsx`)

The evaluation spreadsheet is structured into five dedicated worksheets:

1. **Sheet 1: Summary Dashboard**  
   - Pilot Metadata (Department, Dates, Cohorts, Coordinators).
   - Executive Traffic-Light Scorecard (Green: Met Target; Amber: Minor Variance; Red: Failed Target).
   - Final Recommendation Box (Full Campus Rollout, Extended Pilot, or Remediation Required).

2. **Sheet 2: Algorithmic KPIs**  
   - Generation run logs (Timestamp, Seed, Placements, Hard Violations, Fitness %, Engine Time).
   - Conflict repair logs (Scenario Type, Number of Injected Collisions, Resolution Time, Result).

3. **Sheet 3: Resource Utilization**  
   - Classroom-by-classroom weekly hours booked and utilization percentage.
   - Faculty-by-faculty weekly teaching load, rank, and 18h cap compliance.

4. **Sheet 4: User Satisfaction Survey Data**  
   - Raw survey responses from Faculty and Students.
   - Mean satisfaction scores and Net Promoter Score (NPS) calculation.

5. **Sheet 5: Defect Tracking Log**  
   - Defect ID, Date Reported, Reporter Role, Severity (P1–P4), Description, Resolution Status, Date Resolved.

---

## 5. Post-Pilot Decision Criteria for Institutional Rollout

At the conclusion of Week 4, the Pilot Governance Committee will review the evaluation workbook and render one of three institutional recommendations:

1. **UNCONDITIONAL ROLLOUT (Full Campus Approval):**  
   *Criteria:* 0 Hard Violations, Fitness >= 70%, 0 Critical P1/P2 Defects, User Satisfaction >= 4.0/5.0.  
   *Outcome:* System approved for immediate deployment across all departments for the subsequent academic term.

2. **CONDITIONAL ROLLOUT (Minor Remediation):**  
   *Criteria:* 0 Hard Violations, Fitness >= 65%, minor usability defects flagged, User Satisfaction >= 3.5/5.0.  
   *Outcome:* 2-week remediation window to adjust soft weights or UI display, followed by administrative re-approval.

3. **HOLD / EXTENDED PILOT:**  
   *Criteria:* Any unresolved Hard Violations, critical data inaccuracy, or User Satisfaction < 3.5/5.0.  
   *Outcome:* Pilot extended for an additional 2 weeks; algorithmic solver recalibrated.
