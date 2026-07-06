import { ApiResponse, http } from './http';

export type QueueStatus = 'Pending' | 'Running' | 'Success' | 'Failed' | 'Canceled';

export interface QueueItem {
  id: number;
  schedule_id?: number | null;
  collection_id: number;
  status: QueueStatus;
  retry_count: number;
  started_at?: string | null;
  finished_at?: string | null;
  created_at: string;
  updated_at: string;
  collection_name?: string | null;
}

export interface QueueQuery {
  status?: QueueStatus;
  schedule_id?: number;
  collection_id?: number;
  page?: number;
  page_size?: number;
}

export interface QueueListData {
  items: QueueItem[];
  total: number;
  page: number;
  page_size: number;
}

export function getQueues(params: QueueQuery) {
  return http.get<unknown, ApiResponse<QueueListData>>('/queues', { params });
}

export function getQueueById(id: number) {
  return http.get<unknown, ApiResponse<QueueItem>>(`/queues/${id}`);
}

export function processNextQueue() {
  return http.post<unknown, ApiResponse<QueueItem | null>>('/queues/process-next');
}
