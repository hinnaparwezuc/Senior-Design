
# ReFrame — CEAS Co-op Reflection System

**University of Cincinnati | College of Engineering and Applied Science**  
**CS 5001 — Senior Design | Fall 2026**

## Table of Contents

1. [Team Names and Project Abstract](#1-team-names-and-project-abstract)
2. [Project Description](#2-project-description)
3. [User Stories and Design Diagrams](#3-user-stories-and-design-diagrams)
4. [Project Tasks and Timeline](#4-project-tasks-and-timeline)
5. [ABET Concerns Essay](#5-abet-concerns-essay)
6. [PPT Slideshow](#6-ppt-slideshow)
7. [Self-Assessment Essays](#7-self-assessment-essays)
8. [Professional Biographies](#8-professional-biographies)
9. [Budget](#9-budget)
10. [Appendix](#10-appendix)

---

## 1. Team Names and Project Abstract

### Team Members

- Hinna Parwez
- Aradana Nair
- Maria Malik
- Priyanshi Kulshreshtha
- Mbathio Lo

### Faculty Advisors

- Dr. David Reeping
- Dr. Cedrick Kwuimy

### Project Abstract

ReFrame is a web application designed to enhance experiential learning through structured co-op reflections. The system supports rotation-specific reflection prompts, student submissions, and authorized advisor reviews to improve professional development while prioritizing accessibility, security, and student privacy.

---

## 2. Project Description

ReFrame is being developed to support the University of Cincinnati College of Engineering and Applied Science (CEAS) co-op reflection process.

The proposed system allows students to document accomplishments, challenges, and professional development goals following their co-op rotations. Assigned advisors can review submitted reflections and summaries to support meaningful advising conversations.

### Project Objectives

- Provide a structured reflection process for students completing co-op rotations.
- Support rotation-specific reflection prompts.
- Allow students to review and submit their responses.
- Enable authorized advisors to access student reflections.
- Support separate supervisor evaluations as a planned feature.
- Protect student information through authentication, authorization, and secure data handling.
- Improve usability and accessibility across supported browsers and devices.

### Supporting Documentation

- [Project Description](Documentation/Project-Description.md)
- [Project Constraints](Documentation/Project-Constraints.md)

---

## 3. User Stories and Design Diagrams


### Backend Design and Advisor Review

The backend design has undergone an iterative review process
incorporating faculty advisor feedback and findings from
student interviews.

- [Backend Design V1 - Advisor Feedback](Backend_Design/ReFrame%20Backend%20Design%20with%20Advisor%20Comments.pdf)
- [Backend Design V2 - Proposed Revision](Backend_Design/ReFrame%20Backend%20Design%20V2.pdf)

#### Design Revision Status

Version 2 incorporates revisions addressing faculty advisor
feedback, including:

- A literature-informed reflective move framework.
- Adaptive AI-assisted follow-up questions without grading
  or student performance ratings.
- Further decomposition of the reflection service.
- Reduced dependency on external university records.
- Revised interfaces between backend components.
- Student access to previous reflection responses.
- Low-engagement and bypass detection mechanisms.
- IDP-aligned goal setting.
- Human assistance and non-AI fallback options.

Version 2 is pending faculty advisor review and team
reconciliation. External integrations remain subject to
university IT confirmation.


### User Stories

The user stories document stakeholder needs, expected system interactions, and functional expectations for ReFrame.

- [User Stories](Documentation/User_Stories.md)

### Design Diagrams

The following diagrams document the system architecture and detailed component designs.

| Diagram | Document |
|---|---|
| D0 - High-Level Design | [View D0 Diagram](Design_Diagrams/D0_High_Level_Design.pdf) |
| D1 - Detailed Design | [View D1 Diagram](Design_Diagrams/D1_Detailed_Design.pdf) |
| D2 - Detailed Design | [View D2 Diagram](Design_Diagrams/D2_Detailed_Design.pdf) |

### System Components

| Component ID | Component | Purpose |
|---|---|---|
| C1 | Web Front End | Provides user interfaces for students, advisors, and supervisors. |
| C2 | Access Control Service | Manages authorization and controlled access to student records. |
| C3 | Reflection Service | Validates and processes student reflection submissions. |
| C4 | Prompt Configuration Store | Maintains rotation-specific reflection prompts. |
| C5 | Summary Generator | Generates extractive summaries of student reflections. |
| C6 | Supervisor Evaluation Service | Supports supervisor evaluation submission and management. |
| C7 | Reflection Database | Stores reflection records and related information. |

The system is designed to integrate with university sign-in and student-record services, subject to technical and institutional approval.

### Design Conventions

<!-- To be completed -->

### Requirements and Technical Documentation

| Document | Description |
|---|---|
| [Requirements Document](Documentation/Requirements_Document.md) | Functional and non-functional requirements, including requirement IDs. |
| [Technical Specification](Documentation/Technical_Specification.md) | System architecture, component interfaces, and technical design decisions. |
| [Test Plan](Documentation/Test_Plan.md) | Verification and validation strategy, test cases, acceptance criteria, and testing responsibilities. |

### Verification and Validation

ReFrame uses a planned multi-layer testing approach to verify that the system satisfies documented requirements and addresses stakeholder needs.

| Testing Layer | Focus |
|---|---|
| Unit Testing | Individual functions, validation rules, and access decisions. |
| Integration Testing | Communication between application components and services. |
| System Testing | Complete student, advisor, and supervisor workflows. |
| Acceptance Testing | Stakeholder review and usability evaluation. |
| Non-Functional Testing | Performance, reliability, security, and browser compatibility. |

Security, access control, and data integrity are prioritized because the application handles student educational information.

Test execution and evaluation results will be documented during the implementation phase of CS 5002.

### Requirements Traceability Matrix

The following matrix maps the project requirements to their corresponding design elements and planned test cases. Test execution and final design reconciliation will occur during Senior Design II.

| Requirement ID | Design Element | Test Case ID |
|---|---|---|
| REQ-01 | C3/C4 – Rotation-specific prompt configuration (I6) | TC-A9-001 |
| REQ-02 | C1/C3 – Required-response validation (I3) | TC-A9-002 |
| REQ-03 | C3/C7 – Reflection submission and duplicate prevention (I9, Algorithm 2) | TC-A9-003 |
| REQ-04 | C3/E2 – Student-supplied rotation fallback (I7) | TC-A9-004 |
| REQ-05 | C3/E2 – Enrollment eligibility and data-use acknowledgment (I3, I7) | TC-A9-005 |
| REQ-06 | C5/C2 – Summary generation and authorized access (I11) | TC-A9-006 |
| REQ-07 | C6/C7/E2 – Supervisor evaluation and assignment validation (I12, I13) | TC-A9-007 |
| REQ-08 | C2/C7 – Authorized reflection access (Algorithm 1) | TC-A9-008 |
| REQ-09 | C2 – Uniform access-denied responses | TC-A9-009 |
| REQ-10 | C6/C7 – Supervisor isolation and restricted permissions | TC-A9-010 |
| REQ-11 | C1/C2 – Advisor student roster | TC-A9-011 |
| REQ-12 | C4/C7 – Prompt version retention (I6) | TC-A9-012 |
| REQ-13 | Logging glue – Access event logging | TC-A9-013 |
| REQ-14 | C1 – Browser draft recovery using sessionStorage | TC-A9-014 |
| NFR-01 | C1–C7/E2 – System performance and response time | TC-A9-015 |
| NFR-02 | C1 – Browser compatibility | TC-A9-016 |
| NFR-03 | C7 – Atomic database transactions (Algorithm 2) | TC-A9-017 |
| NFR-04 | C2/C3/C6 and logging glue – Privacy of reflection content | TC-A9-018 |
| NFR-05 | C7 and hosting infrastructure – Backup and recovery | TC-A9-019 |
| NFR-06 | C1 – Student and advisor usability | TC-A9-020 |
| NFR-07 | E1 and authentication glue – Token and transport security | TC-A9-021 |
| CON-01 | C3/C5 – Consistent reflection processing | TC-A9-022 |
| CON-02 | C5 – Exclusion of sentiment-based grading | TC-A9-023 |
| CON-03 | C1/C3 – Data-use disclosure and acknowledgment | TC-A9-024 |
| CON-04 | C5 – Human oversight and exclusion of automated scoring | TC-A9-025 |
| CON-05 | C3/C5 – Writing-style fairness | TC-A9-026 |
| CON-06 | C2/C7/E1 and logging glue – Student data protection | TC-A9-027 |
| CON-07 | C2 – Role-based access restrictions (Algorithm 1) | TC-A9-028 |
| CON-08 | C7 and hosting infrastructure – Approved data storage | TC-A9-029 |
| CON-09 | C2 – Restrictions on secondary research use | TC-A9-030 |

---

## 4. Project Tasks and Timeline

The project task list documents development activities, assigned responsibilities, milestones, and the project timeline.

- [Project Tasks and Timeline](Documentation/Tasklist.md)

---

## 5. ABET Concerns Essay

<!-- Final ABET Concerns Essay to be added. -->

### Supporting Documentation

- [Ethics Statement](Documentation/Ethics_Statement.md)

---

## 6. PPT Slideshow

<!-- Final PowerPoint slideshow to be added. -->

### Supporting Documentation

- [Presentation Run Sheet](Presentation/Run_Sheet.md)
- [Advisor Feedback](Presentation/Advisor_Feedback.md)

---

## 7. Self-Assessment Essays

Submitted via Canvas individually under Assignment 14.

---

## 8. Professional Biographies

The following professional biographies document the academic backgrounds, technical experiences, and professional interests of each team member.

- [Hinna Parwez](Professional%20Biography/Hinna%20Parwez.md)
- [Aradana Nair](Professional%20Biography/Aradana_Nair_Proessional_Bio.md)
- [Maria Malik](Professional%20Biography/Maria%20Malik.md)
- [Priyanshi Kulshreshtha](Professional%20Biography/Priyanshi-Biography.md)
- [Mbathio Lo](Professional%20Biography/Mbathio%27s%20Biography.md)

---

## 9. Budget

### Project Expenses

No project-related expenses have been incurred to date.

| Resource | Estimated Cost | Status |
|---|---:|---|
| Bearcats GPT API | $0.00 anticipated | Faculty configuration pending |
| AI model usage | $0.00 anticipated | 15 million tokens per week |
| Hosting and database | TBD | Pending infrastructure decisions |

**Total Expenses to Date: $0.00**

### Donated Equipment and Resources

No donated physical equipment or materials have been received.

Following the December 1, 2026 meeting with Thomas Scherz,
Dr. Reeping, and Dr. Kwuimy, the following university-provided
resources have been identified:

- Access to Bearcats GPT API and supported AI models.
- Weekly allocation of 15 million tokens.
- Faculty-managed API project and credentials.
- AI model and token usage management through UC Digital
  Technology Solutions (DTS).

These resources reduce anticipated development and operational
expenses by eliminating the current need for external AI API
subscriptions.

### Budget Considerations

Direct API expenses are not currently anticipated, pending
confirmation of applicable costs. Additional expenses may
arise from hosting, database infrastructure, or usage beyond
the allocated token budget.

---

## 10. Appendix

### A. References

<!-- Project references to be added. -->

### B. Project Repositories

| Repository | Description |
|---|---|
| [Main Repository](./) | Central repository containing project documentation and design materials. |
| [Frontend Directory](frontend/) | Frontend application development. |
| [Backend Directory](backend/) | Backend application development. |

<!-- Additional repository links to be added, if applicable. -->

### C. Meeting Notes

<!-- Meeting records to be added. -->

### D. Advisor Feedback

- [Advisor Feedback](Presentation/Advisor_Feedback.md)

### E. Individual Design Notebooks

Each team member maintains an individual design notebook documenting weekly contributions, design decisions, hours worked, project challenges, and supporting evidence.

| Team Member | Design Notebook | Total Hours |
|---|---|---:|
| Hinna Parwez | [Design Notebook](./notebooks/Hinna_Parwez_Individual_Design_Notebook.md) | 59.5 |
| Aradana Nair | [Design Notebook](./notebooks/Aradana_Nair_Indivitual_Design.md) | 55 |
| Maria Malik | [Design Notebook](./notebooks/Maria_Malik_Individual_Design_Notebook.md) | 55.75 |
| Priyanshi Kulshreshtha | [Design Notebook](./notebooks/Priyanshi_IndividualDesignNotebook.md) | 58.5 |
| Mbathio Lo | [Design Notebook](./notebooks/Mbathio_lo_notebook.md) | 52.5 |
| **Total Team Hours** | | **281.25** |

### F. Evidence of Individual Contributions

Supporting evidence of individual project contributions is documented within each team member's design notebook. Each notebook includes weekly work completed, design decisions, hours worked, challenges, and relevant supporting evidence.

Each team member is required to document a minimum of 45 hours of project effort during the semester.

All individual design notebooks and associated evidence are available in the [Individual Design Notebooks](./notebooks/) folder.

### G. Licensing and Third-Party Notices

- [MIT License](LICENSE.md)
- [Third-Party Notices](NOTICE.md)

---

**Project:** ReFrame — CEAS Co-op Reflection System

**Institution:** University of Cincinnati

**Course:** Senior Design — CS 5001 / CS 5002
