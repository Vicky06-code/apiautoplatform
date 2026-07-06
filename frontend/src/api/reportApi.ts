import { ApiResponse, http } from './http';
import { HookLog } from './hookApi';

export interface ReportAssertion {
  id: number;
  report_case_id: number;
  assertion_type: string;
  expression?: string | null;
  operator?: string | null;
  expected?: string | null;
  actual?: unknown;
  passed: boolean;
  message?: string | null;
  created_at: string;
}

export interface ReportCase {
  id: number;
  report_id: number;
  case_id?: number | null;
  case_name: string;
  status: string;
  elapsed_time: number;
  response_status?: number | null;
  response_headers?: Record<string, unknown> | null;
  response_body?: unknown;
  error_message?: string | null;
  created_at: string;
  assertions: ReportAssertion[];
}

export interface Report {
  id: number;
  project_id: number;
  collection_id?: number | null;
  environment_id?: number | null;
  name: string;
  status: string;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  skipped_cases: number;
  pass_rate: number;
  duration: number;
  started_at?: string | null;
  finished_at?: string | null;
  created_at: string;
  collection_name?: string | null;
  environment_name?: string | null;
  cases: ReportCase[];
  hook_logs: HookLog[];
}

export interface ReportQuery {
  project_id?: number;
  collection_id?: number;
  status?: string;
  started_at?: string;
  finished_at?: string;
  page?: number;
  page_size?: number;
}

export interface ReportListData {
  items: Report[];
  total: number;
  page: number;
  page_size: number;
}

export function getReports(params: ReportQuery) {
  return http.get<unknown, ApiResponse<ReportListData>>('/reports', { params });
}

export function getReportById(id: number) {
  return http.get<unknown, ApiResponse<Report>>(`/reports/${id}`);
}

export function deleteReport(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/reports/${id}`);
}
