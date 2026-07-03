import { ApiResponse, http } from './http';

export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
export type EndpointStatus = 'active' | 'disabled';

export interface ApiEndpoint {
  id: number;
  project_id: number;
  module?: string | null;
  name: string;
  method: HttpMethod;
  path: string;
  url?: string | null;
  headers: Record<string, unknown>;
  query_params: Record<string, unknown>;
  body: Record<string, unknown>;
  content_type: string;
  description?: string | null;
  status: EndpointStatus;
  created_at: string;
  updated_at: string;
}

export interface EndpointPayload {
  project_id: number;
  module?: string | null;
  name: string;
  method: HttpMethod;
  path: string;
  url?: string | null;
  headers: Record<string, unknown>;
  query_params: Record<string, unknown>;
  body: Record<string, unknown>;
  content_type: string;
  description?: string | null;
  status: EndpointStatus;
}

export interface EndpointQuery {
  project_id?: number;
  name?: string;
  method?: HttpMethod;
  module?: string;
  page?: number;
  page_size?: number;
}

export interface EndpointListData {
  items: ApiEndpoint[];
  total: number;
  page: number;
  page_size: number;
}

export function getEndpoints(params: EndpointQuery) {
  return http.get<unknown, ApiResponse<EndpointListData>>('/endpoints', { params });
}

export function getEndpointById(id: number) {
  return http.get<unknown, ApiResponse<ApiEndpoint>>(`/endpoints/${id}`);
}

export function createEndpoint(data: EndpointPayload) {
  return http.post<unknown, ApiResponse<ApiEndpoint>>('/endpoints', data);
}

export function updateEndpoint(id: number, data: Partial<EndpointPayload>) {
  return http.put<unknown, ApiResponse<ApiEndpoint>>(`/endpoints/${id}`, data);
}

export function deleteEndpoint(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/endpoints/${id}`);
}
