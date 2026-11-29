# 🏛️ Amrita Vishwa Vidyapeetham (Mysuru Campus) — Testing Dataset for Automated Timetable Generator

This dataset provides a realistic, verified, and strictly partitioned academic dataset for stress-testing and validating the **Automated University Timetable Generator (CSP + Genetic Algorithm)**.

---

## 📌 Data Source Integrity Rules

Every record in this dataset contains an explicit provenance tag:
- `data_source = "OFFICIAL_VERIFIED"`: Real academic data collected and verified from official Amrita Vishwa Vidyapeetham Mysuru campus portals (`https://www.amrita.edu/campus/mysuru/`).
- `data_source = "SYNTHETIC_TEST_DATA"`: Clearly labelled synthetic data generated for combinatorial benchmarking, edge case validation, and stress-testing.

---

## 📁 Dataset Folder Structure

```
amrita_mysuru_testing_dataset/
├── 01_faculty/
│   ├── faculty.csv                  # 114 Faculty (48 Official Verified + 66 Synthetic)
│   ├── hod.csv                      # 6 Official Verified Department Heads & Chairpersons
│   ├── faculty_availability.csv     # Weekly availability matrix (80% available / 20% unavailable)
│   ├── faculty_preferences.csv      # Faculty time/day preference scores (0.1 to 1.0)
│   └── faculty_subjects.csv         # Teaching competency allocations (2-5 subjects/faculty)
│
├── 02_academics/
│   ├── schools.csv                  # 5 Academic Schools (Computing, Arts/Commerce, Sciences, Business, Education)
│   ├── departments.csv              # 7 Departments (CS, Management, Visual Media, Languages, Sciences, Math, Business)
│   ├── programs.csv                 # 20 Degree Programs (BCA, MCA, BBA, B.Com, MBA, B.Sc., Ph.D.)
│   ├── semesters.csv                # 114 Semester definitions
│   ├── subjects.csv                 # 179 Subjects (31 Official Verified + 148 Synthetic)
│   ├── sections.csv                 # 45 Sections across cohorts (35-60 students)
│   └── subject_requirements.csv     # Weekly session breakdown (theory vs 2-hour continuous lab)
│
├── 03_infrastructure/
│   ├── rooms.csv                    # 56 Rooms across capacity tiers (30, 40, 50, 60, 80, 100, 120, 150, 200, 1200)
│   ├── labs.csv                     # 14 Specialized Labs (Programming, AI, Cyber Security, Visual Media, Sciences)
│   ├── facilities.csv               # 8 Campus Facilities (Amriteshwari Hall, Digital Library, Gym, Medical, etc.)
│   ├── room_requirements.csv        # Classroom and hardware equipment rules per subject
│   └── time_slots.csv               # Monday-Saturday periods with defined morning tea & lunch breaks
│
├── 04_constraints/
│   ├── constraints.csv              # Formal Hard (10) and Soft (9) scheduling constraints with penalty weights
│   ├── csp_test_cases.csv           # 55 Comprehensive CSP Test Cases covering all constraint types
│   └── dynamic_test_cases.csv       # 10 Incremental rescheduling scenarios (preserving unaffected classes)
│
├── 05_ga/
│   ├── ga_test_population.csv       # Multi-chromosome gene pool for Genetic Algorithm optimization tests
│   └── ga_fitness_test_cases.csv    # Fitness function validation across conflict scenarios
│
├── 06_timetable/
│   ├── timetable_input.csv          # Standardized input schema for generator ingestion
│   └── expected_timetable_output.csv# Expected conflict-free timetable solutions with fitness scores
│
├── 07_evaluation/
│   └── evaluation_metrics.csv       # Benchmark metrics across Small, Medium, and Large test datasets
│
├── 08_synthetic/
│   ├── synthetic_faculty.csv        # Isolated synthetic faculty records
│   ├── synthetic_subjects.csv       # Isolated synthetic subject records
│   ├── synthetic_rooms.csv          # Isolated synthetic room records
│   ├── synthetic_labs.csv           # Isolated synthetic laboratory records
│   └── synthetic_sections.csv       # Isolated synthetic section records
│
├── 09_sources/
│   └── source_registry.csv          # Complete registry of all official and synthetic data sources
│
├── dataset_summary.csv              # Quantitative metrics, entity counts, and verification audit
└── README.md                        # Documentation and usage guide
```

---

## 📊 Benchmark Dataset Sizing

| Scale Profile | Faculty Count | Subject Count | Section Count | Classroom Count | Laboratory Count | Target Test Use Case |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Small Test** | 20 | 40 | 10 | 15 | 5 | Quick unit tests & sanity checks (< 2 sec) |
| **Medium Test**| 50 | 100 | 25 | 30 | 10 | Departmental scheduling validation (< 5 sec) |
| **Large Test** | 114 | 179 | 45 | 56 | 14 | Full campus combinatorial stress test (< 10 sec) |

---

## ⚙️ How to Test with the ATT Generator

1. **CSP Constraint Verification**:
   Execute the 55 test cases in `04_constraints/csp_test_cases.csv` against `backend/app/core/ai/csp_solver.py`.
2. **Genetic Algorithm Fitness Benchmark**:
   Feed `05_ga/ga_test_population.csv` into `backend/app/core/ai/genetic_algorithm.py` and verify that fitness converges > 95.0.
3. **Dynamic Rescheduling Validation**:
   Test minimum perturbation on `04_constraints/dynamic_test_cases.csv` to ensure unaffected classes remain intact.

*Generated on 2026-08-19 for Amrita Vishwa Vidyapeetham Mysuru Campus Timetable Benchmark.*
