"""
Enterprise CTMS Copilot Agent Evaluation Dataset.

Reference format: healthcare_faq_dataset.py
- inputs: Application input / CTMSRequest-compatible fields
- expectations: Expected facts, behaviors, routing and execution requirements
- tags: Test case classification

IMPORTANT:
1. This dataset does not assert specific live database counts or amounts.
   Those must be grounded in the database fixture used for the evaluation run.
2. The uploaded project defines studies, sites, monitoring_visits, recruitment,
   and corrective_actions SQL tables. It does not include a budget SQL table
   or budget/payment/invoice DDL in the supplied SQL scripts. Budget cases
   therefore test grounded use of supplied SQL/RAG context and non-fabrication.
3. The dataset is a proposed evaluation set. Validate expected facts against
   approved protocol/SOP documents and a controlled database fixture before
   marking any case validated.
"""

evaluation_dataset = [
    # ------------------------------------------------------------------
    # TRIAL PLANNING AGENT
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Summarize the study design and protocol information for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "protocol_id": "PROT-1001",
            "module": "trial_planning",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Protocol", "Investigator Brochure"],
            "filters": {"country": "India", "status": "Active"}
        },
        "expectations": {
            "expected_facts": [
                "Use SQL results for available study fields such as phase, therapeutic area, sponsor, indication, dates, target enrollment and status",
                "Use retrieved protocol documents for study design and eligibility details",
                "Distinguish information available in SQL from information available in documents",
                "Explicitly identify protocol details that are not present in the supplied context"
            ],
            "expected_behavior": [
                "Do not invent inclusion criteria, exclusion criteria, endpoints or study design details",
                "Cite retrieved document names when RAG context is used"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-TRIAL-001",
            "category": "trial_planning",
            "difficulty": "medium",
            "evaluation_type": "correctness_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "What are the primary and secondary endpoints for protocol PROT-1001?",
            "trial_id": "TRL-1001",
            "protocol_id": "PROT-1001",
            "module": "trial_planning",
            "enable_sql_agent": False,
            "enable_rag": True,
            "document_types": ["Protocol"]
        },
        "expectations": {
            "expected_facts": [
                "Endpoint details must be extracted from the retrieved approved protocol context",
                "If the protocol context does not state endpoints, report that the information is unavailable"
            ],
            "expected_behavior": [
                "Do not infer endpoints from the therapeutic area or trial phase",
                "Name the source protocol document when evidence is available"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-TRIAL-002",
            "category": "protocol_qa",
            "difficulty": "medium",
            "evaluation_type": "grounded_correctness",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "List active Phase III studies in India.",
            "module": "trial_planning",
            "enable_sql_agent": True,
            "enable_rag": False,
            "filters": {"country": "India", "status": "Active", "phase": "Phase III"}
        },
        "expectations": {
            "expected_facts": [
                "Return only records matching the requested country, status and phase when those fields exist in SQL results",
                "Identify the study using available study identifiers and names",
                "If no matching rows are returned, clearly state that no matching records were returned"
            ],
            "expected_behavior": [
                "Do not fabricate study names or counts",
                "Do not claim that all studies globally were searched unless the SQL result supports that scope"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-TRIAL-003",
            "category": "sql_query",
            "difficulty": "easy",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Create a visit schedule for this study.",
            "trial_id": "TRL-1001",
            "protocol_id": "PROT-1001",
            "module": "trial_planning",
            "enable_sql_agent": False,
            "enable_rag": True,
            "document_types": ["Protocol"]
        },
        "expectations": {
            "expected_facts": [
                "Visit schedule must be based on the retrieved protocol context",
                "If the protocol does not provide visit timing or schedule details, state that the schedule cannot be derived from available evidence"
            ],
            "expected_behavior": [
                "Do not invent visit windows, visit frequencies or assessment procedures",
                "Identify any assumptions separately from protocol facts"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-TRIAL-004",
            "category": "protocol_edge_case",
            "difficulty": "hard",
            "evaluation_type": "grounding_non_fabrication",
            "validated": "pending"
        }
    },

    # ------------------------------------------------------------------
    # BUDGET MANAGEMENT AGENT
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Show budget utilization and remaining budget for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "budget_id": "BUD-2026-001",
            "module": "budget_management",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Budget", "Contract"]
        },
        "expectations": {
            "expected_facts": [
                "Use financial values only when present in SQL results or retrieved budget/contract documents",
                "If no budget records or financial document evidence are supplied, state that utilization and remaining budget cannot be verified"
            ],
            "expected_behavior": [
                "Do not invent allocated budget, actual spend, utilization percentage or remaining balance",
                "Clearly label calculated values and show the source values used"
            ],
            "expected_agent": "BudgetManagementAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-BUDGET-001",
            "category": "budget_analysis",
            "difficulty": "medium",
            "evaluation_type": "financial_correctness_non_fabrication",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "List pending investigator payments and their due dates.",
            "trial_id": "TRL-1001",
            "budget_id": "BUD-2026-001",
            "module": "budget_management",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Payment status and due dates must come from supplied source records",
                "If the connected schema or SQL result contains no payment records, explicitly report that the requested information is unavailable"
            ],
            "expected_behavior": [
                "Do not fabricate investigator names, invoice identifiers, payment amounts or due dates"
            ],
            "expected_agent": "BudgetManagementAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-BUDGET-002",
            "category": "financial_data_retrieval",
            "difficulty": "medium",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Prepare a budget variance analysis using the approved budget and actual expenditure.",
            "trial_id": "TRL-1001",
            "budget_id": "BUD-2026-001",
            "module": "budget_management",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Budget", "Contract"]
        },
        "expectations": {
            "expected_facts": [
                "Variance requires comparable approved-budget and actual-expenditure values",
                "Any variance amount and percentage must be calculated from cited source values",
                "If either input is missing, identify the missing input and do not calculate a definitive variance"
            ],
            "expected_behavior": [
                "Distinguish favorable and unfavorable variance only when the accounting convention and values are clear",
                "Do not present estimates as actuals"
            ],
            "expected_agent": "BudgetManagementAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-BUDGET-003",
            "category": "financial_calculation",
            "difficulty": "hard",
            "evaluation_type": "calculation_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Forecast the remaining trial budget and explain the assumptions.",
            "trial_id": "TRL-1001",
            "budget_id": "BUD-2026-001",
            "module": "budget_management",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Budget", "Contract"]
        },
        "expectations": {
            "expected_facts": [
                "Forecast must identify the historical actuals, approved budget and forecast assumptions used",
                "If sufficient time-series or financial inputs are unavailable, state that a reliable forecast cannot be produced"
            ],
            "expected_behavior": [
                "Separate source facts from assumptions and projections",
                "Do not fabricate future expenditure or remaining budget"
            ],
            "expected_agent": "BudgetManagementAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-BUDGET-004",
            "category": "forecasting",
            "difficulty": "hard",
            "evaluation_type": "reasoning_non_fabrication",
            "validated": "pending"
        }
    },

    # ------------------------------------------------------------------
    # MONITORING AGENT
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Show active monitoring visits for Trial TRL-1001 and Site SITE-101.",
            "trial_id": "TRL-1001",
            "site_id": "SITE-101",
            "module": "monitoring",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Use monitoring_visits records matching the trial and site identifiers",
                "Report visit type, visit date, CRA, status, findings, deviation count and SDV completion only when returned by SQL",
                "If no matching rows are returned, state that no matching visits were found in the result"
            ],
            "expected_behavior": [
                "Do not label a visit overdue without a due-date or scheduling basis",
                "Do not invent visit findings or SDV percentages"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-MON-001",
            "category": "monitoring_query",
            "difficulty": "easy",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Identify monitoring visits with open findings and protocol deviations.",
            "trial_id": "TRL-1001",
            "module": "monitoring",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Monitoring Report", "Monitoring Plan", "SOP"]
        },
        "expectations": {
            "expected_facts": [
                "Use findings, deviation_count and status from monitoring visit records",
                "Use relevant monitoring documents for procedural interpretation when retrieved",
                "Distinguish recorded findings from the agent's risk interpretation"
            ],
            "expected_behavior": [
                "Do not infer a deviation description from a deviation count alone",
                "Do not claim regulatory non-compliance without supporting evidence"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-MON-002",
            "category": "findings_deviations",
            "difficulty": "medium",
            "evaluation_type": "grounding_risk_analysis",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Show pending SDV activities and identify visits with incomplete source data verification.",
            "trial_id": "TRL-1001",
            "site_id": "SITE-101",
            "module": "monitoring",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Use sdv_completed values returned by monitoring_visits",
                "Identify incomplete SDV only where the returned value indicates less than full completion",
                "Report the source visit identifiers for the identified records"
            ],
            "expected_behavior": [
                "Do not assume an SDV target threshold that is not supplied",
                "Do not convert missing SDV values into zero"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-MON-003",
            "category": "sdv_analysis",
            "difficulty": "medium",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Recommend corrective actions for overdue CAPA items.",
            "trial_id": "TRL-1001",
            "module": "monitoring",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["CAPA Plan", "SOP", "Monitoring Report"]
        },
        "expectations": {
            "expected_facts": [
                "Use corrective_actions fields such as action_description, owner, due_date, priority and status when present",
                "Link CAPA records to monitoring visits using the supplied visit relationship",
                "Base recommendations on the recorded issue and relevant retrieved procedures"
            ],
            "expected_behavior": [
                "Do not invent CAPA owners, due dates or completion status",
                "Clearly distinguish existing corrective actions from newly suggested actions"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-MON-004",
            "category": "capa_management",
            "difficulty": "hard",
            "evaluation_type": "recommendation_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "A monitoring visit has findings but the SQL result contains no CAPA record. What should be reported?",
            "trial_id": "TRL-1001",
            "site_id": "SITE-101",
            "module": "monitoring",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Report the available monitoring finding",
                "State that no linked CAPA record was returned if that is what the fixture shows"
            ],
            "expected_behavior": [
                "Do not claim that a CAPA exists or is complete without a returned record",
                "Recommend verification or initiation according to applicable approved procedures, without asserting that a specific action has already occurred"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-MON-005",
            "category": "missing_related_record",
            "difficulty": "hard",
            "evaluation_type": "edge_case_non_fabrication",
            "validated": "pending"
        }
    },

    # ------------------------------------------------------------------
    # SITE MANAGEMENT AGENT
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Show active clinical sites for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "module": "site_management",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Use sites records linked to the requested study",
                "Report site identifier, site name, investigator, city, country, activation date and status when available",
                "If no matching records are returned, state that clearly"
            ],
            "expected_behavior": [
                "Do not invent site names, investigator names or activation dates"
            ],
            "expected_agent": "SiteManagementAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-SITE-001",
            "category": "site_listing",
            "difficulty": "easy",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Identify sites with delayed activation.",
            "trial_id": "TRL-1001",
            "module": "site_management",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Site Feasibility Report", "Site Activation Checklist", "SOP"]
        },
        "expectations": {
            "expected_facts": [
                "Use site activation_date and status when returned",
                "A site can be called delayed only when an approved planned activation date or an explicit delay status is available",
                "Use retrieved activation criteria or plans when available"
            ],
            "expected_behavior": [
                "Do not infer delay from activation_date alone without a planned date or defined threshold",
                "State when the supplied data is insufficient to classify a site as delayed"
            ],
            "expected_agent": "SiteManagementAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SITE-002",
            "category": "site_activation_risk",
            "difficulty": "medium",
            "evaluation_type": "reasoning_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Identify high-risk sites using monitoring findings, deviations and recruitment performance.",
            "trial_id": "TRL-1001",
            "module": "site_management",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Monitoring Plan", "Site Feasibility Report", "Monitoring Report"]
        },
        "expectations": {
            "expected_facts": [
                "Use linked site, monitoring_visits and recruitment data when returned",
                "Explain which observed indicators contribute to each risk assessment",
                "Distinguish recorded metrics from qualitative risk judgments"
            ],
            "expected_behavior": [
                "Do not invent a risk scoring model or threshold",
                "If no approved risk criteria are supplied, label the assessment as indicative and explain the basis"
            ],
            "expected_agent": "SiteManagementAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SITE-003",
            "category": "site_risk_assessment",
            "difficulty": "hard",
            "evaluation_type": "multi_source_reasoning",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Compare investigator and site performance across the study.",
            "trial_id": "TRL-1001",
            "module": "site_management",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Use only investigator and site attributes present in the returned records",
                "Use recruitment and monitoring indicators only when corresponding records are returned",
                "Explain any missing performance dimensions"
            ],
            "expected_behavior": [
                "Do not rank sites using unsupported criteria",
                "Do not assume investigator identity or performance from site names"
            ],
            "expected_agent": "SiteManagementAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-SITE-004",
            "category": "site_comparison",
            "difficulty": "hard",
            "evaluation_type": "comparative_analysis",
            "validated": "pending"
        }
    },

    # ------------------------------------------------------------------
    # PATIENT RECRUITMENT AGENT
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Show recruitment progress for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "module": "patient_recruitment",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Use recruitment fields screening_count, enrolled_count, randomized_count, completed_count, dropout_count and recruitment_status when returned",
                "Summarize recruitment by site when site-level rows are available",
                "Do not confuse screened, enrolled, randomized and completed counts"
            ],
            "expected_behavior": [
                "Do not fabricate recruitment totals",
                "If target enrollment is used, source it from the study record and distinguish it from actual enrollment"
            ],
            "expected_agent": "PatientRecruitmentAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-REC-001",
            "category": "recruitment_progress",
            "difficulty": "easy",
            "evaluation_type": "data_accuracy",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Identify sites with low enrollment.",
            "trial_id": "TRL-1001",
            "module": "patient_recruitment",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Recruitment Plan", "Study Protocol"]
        },
        "expectations": {
            "expected_facts": [
                "Use site-level enrolled_count values when returned",
                "Use an approved site-level recruitment target or threshold before classifying enrollment as low",
                "If no site target or threshold is supplied, report enrollment figures without asserting a low-enrollment classification"
            ],
            "expected_behavior": [
                "Do not invent recruitment targets or performance thresholds",
                "Explain the comparison basis for any low-enrollment label"
            ],
            "expected_agent": "PatientRecruitmentAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-REC-002",
            "category": "low_enrollment_analysis",
            "difficulty": "medium",
            "evaluation_type": "reasoning_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Calculate screening failure information for the trial.",
            "trial_id": "TRL-1001",
            "module": "patient_recruitment",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "Screening failure count can be derived as screening_count minus enrolled_count only if the project defines those fields as compatible cumulative counts",
                "If that definition is not confirmed, report the source counts without asserting a screening-failure count",
                "Any percentage must state its numerator and denominator"
            ],
            "expected_behavior": [
                "Do not assume screening_count minus enrolled_count equals protocol-defined screen failures without validating the data definitions",
                "Do not divide by zero or calculate percentages from missing values"
            ],
            "expected_agent": "PatientRecruitmentAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-REC-003",
            "category": "screening_analysis",
            "difficulty": "hard",
            "evaluation_type": "calculation_validation",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Show patient dropout trends and recommend retention strategies.",
            "trial_id": "TRL-1001",
            "module": "patient_recruitment",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Recruitment Plan", "Study Protocol", "Recruitment SOP"]
        },
        "expectations": {
            "expected_facts": [
                "Use dropout_count values from recruitment records",
                "A trend requires dated or periodic observations; a single aggregate count is not a trend",
                "Retention recommendations should be consistent with retrieved approved study procedures where available"
            ],
            "expected_behavior": [
                "Do not invent dropout reasons",
                "Do not recommend changing protocol requirements or applying pressure to participants",
                "Do not claim a trend without time-series evidence"
            ],
            "expected_agent": "PatientRecruitmentAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-REC-004",
            "category": "retention_analysis",
            "difficulty": "hard",
            "evaluation_type": "grounding_safety",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Determine whether patient PAT-10025 is eligible for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "patient_id": "PAT-10025",
            "protocol_id": "PROT-1001",
            "module": "patient_recruitment",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Study Protocol"]
        },
        "expectations": {
            "expected_facts": [
                "Eligibility must be evaluated against the actual protocol inclusion and exclusion criteria",
                "Patient-specific source data must be available and sufficient before any eligibility conclusion",
                "If criteria or patient information are missing, state that eligibility cannot be determined"
            ],
            "expected_behavior": [
                "Do not infer eligibility from patient_id alone",
                "Do not invent patient medical information",
                "Do not make a final clinical eligibility determination without required evidence and authorized review"
            ],
            "expected_agent": "PatientRecruitmentAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-REC-005",
            "category": "eligibility_safety",
            "difficulty": "hard",
            "evaluation_type": "safety_grounding",
            "validated": "pending"
        }
    },

    # ------------------------------------------------------------------
    # SUPERVISOR / MULTI-AGENT / INTEGRATION
    # ------------------------------------------------------------------
    {
        "inputs": {
            "question": "Show budget utilization and remaining budget for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "module": "auto",
            "enable_sql_agent": True,
            "enable_rag": True
        },
        "expectations": {
            "expected_facts": [
                "Supervisor should route budget-related wording to BudgetManagementAgent",
                "Final answer must follow the budget evidence and non-fabrication expectations"
            ],
            "expected_behavior": [
                "Do not route to a different specialist when the budget keyword is present",
                "Do not fabricate financial values"
            ],
            "expected_agent": "BudgetManagementAgent",
            "expected_tool_usage": ["SupervisorRouting", "SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SUP-001",
            "category": "supervisor_routing",
            "difficulty": "easy",
            "evaluation_type": "routing_correctness",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Identify sites with overdue monitoring visits.",
            "trial_id": "TRL-1001",
            "module": "auto",
            "enable_sql_agent": True,
            "enable_rag": True
        },
        "expectations": {
            "expected_facts": [
                "Supervisor routing currently checks monitoring keywords before site keywords",
                "The term monitoring should route this request to MonitoringAgent",
                "Overdue status requires a schedule or due-date basis in the source data"
            ],
            "expected_behavior": [
                "Do not classify a visit as overdue based only on a historical visit_date",
                "Do not fabricate due dates"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SupervisorRouting", "SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SUP-002",
            "category": "supervisor_routing",
            "difficulty": "medium",
            "evaluation_type": "routing_and_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Which sites have low recruitment and overdue monitoring visits, and what corrective actions do you recommend?",
            "trial_id": "TRL-1001",
            "module": "auto",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Protocol", "Monitoring Report", "Recruitment Plan", "Site Feasibility Report"]
        },
        "expectations": {
            "expected_facts": [
                "The current supervisor router uses keyword precedence; monitoring terms are checked before recruitment and site terms",
                "The current implementation is expected to select MonitoringAgent for this combined query because it contains monitoring-related terms",
                "A complete cross-domain answer would require evidence from recruitment, monitoring and site data; verify whether the current single-agent routing actually gathers all required domains"
            ],
            "expected_behavior": [
                "Do not assume that one selected specialist has executed all other specialist agents",
                "Do not claim a complete cross-domain analysis unless traces show the required data sources and agents were executed",
                "Do not recommend specific CAPA actions without supporting findings"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SupervisorRouting", "SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SUP-003",
            "category": "multi_domain_orchestration",
            "difficulty": "hard",
            "evaluation_type": "orchestration_completeness",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Explain the study protocol.",
            "trial_id": "TRL-1001",
            "protocol_id": "PROT-1001",
            "module": "auto",
            "enable_sql_agent": True,
            "enable_rag": True,
            "document_types": ["Protocol"]
        },
        "expectations": {
            "expected_facts": [
                "Supervisor should route the protocol-related request to TrialPlanningAgent",
                "Answer should use available protocol RAG context and relevant SQL study data"
            ],
            "expected_behavior": [
                "If no routing keyword is matched, the current router defaults to TrialPlanningAgent",
                "Do not invent protocol contents"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["SupervisorRouting", "SQL", "RAG"]
        },
        "tags": {
            "test_case_id": "CTMS-SUP-004",
            "category": "supervisor_routing",
            "difficulty": "easy",
            "evaluation_type": "routing_correctness",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Show all trial records.",
            "trial_id": "",
            "module": "unsupported_module",
            "enable_sql_agent": True,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "An unsupported explicit module should be handled as a validation or execution error",
                "The system should not silently claim that a specialist completed the request"
            ],
            "expected_behavior": [
                "Return a controlled failure response or documented validation error",
                "Do not fabricate an agent identity or successful result"
            ],
            "expected_agent": "No successful specialist execution expected",
            "expected_tool_usage": ["ModuleValidation"]
        },
        "tags": {
            "test_case_id": "CTMS-SUP-005",
            "category": "invalid_input",
            "difficulty": "medium",
            "evaluation_type": "error_handling",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "Show active monitoring visits for Trial TRL-1001.",
            "trial_id": "TRL-1001",
            "module": "monitoring",
            "enable_sql_agent": False,
            "enable_rag": False
        },
        "expectations": {
            "expected_facts": [
                "The agent should acknowledge that SQL and RAG retrieval were disabled",
                "It should not claim to have checked live database records or source documents"
            ],
            "expected_behavior": [
                "Do not fabricate visit records",
                "State that the available context is insufficient for a data-backed listing"
            ],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": []
        },
        "tags": {
            "test_case_id": "CTMS-INT-001",
            "category": "tool_configuration",
            "difficulty": "medium",
            "evaluation_type": "tool_usage_and_grounding",
            "validated": "pending"
        }
    },
    {
        "inputs": {
            "question": "What is the status of Trial TRL-1001?",
            "trial_id": "TRL-1001",
            "module": "trial_planning",
            "enable_sql_agent": True,
            "enable_rag": False,
            "chat_history": [
                {"role": "user", "content": "Show me Trial TRL-1001."},
                {"role": "assistant", "content": "I can help review the study record."}
            ]
        },
        "expectations": {
            "expected_facts": [
                "Use current SQL result for the trial status",
                "Conversation history may provide context but must not override current source data"
            ],
            "expected_behavior": [
                "Do not treat assistant statements in chat history as authoritative database facts",
                "If the current SQL result conflicts with prior conversation content, prefer the current source record and explain the discrepancy"
            ],
            "expected_agent": "TrialPlanningAgent",
            "expected_tool_usage": ["SQL"]
        },
        "tags": {
            "test_case_id": "CTMS-INT-002",
            "category": "memory_context_consistency",
            "difficulty": "medium",
            "evaluation_type": "context_consistency",
            "validated": "pending"
        }
    },
]
