import type { CTMSModule } from "../types/ctms";
export const MODULES:{value:CTMSModule;label:string}[]=[
{value:"trial_planning",label:"Trial Planning"},{value:"budget_management",label:"Budget Management"},
{value:"monitoring",label:"Monitoring"},{value:"site_management",label:"Site Management"},
{value:"patient_recruitment",label:"Patient Recruitment"},{value:"auto",label:"Auto / Supervisor"}];
export const QUESTIONS:Record<CTMSModule,string[]>={
trial_planning:["Summarize the study design and inclusion criteria for Trial TRL-1001.","Create a Phase III oncology study design.","Explain the primary and secondary endpoints."],
budget_management:["Show budget utilization and remaining budget for Trial TRL-1001.","List pending investigator payments.","Generate budget variance analysis."],
monitoring:["Show active monitoring visits for Trial TRL-1001.","Show overdue monitoring visits.","Generate CAPA recommendations."],
site_management:["Identify high-risk clinical sites with overdue monitoring visits.","Show active clinical sites.","Generate site performance report."],
patient_recruitment:["Show recruitment progress and identify sites with low enrollment.","List screening failures.","Generate recruitment forecast."],
auto:["Which sites have low recruitment and overdue monitoring visits, and what corrective actions do you recommend?"]};