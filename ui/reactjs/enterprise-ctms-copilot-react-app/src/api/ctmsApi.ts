import { httpClient } from "./httpClient"; import type { CTMSRequest, CTMSResponse } from "../types/ctms";
export async function askCTMSCopilot(payload:CTMSRequest):Promise<CTMSResponse>{
 const {data}=await httpClient.post<CTMSResponse>("/api/v1/ctms/copilot", payload); return data;
}