import { ApiResponse, http } from './http';
import { HttpMethod } from './endpointApi';

export type DebugBodyType = 'json' | 'form' | 'raw';

export interface DebugSendPayload {
  project_id?: number | null;
  method: HttpMethod;
  url: string;
  headers: Record<string, unknown>;
  query_params: Record<string, unknown>;
  body: Record<string, unknown> | string | null;
  body_type: DebugBodyType;
  timeout: number;
}

export interface DebugSendResult {
  success: boolean;
  status_code?: number | null;
  elapsed_time: number;
  headers: Record<string, string>;
  body: unknown;
  error?: string | null;
}

export function sendDebugRequest(data: DebugSendPayload) {
  return http.post<unknown, ApiResponse<DebugSendResult>>('/debug/send', data);
}
