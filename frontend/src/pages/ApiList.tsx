import { BugOutlined, EyeOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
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
  Table,
  Tag,
  Typography,
  message,
} from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import {
  ApiEndpoint,
  EndpointPayload,
  EndpointStatus,
  HttpMethod,
  createEndpoint,
  deleteEndpoint,
  getEndpointById,
  getEndpoints,
  updateEndpoint,
} from '../api/endpointApi';
import { getProjects, Project } from '../api/projectApi';

type EndpointFormValues = Omit<EndpointPayload, 'headers' | 'query_params' | 'body'> & {
  headers: string;
  query_params: string;
  body: string;
};

const methodOptions: Array<{ label: HttpMethod; value: HttpMethod }> = [
  { label: 'GET', value: 'GET' },
  { label: 'POST', value: 'POST' },
  { label: 'PUT', value: 'PUT' },
  { label: 'DELETE', value: 'DELETE' },
  { label: 'PATCH', value: 'PATCH' },
];

const statusOptions: Array<{ label: string; value: EndpointStatus }> = [
  { label: '启用', value: 'active' },
  { label: '禁用', value: 'disabled' },
];

const methodColors: Record<HttpMethod, string> = {
  GET: 'blue',
  POST: 'green',
  PUT: 'orange',
  DELETE: 'red',
  PATCH: 'purple',
};

const statusText: Record<EndpointStatus, string> = {
  active: '启用',
  disabled: '禁用',
};

function formatTime(value?: string) {
  if (!value) {
    return '-';
  }
  return new Date(value).toLocaleString();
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

export default function ApiList() {
  const navigate = useNavigate();
  const [form] = Form.useForm<EndpointFormValues>();
  const [endpoints, setEndpoints] = useState<ApiEndpoint[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingEndpoint, setEditingEndpoint] = useState<ApiEndpoint | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailEndpoint, setDetailEndpoint] = useState<ApiEndpoint | null>(null);
  const [keyword, setKeyword] = useState('');
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedMethod, setSelectedMethod] = useState<HttpMethod | undefined>();
  const [moduleKeyword, setModuleKeyword] = useState('');
  const [filters, setFilters] = useState<{
    project_id?: number;
    name?: string;
    method?: HttpMethod;
    module?: string;
  }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(() => {
    return projects.reduce<Record<number, string>>((map, project) => {
      map[project.id] = project.name;
      return map;
    }, {});
  }, [projects]);

  const fetchProjects = async () => {
    const response = await getProjects({ page: 1, page_size: 100 });
    setProjects(response.data.items);
  };

  const fetchEndpoints = async (
    page = pagination.current,
    pageSize = pagination.pageSize,
    currentFilters = filters,
  ) => {
    setLoading(true);
    try {
      const response = await getEndpoints({
        ...currentFilters,
        page,
        page_size: pageSize,
      });
      setEndpoints(response.data.items);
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
    fetchProjects().catch(() => message.error('项目下拉数据加载失败'));
  }, []);

  useEffect(() => {
    fetchEndpoints(1, pagination.pageSize, filters);
  }, [filters]);

  const applyFilters = () => {
    setFilters({
      project_id: selectedProjectId,
      name: keyword.trim() || undefined,
      method: selectedMethod,
      module: moduleKeyword.trim() || undefined,
    });
  };

  const resetFilters = () => {
    setKeyword('');
    setSelectedProjectId(undefined);
    setSelectedMethod(undefined);
    setModuleKeyword('');
    setFilters({});
  };

  const openCreateModal = () => {
    setEditingEndpoint(null);
    form.resetFields();
    form.setFieldsValue({
      method: 'GET',
      status: 'active',
      content_type: 'application/json',
      headers: '{}',
      query_params: '{}',
      body: '{}',
    });
    setModalOpen(true);
  };

  const openEditModal = (endpoint: ApiEndpoint) => {
    setEditingEndpoint(endpoint);
    form.setFieldsValue({
      project_id: endpoint.project_id,
      module: endpoint.module || '',
      name: endpoint.name,
      method: endpoint.method,
      path: endpoint.path,
      url: endpoint.url || '',
      headers: stringifyJson(endpoint.headers),
      query_params: stringifyJson(endpoint.query_params),
      body: stringifyJson(endpoint.body),
      content_type: endpoint.content_type || 'application/json',
      description: endpoint.description || '',
      status: endpoint.status,
    });
    setModalOpen(true);
  };

  const buildPayload = (values: EndpointFormValues): EndpointPayload => {
    return {
      project_id: values.project_id,
      module: values.module || null,
      name: values.name,
      method: values.method,
      path: values.path,
      url: values.url || null,
      headers: parseJsonField(values.headers, 'Headers'),
      query_params: parseJsonField(values.query_params, 'Query Params'),
      body: parseJsonField(values.body, 'Body'),
      content_type: values.content_type || 'application/json',
      description: values.description || null,
      status: values.status,
    };
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    let payload: EndpointPayload;

    try {
      payload = buildPayload(values);
    } catch (error) {
      message.error(error instanceof Error ? error.message : 'JSON 字段校验失败');
      return;
    }

    setSubmitting(true);
    try {
      if (editingEndpoint) {
        await updateEndpoint(editingEndpoint.id, payload);
        message.success('接口更新成功');
      } else {
        await createEndpoint(payload);
        message.success('接口创建成功');
      }
      setModalOpen(false);
      await fetchEndpoints();
    } catch {
      message.error(editingEndpoint ? '接口更新失败' : '接口创建失败');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (endpoint: ApiEndpoint) => {
    setLoading(true);
    try {
      await deleteEndpoint(endpoint.id);
      message.success('接口删除成功');
      const nextPage =
        endpoints.length === 1 && pagination.current > 1 ? pagination.current - 1 : pagination.current;
      await fetchEndpoints(nextPage, pagination.pageSize);
    } catch {
      message.error('接口删除失败');
    } finally {
      setLoading(false);
    }
  };

  const openDetail = async (endpoint: ApiEndpoint) => {
    setDetailOpen(true);
    setDetailEndpoint(null);
    setDetailLoading(true);
    try {
      const response = await getEndpointById(endpoint.id);
      setDetailEndpoint(response.data);
    } catch {
      message.error('接口详情加载失败');
    } finally {
      setDetailLoading(false);
    }
  };

  const openDebug = (endpoint: ApiEndpoint) => {
    navigate('/apis/debug', { state: { endpoint } });
  };

  const handleTableChange = (tablePagination: TablePaginationConfig) => {
    fetchEndpoints(tablePagination.current || 1, tablePagination.pageSize || 10);
  };

  const columns = useMemo<ColumnsType<ApiEndpoint>>(
    () => [
      {
        title: '所属项目',
        dataIndex: 'project_id',
        key: 'project_id',
        width: 160,
        render: (projectId: number) => projectNameMap[projectId] || `项目 ${projectId}`,
      },
      {
        title: '模块',
        dataIndex: 'module',
        key: 'module',
        width: 130,
        render: (value?: string | null) => value || '-',
      },
      {
        title: '接口名称',
        dataIndex: 'name',
        key: 'name',
        ellipsis: true,
      },
      {
        title: 'Method',
        dataIndex: 'method',
        key: 'method',
        width: 100,
        render: (method: HttpMethod) => <Tag color={methodColors[method]}>{method}</Tag>,
      },
      {
        title: 'Path',
        dataIndex: 'path',
        key: 'path',
        ellipsis: true,
      },
      {
        title: '状态',
        dataIndex: 'status',
        key: 'status',
        width: 90,
        render: (status: EndpointStatus) => (
          <Tag color={status === 'active' ? 'green' : 'default'}>{statusText[status]}</Tag>
        ),
      },
      {
        title: '操作',
        key: 'actions',
        fixed: 'right',
        width: 280,
        render: (_, record) => (
          <Space>
            <Button type="link" icon={<BugOutlined />} onClick={() => openDebug(record)}>
              调试
            </Button>
            <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record)}>
              详情
            </Button>
            <Button type="link" onClick={() => openEditModal(record)}>
              编辑
            </Button>
            <Popconfirm
              title="确认删除该接口？"
              description="删除后无法恢复。"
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
    ],
    [projectNameMap, endpoints, pagination],
  );

  const renderJsonBlock = (value?: Record<string, unknown> | null) => (
    <Typography.Paragraph style={{ marginBottom: 0, whiteSpace: 'pre-wrap' }}>
      {stringifyJson(value)}
    </Typography.Paragraph>
  );

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">ApiList 接口管理</h1>
          <p className="page-subtitle">维护项目下的接口、请求参数和调试前置数据。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreateModal}>
          新建接口
        </Button>
      </div>

      <Space wrap>
        <Select
          allowClear
          showSearch
          placeholder="筛选项目"
          optionFilterProp="label"
          style={{ width: 220 }}
          value={selectedProjectId}
          options={projects.map((project) => ({ label: project.name, value: project.id }))}
          onChange={setSelectedProjectId}
        />
        <Input
          allowClear
          placeholder="接口名称搜索"
          style={{ width: 220 }}
          value={keyword}
          onChange={(event) => setKeyword(event.target.value)}
          onPressEnter={applyFilters}
        />
        <Select
          allowClear
          placeholder="Method"
          style={{ width: 140 }}
          value={selectedMethod}
          options={methodOptions}
          onChange={setSelectedMethod}
        />
        <Input
          allowClear
          placeholder="模块"
          style={{ width: 180 }}
          value={moduleKeyword}
          onChange={(event) => setModuleKeyword(event.target.value)}
          onPressEnter={applyFilters}
        />
        <Button icon={<SearchOutlined />} onClick={applyFilters}>
          搜索
        </Button>
        <Button onClick={resetFilters}>重置</Button>
      </Space>

      <Table<ApiEndpoint>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={endpoints}
        scroll={{ x: 1100 }}
        pagination={{
          current: pagination.current,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showSizeChanger: true,
          showTotal: (total) => `共 ${total} 条`,
        }}
        onChange={handleTableChange}
      />

      <Modal
        title={editingEndpoint ? '编辑接口' : '新建接口'}
        open={modalOpen}
        width={760}
        confirmLoading={submitting}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        destroyOnClose
      >
        <Form<EndpointFormValues> form={form} layout="vertical" preserve={false}>
          <Form.Item name="project_id" label="所属项目" rules={[{ required: true, message: '请选择所属项目' }]}>
            <Select
              showSearch
              placeholder="请选择所属项目"
              optionFilterProp="label"
              options={projects.map((project) => ({ label: project.name, value: project.id }))}
            />
          </Form.Item>
          <Space style={{ width: '100%' }} align="start">
            <Form.Item name="module" label="模块" style={{ width: 220 }}>
              <Input placeholder="例如 用户模块" />
            </Form.Item>
            <Form.Item
              name="method"
              label="请求方法"
              style={{ width: 160 }}
              rules={[{ required: true, message: '请选择请求方法' }]}
            >
              <Select options={methodOptions} />
            </Form.Item>
            <Form.Item
              name="status"
              label="状态"
              style={{ width: 160 }}
              rules={[{ required: true, message: '请选择状态' }]}
            >
              <Select options={statusOptions} />
            </Form.Item>
          </Space>
          <Form.Item
            name="name"
            label="接口名称"
            rules={[
              { required: true, message: '请输入接口名称' },
              { max: 100, message: '接口名称不能超过 100 个字符' },
            ]}
          >
            <Input placeholder="请输入接口名称" />
          </Form.Item>
          <Form.Item
            name="path"
            label="接口路径"
            rules={[
              { required: true, message: '请输入接口路径' },
              { max: 255, message: '接口路径不能超过 255 个字符' },
            ]}
          >
            <Input placeholder="/api/users" />
          </Form.Item>
          <Form.Item name="url" label="完整地址" rules={[{ max: 500, message: '完整地址不能超过 500 个字符' }]}>
            <Input placeholder="https://example.com/api/users" />
          </Form.Item>
          <Form.Item
            name="content_type"
            label="Content-Type"
            rules={[{ required: true, message: '请输入 Content-Type' }]}
          >
            <Input placeholder="application/json" />
          </Form.Item>
          <Form.Item name="headers" label="Headers JSON">
            <Input.TextArea rows={4} placeholder='{"Authorization":"Bearer token"}' />
          </Form.Item>
          <Form.Item name="query_params" label="Query Params JSON">
            <Input.TextArea rows={4} placeholder='{"page":1}' />
          </Form.Item>
          <Form.Item name="body" label="Body JSON">
            <Input.TextArea rows={5} placeholder='{"name":"Vicky"}' />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} maxLength={1000} showCount />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title="接口详情"
        open={detailOpen}
        width={680}
        loading={detailLoading}
        onClose={() => setDetailOpen(false)}
      >
        {detailEndpoint && (
          <Descriptions column={1} bordered size="middle">
            <Descriptions.Item label="所属项目">
              {projectNameMap[detailEndpoint.project_id] || `项目 ${detailEndpoint.project_id}`}
            </Descriptions.Item>
            <Descriptions.Item label="模块">{detailEndpoint.module || '-'}</Descriptions.Item>
            <Descriptions.Item label="接口名称">{detailEndpoint.name}</Descriptions.Item>
            <Descriptions.Item label="请求方法">
              <Tag color={methodColors[detailEndpoint.method]}>{detailEndpoint.method}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="路径">{detailEndpoint.path}</Descriptions.Item>
            <Descriptions.Item label="URL">{detailEndpoint.url || '-'}</Descriptions.Item>
            <Descriptions.Item label="Content-Type">{detailEndpoint.content_type}</Descriptions.Item>
            <Descriptions.Item label="Headers">{renderJsonBlock(detailEndpoint.headers)}</Descriptions.Item>
            <Descriptions.Item label="Query Params">{renderJsonBlock(detailEndpoint.query_params)}</Descriptions.Item>
            <Descriptions.Item label="Body">{renderJsonBlock(detailEndpoint.body)}</Descriptions.Item>
            <Descriptions.Item label="描述">{detailEndpoint.description || '-'}</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={detailEndpoint.status === 'active' ? 'green' : 'default'}>
                {statusText[detailEndpoint.status]}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">{formatTime(detailEndpoint.created_at)}</Descriptions.Item>
            <Descriptions.Item label="更新时间">{formatTime(detailEndpoint.updated_at)}</Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>
    </div>
  );
}
