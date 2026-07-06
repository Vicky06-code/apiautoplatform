import { ApiResponse, http } from './http';
import { HookLog } from './hookApi';
import { TestCaseExecutionResult } from './testcaseApi';

export interface CollectionCase {
  id?: number;
  collection_id?: number;
  case_id: number;
  execution_order: number;
  enabled: boolean;
}

export interface Collection {
  id: number;
  project_id: number;
  name: string;
  description?: string | null;
  enabled: boolean;
  cases: CollectionCase[];
  created_at: string;
  updated_at: string;
}

export interface CollectionPayload {
  project_id: number;
  name: string;
  description?: string | null;
  enabled: boolean;
  cases: CollectionCase[];
}

export interface CollectionListData {
  items: Collection[];
  total: number;
  page: number;
  page_size: number;
}

export interface CaseResult {
  case_id: number;
  case_name: string;
  status: string;
  elapsed_time: number;
  assertion_result: TestCaseExecutionResult;
  response_status?: number | null;
  error?: string | null;
}

export interface CollectionResult {
  report_id?: number | null;
  collection_name: string;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  duration: number;
  status: string;
  results: CaseResult[];
  context: Record<string, unknown>;
  hook_results: HookLog[];
}

export function getCollections(params: { project_id?: number; name?: string; page?: number; page_size?: number }) {
  return http.get<unknown, ApiResponse<CollectionListData>>('/collections', { params });
}

export function getCollectionById(id: number) {
  return http.get<unknown, ApiResponse<Collection>>(`/collections/${id}`);
}

export function createCollection(data: CollectionPayload) {
  return http.post<unknown, ApiResponse<Collection>>('/collections', data);
}

export function updateCollection(id: number, data: Partial<CollectionPayload>) {
  return http.put<unknown, ApiResponse<Collection>>(`/collections/${id}`, data);
}

export function deleteCollection(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/collections/${id}`);
}

export function runCollection(id: number, params: { environment_id?: number; continue_on_failure?: boolean }) {
  return http.post<unknown, ApiResponse<CollectionResult>>(`/collections/${id}/run`, null, { params });
}
