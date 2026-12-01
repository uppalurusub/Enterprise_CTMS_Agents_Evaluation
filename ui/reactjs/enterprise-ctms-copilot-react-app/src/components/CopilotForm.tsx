import { useState } from "react"; import { MODULES, QUESTIONS } from "../constants/modules"; import type { CTMSModule, CTMSRequest } from "../types/ctms";
const defaults:CTMSRequest={question:"Summarize the study design and inclusion criteria for Trial TRL-1001.",session_id:"SESSION-001",user_id:"CRA100",role:"CRA",trial_id:"TRL-1001",protocol_id:"PROT-1001",module:"trial_planning",enable_sql_agent:true,enable_rag:true,top_k:5,document_types:["Protocol","Investigator Brochure"],filters:{country:"India",status:"Active"},temperature:.2,max_tokens:1500,chat_history:[],metadata:{application:"Enterprise CTMS Copilot"}};
export function CopilotForm({onSubmit,loading}:{onSubmit:(v:CTMSRequest)=>void;loading:boolean}){const [form,setForm]=useState(defaults);
 const set=<K extends keyof CTMSRequest>(key:K,value:CTMSRequest[K])=>setForm(p=>({...p,[key]:value}));
 const moduleChange=(m:CTMSModule)=>setForm(p=>({...p,module:m,question:QUESTIONS[m][0]}));
 return <form className="card form" onSubmit={e=>{e.preventDefault();onSubmit(form)}}>
 <h2>CTMS Copilot Request</h2><div className="grid">
 <label>Module<select value={form.module} onChange={e=>moduleChange(e.target.value as CTMSModule)}>{MODULES.map(m=><option key={m.value} value={m.value}>{m.label}</option>)}</select></label>
 <label>Role<input value={form.role} onChange={e=>set("role",e.target.value)}/></label>
 <label>Session ID<input value={form.session_id} onChange={e=>set("session_id",e.target.value)}/></label>
 <label>User ID<input value={form.user_id} onChange={e=>set("user_id",e.target.value)}/></label>
 <label>Trial ID<input value={form.trial_id??""} onChange={e=>set("trial_id",e.target.value)}/></label>
 <label>Protocol ID<input value={form.protocol_id??""} onChange={e=>set("protocol_id",e.target.value)}/></label></div>
 <label>Example Question<select value={form.question} onChange={e=>set("question",e.target.value)}>{QUESTIONS[form.module].map(q=><option key={q}>{q}</option>)}</select></label>
 <label>Question<textarea rows={5} value={form.question} onChange={e=>set("question",e.target.value)}/></label>
 <div className="checks"><label><input type="checkbox" checked={form.enable_sql_agent} onChange={e=>set("enable_sql_agent",e.target.checked)}/> SQL Agent</label><label><input type="checkbox" checked={form.enable_rag} onChange={e=>set("enable_rag",e.target.checked)}/> RAG</label></div>
 <button disabled={loading}>{loading?"Processing...":"Ask CTMS Copilot"}</button></form>}