export type CTMSModule = "trial_planning"|"budget_management"|"monitoring"|"site_management"|"patient_recruitment"|"auto";

export interface ChatHistoryItem { role: string; content: string; }
export interface CTMSRequest {
  question:string; session_id:string; user_id:string; role:string;
  trial_id?:string; protocol_id?:string; budget_id?:string; site_id?:string;
  monitoring_visit_id?:string; patient_id?:string; module:CTMSModule;
  enable_sql_agent:boolean; enable_rag:boolean; top_k:number;
  document_types:string[]; filters:Record<string,string>; temperature:number;
  max_tokens:number; chat_history:ChatHistoryItem[]; metadata:Record<string,unknown>;
}
export interface SQLExecution { executed:boolean; query:string; rows_returned:number; data:Record<string,unknown>[]; }
export interface RAGExecution { executed:boolean; retrieved_chunks:number; top_k:number; sources:unknown[]; }
export interface AgentExecution { agent_name:string; module:string; execution_time:number; status:string; }
export interface CTMSResponse {
 status:string; message:string; answer:string; module:string; agent:string;
 sql_execution:SQLExecution; rag_execution:RAGExecution; agent_execution:AgentExecution;
 recommendations:unknown[]; follow_up_questions:unknown[]; charts:unknown[]; tables:unknown[];
 metadata:Record<string,unknown>; timestamp:string;
}