import { EyeOutlined, PlayCircleOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
import {
  Button,
  Descriptions,
  Drawer,
  Form,
  Input,
  Modal,
  Popconfirm,
  Select,
  Space,
  Switch,
  Table,
  Tag,
  Typography,
  message,
} from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';

import { ApiEndpoint, getEndpoints } from '../api/endpointApi';
import { Environment, getEnvironments } from '../api/environmentApi';
import { getProjects, Project } from '../api/projectApi';
import {
  AssertionOperator,
  AssertionType,
  TestAssertion,
  TestCase,
  TestCaseExecutionResult,
  TestExtraction,
  TestCasePayload,
  createTestCase,
  deleteTestCase,
  executeTestCase,
  getTestCaseById,
  getTestCases,
  updateTestCase,
} from '../api/testcaseApi';

type TestCaseFormValues = Omit<TestCasePayload, 'headers' | 'query_params' | 'body'> & {
  headers: string;
  query_params: string;
  body: string;
};

const assertionTypeOptions: Array<{ label: string; value: AssertionType }> = [
  { label: 'StatusCode', value: 'status_code' },
  { label: 'JsonPath', value: 'jsonpath' },
  { label: 'Contains', value: 'contains' },
  { label: 'ResponseTime', value: 'response_time' },
];

const operatorOptions: Array<{ label: AssertionOperator; value: AssertionOperator }> = [
  { label: '==', value: '==' },
  { label: '!=', value: '!=' },
  { label: '>', value: '>' },
  { label: '>=', value: '>=' },
  { label: '<', value: '<' },
  { label: '<=', value: '<=' },
  { label: 'exists', value: 'exists' },
  { label: 'not_exists', value: 'not_exists' },
  { label: 'contains', value: 'contains' },
];

function formatTime(value?: string) {
  return value ? new Date(value).toLocaleString() : '-';
}

function stringifyJson(value?: Record<string, unknown> | null) {
  return JSON.stringify(value || {}, null, 2);
}

function parseJsonField(value: string | undefined, fieldName: string) {
  if (!value || !value.trim()) {
    return {};
  }

  try {
    const parsed = JSON.parse(value);
    if (parsed === null || Array.isArray(parsed) || typeof parsed !== 'object') {
      throw new Error('JSON must be an object');
    }
    return parsed as Record<string, unknown>;
  } catch {
    throw new Error(`${fieldName} 必须是合法 JSON 对象`);
  }
}

function formatUnknown(value: unknown) {
  if (typeof value === 'string') {
    return value;
  }
  return JSON.stringify(value, null, 2);
}

export default function CaseList() {
  const [form] = Form.useForm<TestCaseFormValues>();
  const [cases, setCases] = useState<TestCase[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [endpoints, setEndpoints] = useState<ApiEndpoint[]>([]);
  const [environments, setEnvironments] = useState<Environment[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [resultOpen, setResultOpen] = useState(false);
  const [editingCase, setEditingCase] = useState<TestCase | null>(null);
  const [detailCase, setDetailCase] = useState<TestCase | null>(null);
  const [executionResult, setExecutionResult] = useState<TestCaseExecutionResult | null>(null);
  const [keyword, setKeyword] = useState('');
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedEndpointId, setSelectedEndpointId] = useState<number | undefined>();
  const [selectedEnvironmentId, setSelectedEnvironmentId] = useState<number | undefined>();
  const [formProjectId, setFormProjectId] = useState<number | undefined>();
  const [filters, setFilters] = useState<{ project_id?: number; endpoint_id?: number; name?: string }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, project) => ({ ...map, [project.id]: project.name }), {}),
    [projects],
  );

  const endpointNameMap = useMemo(
    () => endpoints.reduce<Record<number, string>>((map, endpoint) => ({ ...map, [endpoint.id]: endpoint.name }), {}),
    [endpoints],
  );

  const loadSelectData = async () => {
    const [projectResponse, endpointResponse] = await Promise.all([
      getProjects({ page: 1, page_size: 100 }),
      getEndpoints({ page: 1, page_size: 100 }),
    ]);
    setProjects(projectResponse.data.items);
    setEndpoints(endpointResponse.data.items);
    const environmentResponse = await getEnvironments({ page: 1, page_size: 100 });
    setEnvironments(environmentResponse.data.items);
  };

  const fetchCases = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getTestCases({ ...currentFilters, page, page_size: pageSize });
      setCases(response.data.items);
      setPagination({
        current: response.data.page,
        pageSize: response.data.page_size,
        total: response.data.total,
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSelectData().catch(() => message.error('项目或接口下拉数据加载失败'));
  }, []);

  useEffect(() => {
    fetchCases(1, pagination.pageSize, filters);
  }, [filters]);

  const filteredEndpoints = useMemo(() => {
    const projectId = formProjectId || selectedProjectId;
    return projectId ? endpoints.filter((endpoint) => endpoint.project_id === projectId) : endpoints;
  }, [endpoints, formProjectId, selectedProjectId]);

  const applyFilters = () => {
    setFilters({
      project_id: selectedProjectId,
      endpoint_id: selectedEndpointId,
      name: keyword.trim() || undefined,
    });
  };

  const resetFilters = () => {
    setKeyword('');
    setSelectedProjectId(undefined);
    setSelectedEndpointId(undefined);
    setFilters({});
  };

  const openCreateModal = () => {
    setEditingCase(null);
    setFormProjectId(undefined);
    form.resetFields();
    form.setFieldsValue({
      enabled: true,
      headers: '{}',
      query_params: '{}',
      body: '{}',
      assertions: [{ type: 'status_code', operator: '==', expression: '', expected: '200', enabled: true }],
      extractions: [],
    });
    setModalOpen(true);
  };

  const openEditModal = (record: TestCase) => {
    setEditingCase(record);
    setFormProjectId(record.project_id);
    form.setFieldsValue({
      project_id: record.project_id,
      endpoint_id: record.endpoint_id,
      name: record.name,
      description: record.description || '',
      headers: stringifyJson(record.headers),
      query_params: stringifyJson(record.query_params),
      body: stringifyJson(record.body),
      enabled: record.enabled,
      assertions: record.assertions.map((assertion) => ({
        ...assertion,
        expression: assertion.expression || '',
        expected: assertion.expected || '',
      })),
      extractions: (record.extractions || []).map((extraction) => ({
        ...extraction,
        name: extraction.name || '',
        json_path: extraction.json_path || '',
        variable_name: extraction.variable_name || '',
      })),
    });
    setModalOpen(true);
  };

  const buildPayload = (values: TestCaseFormValues): TestCasePayload => ({
    project_id: values.project_id,
    endpoint_id: values.endpoint_id,
    name: values.name,
    description: values.description || null,
    headers: parseJsonField(values.headers, 'Headers'),
    query_params: parseJsonField(values.query_params, 'Query Params'),
    body: parseJsonField(values.body, 'Body'),
    enabled: values.enabled,
    assertions: (values.assertions || []).map((assertion) => ({
      type: assertion.type,
      operator: assertion.operator,
      expression: assertion.expression || null,
      expected: assertion.expected || null,
      enabled: assertion.enabled,
    })),
    extractions: (values.extractions || []).map((extraction) => ({
      name: extraction.name,
      json_path: extraction.json_path,
      variable_name: extraction.variable_name,
      enabled: extraction.enabled,
    })),
  });

  const handleSubmit = async () => {
    const values = await form.validateFields();
    let payload: TestCasePayload;

    try {
      payload = buildPayload(values);
    } catch (error) {
      message.error(error instanceof Error ? error.message : 'JSON 字段校验失败');
      return;
    }

    setSubmitting(true);
    try {
      if (editingCase) {
        await updateTestCase(editingCase.id, payload);
        message.success('测试用例更新成功');
      } else {
        await createTestCase(payload);
        message.success('测试用例创建成功');
      }
      setModalOpen(false);
      await fetchCases();
    } catch {
      message.error(editingCase ? '测试用例更新失败' : '测试用例创建失败');
    } finally {
      setSubmitting(false);
    }
  };

  const openDetail = async (record: TestCase) => {
    const response = await getTestCaseById(record.id);
    setDetailCase(response.data);
    setDetailOpen(true);
  };

  const handleDelete = async (record: TestCase) => {
    setLoading(true);
    try {
      await deleteTestCase(record.id);
      message.success('测试用例删除成功');
      await fetchCases(cases.length === 1 && pagination.current > 1 ? pagination.current - 1 : pagination.current);
    } catch {
      message.error('测试用例删除失败');
    } finally {
      setLoading(false);
    }
  };

  const handleExecute = async (record: TestCase) => {
    setExecuting(true);
    try {
      const response = await executeTestCase(record.id, selectedEnvironmentId);
      setExecutionResult(response.data);
      setResultOpen(true);
      message.success(response.data.passed ? '测试用例执行通过' : '测试用例执行失败');
    } catch {
      message.error('测试用例执行失败');
    } finally {
      setExecuting(false);
    }
  };

  const columns: ColumnsType<TestCase> = [
    {
      title: '用例名称',
      dataIndex: 'name',
      ellipsis: true,
    },
    {
      title: '项目',
      dataIndex: 'project_id',
      width: 160,
      render: (projectId: number) => projectNameMap[projectId] || `项目 ${projectId}`,
    },
    {
      title: '接口',
      dataIndex: 'endpoint_id',
      width: 180,
      render: (endpointId: number) => endpointNameMap[endpointId] || `接口 ${endpointId}`,
    },
    {
      title: '断言数',
      dataIndex: 'assertions',
      width: 100,
      render: (assertions: TestAssertion[]) => assertions?.length || 0,
    },
    {
      title: '提取数',
      dataIndex: 'extractions',
      width: 100,
      render: (extractions: TestExtraction[]) => extractions?.length || 0,
    },
    {
      title: '状态',
      dataIndex: 'enabled',
      width: 90,
      render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '禁用'}</Tag>,
    },
    {
      title: '操作',
      fixed: 'right',
      width: 280,
      render: (_, record) => (
        <Space>
          <Button type="link" icon={<PlayCircleOutlined />} loading={executing} onClick={() => handleExecute(record)}>
            执行
          </Button>
          <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record)}>
            查看
          </Button>
          <Button type="link" onClick={() => openEditModal(record)}>
            编辑
          </Button>
          <Popconfirm
            title="确认删除该测试用例？"
            okText="删除"
            cancelText="取消"
            okButtonProps={{ danger: true }}
            onConfirm={() => handleDelete(record)}
          >
            <Button type="link" danger>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">CaseList 用例管理</h1>
          <p className="page-subtitle">维护接口测试数据、断言规则，并执行单个测试用例。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreateModal}>
          新建用例
        </Button>
      </div>

      <Space wrap>
        <Select
          allowClear
          showSearch
          placeholder="筛选项目"
          optionFilterProp="label"
          style={{ width: 200 }}
          value={selectedProjectId}
          options={projects.map((project) => ({ label: project.name, value: project.id }))}
          onChange={(value) => {
            setSelectedProjectId(value);
            setSelectedEndpointId(undefined);
          }}
        />
        <Select
          allowClear
          showSearch
          placeholder="筛选接口"
          optionFilterProp="label"
          style={{ width: 220 }}
          value={selectedEndpointId}
          options={endpoints
            .filter((endpoint) => !selectedProjectId || endpoint.project_id === selectedProjectId)
            .map((endpoint) => ({ label: endpoint.name, value: endpoint.id }))}
          onChange={setSelectedEndpointId}
        />
        <Input
          allowClear
          placeholder="用例名称搜索"
          style={{ width: 220 }}
          value={keyword}
          onChange={(event) => setKeyword(event.target.value)}
          onPressEnter={applyFilters}
        />
        <Button icon={<SearchOutlined />} onClick={applyFilters}>
          搜索
        </Button>
        <Button onClick={resetFilters}>重置</Button>
        <Select
          allowClear
          showSearch
          placeholder="执行环境"
          optionFilterProp="label"
          style={{ width: 220 }}
          value={selectedEnvironmentId}
          options={environments.map((environment) => ({ label: environment.name, value: environment.id }))}
          onChange={setSelectedEnvironmentId}
        />
      </Space>

      <Table<TestCase>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={cases}
        scroll={{ x: 1100 }}
        pagination={{
          current: pagination.current,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showSizeChanger: true,
          showTotal: (total) => `共 ${total} 条`,
        }}
        onChange={(tablePagination: TablePaginationConfig) =>
          fetchCases(tablePagination.current || 1, tablePagination.pageSize || 10)
        }
      />

      <Modal
        title={editingCase ? '编辑测试用例' : '新建测试用例'}
        open={modalOpen}
        width={860}
        confirmLoading={submitting}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        destroyOnClose
      >
        <Form<TestCaseFormValues> form={form} layout="vertical" preserve={false}>
          <Space style={{ width: '100%' }} align="start">
            <Form.Item name="project_id" label="所属项目" style={{ width: 260 }} rules={[{ required: true }]}>
              <Select
                showSearch
                optionFilterProp="label"
                options={projects.map((project) => ({ label: project.name, value: project.id }))}
                onChange={(value) => {
                  setFormProjectId(value);
                  form.setFieldValue('endpoint_id', undefined);
                }}
              />
            </Form.Item>
            <Form.Item name="endpoint_id" label="所属接口" style={{ width: 300 }} rules={[{ required: true }]}>
              <Select
                showSearch
                optionFilterProp="label"
                options={filteredEndpoints.map((endpoint) => ({ label: endpoint.name, value: endpoint.id }))}
              />
            </Form.Item>
            <Form.Item name="enabled" label="启用" valuePropName="checked">
              <Switch />
            </Form.Item>
          </Space>
          <Form.Item name="name" label="用例名称" rules={[{ required: true, message: '请输入用例名称' }]}>
            <Input placeholder="请输入用例名称" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="headers" label="Headers JSON">
            <Input.TextArea rows={4} />
          </Form.Item>
          <Form.Item name="query_params" label="Query Params JSON">
            <Input.TextArea rows={4} />
          </Form.Item>
          <Form.Item name="body" label="Body JSON">
            <Input.TextArea rows={5} />
          </Form.Item>

          <Typography.Title level={5}>Assertions</Typography.Title>
          <Form.List name="assertions">
            {(fields, { add, remove }) => (
              <Space direction="vertical" style={{ width: '100%' }}>
                {fields.map((field) => (
                  <Space key={field.key} align="start" wrap>
                    <Form.Item name={[field.name, 'type']} rules={[{ required: true }]}>
                      <Select style={{ width: 150 }} options={assertionTypeOptions} />
                    </Form.Item>
                    <Form.Item name={[field.name, 'expression']}>
                      <Input style={{ width: 180 }} placeholder="$.code / response" />
                    </Form.Item>
                    <Form.Item name={[field.name, 'operator']} rules={[{ required: true }]}>
                      <Select style={{ width: 120 }} options={operatorOptions} />
                    </Form.Item>
                    <Form.Item name={[field.name, 'expected']}>
                      <Input style={{ width: 180 }} placeholder="200 / success" />
                    </Form.Item>
                    <Form.Item name={[field.name, 'enabled']} valuePropName="checked">
                      <Switch />
                    </Form.Item>
                    <Button danger onClick={() => remove(field.name)}>
                      删除
                    </Button>
                  </Space>
                ))}
                <Button onClick={() => add({ type: 'status_code', operator: '==', expected: '200', enabled: true })}>
                  新增断言
                </Button>
              </Space>
            )}
          </Form.List>

          <Typography.Title level={5}>Extractions</Typography.Title>
          <Form.List name="extractions">
            {(fields, { add, remove }) => (
              <Space direction="vertical" style={{ width: '100%' }}>
                {fields.map((field) => (
                  <Space key={field.key} align="start" wrap>
                    <Form.Item name={[field.name, 'name']} rules={[{ required: true, message: '请输入提取名称' }]}>
                      <Input style={{ width: 160 }} placeholder="提取 token" />
                    </Form.Item>
                    <Form.Item name={[field.name, 'json_path']} rules={[{ required: true, message: '请输入 JSONPath' }]}>
                      <Input style={{ width: 180 }} placeholder="$.data.token" />
                    </Form.Item>
                    <Form.Item name={[field.name, 'variable_name']} rules={[{ required: true, message: '请输入变量名' }]}>
                      <Input style={{ width: 160 }} placeholder="token" />
                    </Form.Item>
                    <Form.Item name={[field.name, 'enabled']} valuePropName="checked">
                      <Switch />
                    </Form.Item>
                    <Button danger onClick={() => remove(field.name)}>
                      删除
                    </Button>
                  </Space>
                ))}
                <Button onClick={() => add({ name: '提取 token', json_path: '$.data.token', variable_name: 'token', enabled: true })}>
                  新增 Extraction
                </Button>
              </Space>
            )}
          </Form.List>
        </Form>
      </Modal>

      <Drawer title="测试用例详情" open={detailOpen} width={680} onClose={() => setDetailOpen(false)}>
        {detailCase && (
          <Descriptions column={1} bordered size="middle">
            <Descriptions.Item label="用例名称">{detailCase.name}</Descriptions.Item>
            <Descriptions.Item label="项目">{projectNameMap[detailCase.project_id]}</Descriptions.Item>
            <Descriptions.Item label="接口">{endpointNameMap[detailCase.endpoint_id]}</Descriptions.Item>
            <Descriptions.Item label="描述">{detailCase.description || '-'}</Descriptions.Item>
            <Descriptions.Item label="Headers">{stringifyJson(detailCase.headers)}</Descriptions.Item>
            <Descriptions.Item label="Query Params">{stringifyJson(detailCase.query_params)}</Descriptions.Item>
            <Descriptions.Item label="Body">{stringifyJson(detailCase.body)}</Descriptions.Item>
            <Descriptions.Item label="断言">
              <pre>{JSON.stringify(detailCase.assertions, null, 2)}</pre>
            </Descriptions.Item>
            <Descriptions.Item label="参数提取">
              <pre>{JSON.stringify(detailCase.extractions, null, 2)}</pre>
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">{formatTime(detailCase.created_at)}</Descriptions.Item>
            <Descriptions.Item label="更新时间">{formatTime(detailCase.updated_at)}</Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>

      <Drawer title="执行结果" open={resultOpen} width={760} onClose={() => setResultOpen(false)}>
        {executionResult && (
          <Space direction="vertical" style={{ width: '100%' }} size="middle">
            <Space wrap>
              <Tag color={executionResult.passed ? 'green' : 'red'}>
                Overall {executionResult.passed ? 'PASS' : 'FAIL'}
              </Tag>
              <Tag>Status {executionResult.status_code ?? 'N/A'}</Tag>
              <Tag>{executionResult.elapsed_time} ms</Tag>
              <Tag>Total {executionResult.total}</Tag>
              <Tag color="green">Passed {executionResult.passed_count}</Tag>
              <Tag color="red">Failed {executionResult.failed_count}</Tag>
            </Space>
            <Table
              rowKey={(_, index) => String(index)}
              pagination={false}
              dataSource={executionResult.assertions}
              columns={[
                { title: '类型', dataIndex: 'type' },
                { title: '表达式', dataIndex: 'expression', render: (value) => value || '-' },
                { title: '操作符', dataIndex: 'operator' },
                { title: '期望值', dataIndex: 'expected', render: (value) => value || '-' },
                { title: '实际值', dataIndex: 'actual', render: formatUnknown },
                {
                  title: '结果',
                  dataIndex: 'passed',
                  render: (passed: boolean) => <Tag color={passed ? 'green' : 'red'}>{passed ? 'PASS' : 'FAIL'}</Tag>,
                },
              ]}
            />
            <Typography.Title level={5}>Response Headers</Typography.Title>
            <Input.TextArea rows={6} value={stringifyJson(executionResult.response.headers)} readOnly />
            <Typography.Title level={5}>Response Body</Typography.Title>
            <Input.TextArea rows={12} value={formatUnknown(executionResult.response.body)} readOnly />
            <Typography.Title level={5}>Extracted Variables</Typography.Title>
            <Input.TextArea rows={6} value={formatUnknown(executionResult.extracted_variables)} readOnly />
          </Space>
        )}
      </Drawer>
    </div>
  );
}
