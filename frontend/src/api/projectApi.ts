import { http, ApiResponse } from './http';

export type ProjectStatus = 'active' | 'archived';

export interface Project {
  id: number;
  name: string;
  description?: string | null;
  owner?: string | null;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
}

export interface ProjectPayload {
  name: string;
  description?: string | null;
  owner?: string | null;
  status: ProjectStatus;
}

export interface ProjectQuery {
  name?: string;
  page?: number;
  page_size?: number;
}

export interface ProjectListData {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
}

export function getProjects(params: ProjectQuery) {
  return http.get<unknown, ApiResponse<ProjectListData>>('/projects', { params });
}

export function getProjectById(id: number) {
  return http.get<unknown, ApiResponse<Project>>(`/projects/${id}`);
}

export function createProject(data: ProjectPayload) {
  return http.post<unknown, ApiResponse<Project>>('/projects', data);
}

export function updateProject(id: number, data: Partial<ProjectPayload>) {
  return http.put<unknown, ApiResponse<Project>>(`/projects/${id}`, data);
}

export function deleteProject(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/projects/${id}`);
}
