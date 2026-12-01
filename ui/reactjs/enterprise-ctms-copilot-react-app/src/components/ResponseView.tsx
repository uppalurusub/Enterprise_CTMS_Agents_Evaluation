import type { CTMSResponse } from "../types/ctms";
const Section=({title,children}:{title:string;children:React.ReactNode})=><section className="section"><h3>{title}</h3>{children}</section>;
export function ResponseView({data}:{data:CTMSResponse}){return <div className="card response">
 <div className="status"><span className="badge">{data.status}</span><strong>{data.agent}</strong><span>{data.module}</span></div>
 <Section title="Copilot Answer"><div className="answer">{data.answer}</div></Section>
 <div className="metrics"><div><b>SQL</b><span>{data.sql_execution.executed?"Executed":"Skipped"}</span><small>{data.sql_execution.rows_returned} rows</small></div><div><b>RAG</b><span>{data.rag_execution.executed?"Executed":"Skipped"}</span><small>{data.rag_execution.retrieved_chunks} chunks</small></div><div><b>Agent</b><span>{data.agent_execution.status}</span><small>{data.agent_execution.execution_time.toFixed(2)} sec</small></div></div>
 {data.sql_execution.query&&<Section title="SQL Query"><pre>{data.sql_execution.query}</pre></Section>}
 {data.sql_execution.data.length>0&&<Section title="SQL Data"><pre>{JSON.stringify(data.sql_execution.data,null,2)}</pre></Section>}
 {data.rag_execution.sources.length>0&&<Section title="RAG Sources"><pre>{JSON.stringify(data.rag_execution.sources,null,2)}</pre></Section>}
 <Section title="Execution Metadata"><pre>{JSON.stringify({timestamp:data.timestamp,...data.metadata},null,2)}</pre></Section>
 </div>}