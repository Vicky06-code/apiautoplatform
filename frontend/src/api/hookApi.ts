import { ApiResponse, http } from './http';

export type HookScopeType = 'collection' | 'testcase';
export type HookType = 'pre' | 'post';
export type ScriptType = 'builtin' | 'javascript_placeholder' | 'python_placeholder';

export interface Hook {
  id: number;
  project_id: number;
  scope_type: HookScopeType;
  scope_id: number;
  hook_type: HookType;
  script_type: ScriptType;
  script_content: Record<string, unknown>;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface HookPayload {
  project_id: number;
  scope_type: HookScopeType;
  scope_id: number;
  hook_type: HookType;
  script_type: ScriptType;
  script_content: Record<string, unknown>;
  enabled: boolean;
}

export interface HookQuery {
  project_id?: number;
  scope_type?: HookScopeType;
  scope_id?: number;
  hook_type?: HookType;
  enabled?: boolean;
  page?: number;
  page_size?: number;
}

export interface HookListData {
  items: Hook[];
  total: number;
  page: number;
  page_size: number;
}

export interface HookLog {
  id?: number | null;
  report_id?: number | null;
  collection_id?: number | null;
  case_id?: number | null;
  hook_id?: number | null;
  hook_type: string;
  scope_type?: string | null;
  status: string;
  message?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
  duration: number;
  created_at?: string | null;
}

export function getHooks(params: HookQuery) {
  return http.get<unknown, ApiResponse<HookListData>>('/hooks', { params });
}

export function getHookById(id: number) {
  return http.get<unknown, ApiResponse<Hook>>(`/hooks/${id}`);
}

export function createHook(data: HookPayload) {
  return http.post<unknown, ApiResponse<Hook>>('/hooks', data);
}

export function updateHook(id: number, data: Partial<HookPayload>) {
  return http.put<unknown, ApiResponse<Hook>>(`/hooks/${id}`, data);
}

export function deleteHook(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/hooks/${id}`);
}
