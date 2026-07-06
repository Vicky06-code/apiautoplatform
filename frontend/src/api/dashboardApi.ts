import { ApiResponse, http } from './http';

export interface LatestRun {
  report_id: number;
  collection_name?: string | null;
  status: string;
  pass_rate: number;
  duration: number;
  created_at: string;
}

export interface DashboardSummary {
  project_count: number;
  endpoint_count: number;
  testcase_count: number;
  collection_count: number;
  report_count: number;
  today_run_count: number;
  today_failed_count: number;
  pending_queue_count: number;
  running_queue_count: number;
  latest_pass_rate: number;
  latest_runs: LatestRun[];
}

export function getDashboardSummary() {
  return http.get<unknown, ApiResponse<DashboardSummary>>('/dashboard/summary');
}
