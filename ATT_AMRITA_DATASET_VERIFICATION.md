# ATT 2.0: Amrita Mysuru Institutional Dataset Verification
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 5 — Institutional vs. Synthetic Data Audit  
**Source Directory**: `amrita_mysuru_testing_dataset/`  
**Status**: AUDITED & CLASSIFIED  

---

## 1. Executive Summary

The `amrita_mysuru_testing_dataset/` provides a partitioned academic and infrastructure benchmark created specifically for Amrita Vishwa Vidyapeetham, Mysuru Campus. This audit separates **official verified institutional assets** from **synthetic test records** to ensure that production operations rely on authenticated campus data while algorithm stress tests can leverage realistic synthetic cohorts.

Every record in this dataset contains an explicit provenance marker:
- `OFFICIAL_VERIFIED`: Real academic data collected from official Amrita Mysuru campus portals (`https://www.amrita.edu/campus/mysuru/`).
- `SYNTHETIC_TEST_DATA`: Clearly tagged synthetic records generated for combinatorial benchmarking across Small, Medium, and Large scaling tiers.

---

## 2. Provenance Classification by Subdirectory

| Category / Directory | Files | Total Records | Official Verified | Synthetic Test Data | Primary Purpose |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`01_faculty/`** | 5 | 6,553 | **54** | 6,499 | HODs, faculty rosters, availability matrices, teaching allocations |
| **`02_academics/`** | 7 | 618 | **186** | 250 | Schools, departments, degree programs, semesters, courses |
| **`03_infrastructure/`**| 5 | 270 | **17** | 61 | Classrooms, computer labs, science labs, facilities, time slots |
| **`04_constraints/`** | 3 | 84 | 0 | 0 | 10 Hard + 9 Soft constraint penalty rules, 55 CSP test cases |
| **`05_ga/`** | 2 | 560 | 0 | 0 | Population chromosomes, fitness benchmark scenarios |
| **`06_timetable/`** | 2 | 384 | 0 | 0 | Standardized ingestion schema, expected conflict-free outputs |
| **`07_evaluation/`** | 1 | 3 | 0 | 0 | Performance targets across Small (<2s), Medium (<5s), Large (<10s) |
| **`08_synthetic/`** | 5 | 377 | 0 | 377 | Isolated synthetic cohorts for standalone load testing |
| **`09_sources/`** | 1 | 9 | 0 | 0 | Formal registry of all institutional URLs and verification timestamps |

---

## 3. Verified Institutional Infrastructure Assets

### 3.1 Verified Specialized Laboratories (`03_infrastructure/labs.csv`)

| Lab ID | Laboratory Name | Lab Code | Type | Capacity | Hardware / Software Equipment | Department / School |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`LAB_001`** | Computer Lab 1 (Programming) | `CL-101` | Programming Lab | 40 | Fast Ethernet, UPS, GCC, Python, Java, VS Code | Computer Science / Computing |
| **`LAB_002`** | Computer Lab 2 (Software Dev) | `CL-102` | Software Lab | 40 | Dual Monitors, Gigabit LAN, IntelliJ, Docker, Git | Computer Science / Computing |
| **`LAB_003`** | Computer Lab 3 (Data Science & AI) | `CL-103` | AI Lab | 40 | NVIDIA GPU Workstations, TensorFlow, PyTorch, CUDA | Computer Science / Computing |
| **`LAB_004`** | Computer Lab 4 (Cyber Security) | `CL-104` | Security Lab | 40 | Isolated Network Pods, Firewalls, Kali, Wireshark | Computer Science / Computing |
| **`LAB_005`** | Computer Lab 5 (Database Systems)| `CL-105` | Database Lab | 40 | PostgreSQL, Oracle 19c, MySQL, MongoDB | Computer Science / Computing |
| **`LAB_006`** | Visual Media Production Lab | `VM-201` | Visual Media Lab | 35 | Apple Mac Workstations, Wacom, Adobe Creative Cloud | Visual Media / Arts & Humanities |
| **`LAB_007`** | Physics Laboratory | `SC-301` | Physics Lab | 45 | Optical Benches, Spectrometers, Laser Setup, MATLAB | Sciences / Physical Sciences |
| **`LAB_008`** | Chemistry Laboratory | `SC-302` | Chemistry Lab | 45 | Fume Hoods, Centrifuges, Colorimeters, ChemDraw | Sciences / Physical Sciences |

### 3.2 Verified Campus Facilities (`03_infrastructure/facilities.csv`)

| Facility ID | Facility Name | Facility Type | Capacity | Building Location | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **`FACIL_001`**| Amriteshwari Hall | Auditorium / Hall | 1,200 | Main Academic Block | Major conventions, fests, conferences, laser projectors |
| **`FACIL_002`**| Central Digital Library | Library | 300 | Library Block | Automated digital library with LMS, e-journals, reading rooms |
| **`FACIL_003`**| Multi-Gymnasium & Fitness Centre | Sports / Fitness | 80 | Sports Complex | Modern multi-gym with professional fitness trainers |
| **`FACIL_004`**| Campus Medical Centre & Clinic | Health Facility | 20 | Amenities Block | Resident doctor, first aid, emergency ambulance support |
| **`FACIL_005`**| Seminar Hall 1 | Seminar Hall | 200 | Main Academic Block | Air-conditioned seminar hall with dual projectors |
| **`FACIL_006`**| Seminar Hall 2 | Seminar Hall | 150 | Computing Block | Interactive smart seminar hall with live streaming |
| **`FACIL_007`**| Student Cafeteria & Food Court | Dining | 400 | Amenities Block | Hygienic vegetarian food court for students and staff |
| **`FACIL_008`**| Campus Transport Fleet | Transport | 600 | Transport Depot | Dedicated buses connecting major Mysuru city routes |

---

## 4. Academic Data Verification

### 4.1 Verified Academic Schools & Departments (`02_academics/`)
1. **School of Computing**: Department of Computer Science (HOD: Dr. Manohar N.)
2. **School of Arts, Humanities & Commerce**:
   - Department of Management and Commerce (HOD: Dr. Kittu R. S.)
   - Department of Visual Media and Communication (HOD: Dr. Ramya K. Prasad)
   - Department of Languages (HOD: Dr. Rekha Bhat)
3. **School of Physical Sciences**:
   - Department of Sciences (Principal & Head: Dr. G. Ravindranath)
   - Department of Mathematics (Head In-Charge: Dr. Soumik Das)
4. **School of Business**: Department of Business Administration (Dean: Dr. Shekar Babu)

### 4.2 Degree Programs (`02_academics/programs.csv`)
- **Undergraduate**: BCA, BCA (Data Science), BBA, B.Com, B.Sc. (Physics, Mathematics, Computer Science), B.Sc. (Visual Media), Int. MCA.
- **Postgraduate**: MCA, MCA (Artificial Intelligence), MBA, M.Sc. (Chemistry), Ph.D. Computing, Ph.D. Management.
