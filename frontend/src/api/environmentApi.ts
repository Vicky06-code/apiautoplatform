import { ApiResponse, http } from './http';

export interface Environment {
  id: number;
  project_id: number;
  name: string;
  base_url: string;
  description?: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface EnvironmentPayload {
  project_id: number;
  name: string;
  base_url: string;
  description?: string | null;
  enabled: boolean;
}

export interface EnvironmentListData {
  items: Environment[];
  total: number;
  page: number;
  page_size: number;
}

export interface EnvironmentVariable {
  id: number;
  environment_id: number;
  key: string;
  value?: string | null;
  description?: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface EnvironmentVariablePayload {
  environment_id: number;
  key: string;
  value?: string | null;
  description?: string | null;
  enabled: boolean;
}

export interface EnvironmentVariableListData {
  items: EnvironmentVariable[];
  total: number;
  page: number;
  page_size: number;
}

export function getEnvironments(params: { project_id?: number; name?: string; page?: number; page_size?: number }) {
  return http.get<unknown, ApiResponse<EnvironmentListData>>('/environments', { params });
}

export function createEnvironment(data: EnvironmentPayload) {
  return http.post<unknown, ApiResponse<Environment>>('/environments', data);
}

export function updateEnvironment(id: number, data: Partial<EnvironmentPayload>) {
  return http.put<unknown, ApiResponse<Environment>>(`/environments/${id}`, data);
}

export function deleteEnvironment(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/environments/${id}`);
}

export function getEnvironmentVariables(params: { environment_id?: number; key?: string; page?: number; page_size?: number }) {
  return http.get<unknown, ApiResponse<EnvironmentVariableListData>>('/environment-variables', { params });
}

export function createEnvironmentVariable(data: EnvironmentVariablePayload) {
  return http.post<unknown, ApiResponse<EnvironmentVariable>>('/environment-variables', data);
}

export function updateEnvironmentVariable(id: number, data: Partial<EnvironmentVariablePayload>) {
  return http.put<unknown, ApiResponse<EnvironmentVariable>>(`/environment-variables/${id}`, data);
}

export function deleteEnvironmentVariable(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/environment-variables/${id}`);
}
