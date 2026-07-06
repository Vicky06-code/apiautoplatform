import { ApiResponse, http } from './http';

export interface Schedule {
  id: number;
  project_id: number;
  collection_id: number;
  cron_expression: string;
  enabled: boolean;
  last_run_time?: string | null;
  next_run_time?: string | null;
  created_at: string;
  updated_at: string;
  collection_name?: string | null;
}

export interface SchedulePayload {
  project_id: number;
  collection_id: number;
  cron_expression: string;
  enabled: boolean;
}

export interface ScheduleQuery {
  project_id?: number;
  collection_id?: number;
  enabled?: boolean;
  page?: number;
  page_size?: number;
}

export interface ScheduleListData {
  items: Schedule[];
  total: number;
  page: number;
  page_size: number;
}

export interface RunPendingResult {
  enqueued_count: number;
  queue_ids: number[];
}

export function getSchedules(params: ScheduleQuery) {
  return http.get<unknown, ApiResponse<ScheduleListData>>('/schedules', { params });
}

export function createSchedule(data: SchedulePayload) {
  return http.post<unknown, ApiResponse<Schedule>>('/schedules', data);
}

export function updateSchedule(id: number, data: Partial<SchedulePayload>) {
  return http.put<unknown, ApiResponse<Schedule>>(`/schedules/${id}`, data);
}

export function deleteSchedule(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/schedules/${id}`);
}

export function runPendingSchedules() {
  return http.post<unknown, ApiResponse<RunPendingResult>>('/schedules/run-pending');
}
