import { ApiResponse, http } from './http';

export type AssertionType = 'status_code' | 'jsonpath' | 'contains' | 'response_time';
export type AssertionOperator = '==' | '!=' | '>' | '>=' | '<' | '<=' | 'exists' | 'not_exists' | 'contains';

export interface TestAssertion {
  id?: number;
  case_id?: number;
  type: AssertionType;
  operator: AssertionOperator;
  expression?: string | null;
  expected?: string | null;
  enabled: boolean;
}

export interface TestExtraction {
  id?: number;
  case_id?: number;
  name: string;
  json_path: string;
  variable_name: string;
  enabled: boolean;
}

export interface TestCase {
  id: number;
  project_id: number;
  endpoint_id: number;
  name: string;
  description?: string | null;
  headers: Record<string, unknown>;
  query_params: Record<string, unknown>;
  body: Record<string, unknown>;
  enabled: boolean;
  assertions: TestAssertion[];
  extractions: TestExtraction[];
  created_at: string;
  updated_at: string;
}

export interface TestCasePayload {
  project_id: number;
  endpoint_id: number;
  name: string;
  description?: string | null;
  headers: Record<string, unknown>;
  query_params: Record<string, unknown>;
  body: Record<string, unknown>;
  enabled: boolean;
  assertions: TestAssertion[];
  extractions: TestExtraction[];
}

export interface TestCaseQuery {
  project_id?: number;
  endpoint_id?: number;
  name?: string;
  page?: number;
  page_size?: number;
}

export interface TestCaseListData {
  items: TestCase[];
  total: number;
  page: number;
  page_size: number;
}

export interface AssertionExecutionResult {
  type: string;
  operator: string;
  expression?: string | null;
  expected?: string | null;
  actual: unknown;
  passed: boolean;
  message: string;
}

export interface TestCaseExecutionResult {
  status_code?: number | null;
  elapsed_time: number;
  response: {
    success: boolean;
    headers: Record<string, string>;
    body: unknown;
    error?: string | null;
  };
  assertions: AssertionExecutionResult[];
  total: number;
  passed_count: number;
  failed_count: number;
  passed: boolean;
  extracted_variables: Record<string, unknown>;
}

export function getTestCases(params: TestCaseQuery) {
  return http.get<unknown, ApiResponse<TestCaseListData>>('/testcases', { params });
}

export function getTestCaseById(id: number) {
  return http.get<unknown, ApiResponse<TestCase>>(`/testcases/${id}`);
}

export function createTestCase(data: TestCasePayload) {
  return http.post<unknown, ApiResponse<TestCase>>('/testcases', data);
}

export function updateTestCase(id: number, data: Partial<TestCasePayload>) {
  return http.put<unknown, ApiResponse<TestCase>>(`/testcases/${id}`, data);
}

export function deleteTestCase(id: number) {
  return http.delete<unknown, ApiResponse<null>>(`/testcases/${id}`);
}

export function executeTestCase(id: number, environment_id?: number) {
  return http.post<unknown, ApiResponse<TestCaseExecutionResult>>(`/testcases/${id}/execute`, null, {
    params: { environment_id },
  });
}
