import { DeleteOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
import { Button, Form, Input, Modal, Popconfirm, Select, Space, Switch, Table, Tag, message } from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';

import { Collection, getCollections } from '../api/collectionApi';
import {
  Hook,
  HookPayload,
  HookScopeType,
  HookType,
  ScriptType,
  createHook,
  deleteHook,
  getHooks,
  updateHook,
} from '../api/hookApi';
import { getProjects, Project } from '../api/projectApi';
import { getTestCases, TestCase } from '../api/testcaseApi';

interface HookFormValues extends Omit<HookPayload, 'script_content'> {
  script_content: string;
}

const builtinTemplates: Record<string, Record<string, unknown>> = {
  set_variable: { action: 'set_variable', key: 'token', value: 'abc123' },
  remove_variable: { action: 'remove_variable', key: 'token' },
  clear_runtime_variables: { action: 'clear_runtime_variables' },
  generate_uuid: { action: 'generate_uuid', target_variable: 'requestId' },
  generate_timestamp: { action: 'generate_timestamp', target_variable: 'timestamp' },
  log: { action: 'log', message: 'hook executed' },
};

export default function HookList() {
  const [form] = Form.useForm<HookFormValues>();
  const [hooks, setHooks] = useState<Hook[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [collections, setCollections] = useState<Collection[]>([]);
  const [cases, setCases] = useState<TestCase[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingHook, setEditingHook] = useState<Hook | null>(null);
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedScopeType, setSelectedScopeType] = useState<HookScopeType | undefined>();
  const [selectedHookType, setSelectedHookType] = useState<HookType | undefined>();
  const [filters, setFilters] = useState<{ project_id?: number; scope_type?: HookScopeType; hook_type?: HookType }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [projects],
  );
  const collectionNameMap = useMemo(
    () => collections.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [collections],
  );
  const caseNameMap = useMemo(
    () => cases.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [cases],
  );

  const watchedProjectId = Form.useWatch('project_id', form);
  const watchedScopeType = Form.useWatch('scope_type', form);

  const fetchSelectData = async () => {
    const [projectRes, collectionRes, caseRes] = await Promise.all([
      getProjects({ page: 1, page_size: 100 }),
      getCollections({ page: 1, page_size: 100 }),
      getTestCases({ page: 1, page_size: 100 }),
    ]);
    setProjects(projectRes.data.items);
    setCollections(collectionRes.data.items);
    setCases(caseRes.data.items);
  };

  const fetchHooks = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getHooks({ ...currentFilters, page, page_size: pageSize });
      setHooks(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSelectData().catch(() => message.error('Hook 依赖数据加载失败'));
  }, []);

  useEffect(() => {
    fetchHooks(1, pagination.pageSize, filters);
  }, [filters]);

  const scopeOptions = useMemo(() => {
    if (watchedScopeType === 'collection') {
      return collections
        .filter((item) => !watchedProjectId || item.project_id === watchedProjectId)
        .map((item) => ({ label: item.name, value: item.id }));
    }
    if (watchedScopeType === 'testcase') {
      return cases
        .filter((item) => !watchedProjectId || item.project_id === watchedProjectId)
        .map((item) => ({ label: item.name, value: item.id }));
    }
    return [];
  }, [cases, collections, watchedProjectId, watchedScopeType]);

  const openCreate = () => {
    setEditingHook(null);
    form.resetFields();
    form.setFieldsValue({
      hook_type: 'pre',
      script_type: 'builtin',
      enabled: true,
      script_content: JSON.stringify(builtinTemplates.set_variable, null, 2),
    });
    setModalOpen(true);
  };

  const openEdit = (record: Hook) => {
    setEditingHook(record);
    form.setFieldsValue({
      ...record,
      script_content: JSON.stringify(record.script_content || {}, null, 2),
    });
    setModalOpen(true);
  };

  const submitHook = async () => {
    const values = await form.validateFields();
    let scriptContent: Record<string, unknown>;
    try {
      const parsed = JSON.parse(values.script_content || '{}');
      if (!parsed || Array.isArray(parsed) || typeof parsed !== 'object') {
        throw new Error('script_content must be a JSON object');
      }
      scriptContent = parsed;
    } catch {
      message.error('Script Content 必须是合法 JSON 对象');
      return;
    }

    const payload: HookPayload = { ...values, script_content: scriptContent };
    setSubmitting(true);
    try {
      if (editingHook) {
        await updateHook(editingHook.id, payload);
        message.success('Hook 更新成功');
      } else {
        await createHook(payload);
        message.success('Hook 创建成功');
      }
      setModalOpen(false);
      fetchHooks();
    } finally {
      setSubmitting(false);
    }
  };

  const columns: ColumnsType<Hook> = [
    { title: 'Project', dataIndex: 'project_id', render: (id: number) => projectNameMap[id] || `Project ${id}` },
    {
      title: 'Scope',
      render: (_, record) =>
        record.scope_type === 'collection'
          ? `Collection: ${collectionNameMap[record.scope_id] || record.scope_id}`
          : `TestCase: ${caseNameMap[record.scope_id] || record.scope_id}`,
    },
    { title: 'Hook Type', dataIndex: 'hook_type', width: 120, render: (value: HookType) => <Tag color="blue">{value}</Tag> },
    { title: 'Script Type', dataIndex: 'script_type', width: 180 },
    { title: 'Action', dataIndex: 'script_content', render: (value) => String(value?.action || '-') },
    { title: 'Enabled', dataIndex: 'enabled', width: 100, render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '禁用'}</Tag> },
    {
      title: '操作',
      width: 170,
      render: (_, record) => (
        <Space>
          <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确认删除该 Hook？" onConfirm={async () => { await deleteHook(record.id); message.success('Hook 已删除'); fetchHooks(); }}>
            <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">Hook 管理</h1>
          <p className="page-subtitle">配置 Collection 和 TestCase 执行前后的安全 builtin 扩展动作。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>新建 Hook</Button>
      </div>

      <Space wrap>
        <Select allowClear showSearch optionFilterProp="label" placeholder="Project" style={{ width: 200 }} value={selectedProjectId} options={projects.map((item) => ({ label: item.name, value: item.id }))} onChange={setSelectedProjectId} />
        <Select allowClear placeholder="Scope Type" style={{ width: 160 }} value={selectedScopeType} options={[{ label: 'Collection', value: 'collection' }, { label: 'TestCase', value: 'testcase' }]} onChange={setSelectedScopeType} />
        <Select allowClear placeholder="Hook Type" style={{ width: 140 }} value={selectedHookType} options={[{ label: 'Pre', value: 'pre' }, { label: 'Post', value: 'post' }]} onChange={setSelectedHookType} />
        <Button icon={<SearchOutlined />} onClick={() => setFilters({ project_id: selectedProjectId, scope_type: selectedScopeType, hook_type: selectedHookType })}>搜索</Button>
        <Button onClick={() => { setSelectedProjectId(undefined); setSelectedScopeType(undefined); setSelectedHookType(undefined); setFilters({}); }}>重置</Button>
      </Space>

      <Table<Hook>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={hooks}
        pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }}
        onChange={(p: TablePaginationConfig) => fetchHooks(p.current || 1, p.pageSize || 10)}
      />

      <Modal title={editingHook ? '编辑 Hook' : '新建 Hook'} open={modalOpen} width={760} confirmLoading={submitting} onOk={submitHook} onCancel={() => setModalOpen(false)} destroyOnClose>
        <Form<HookFormValues> form={form} layout="vertical" preserve={false}>
          <Form.Item name="project_id" label="Project" rules={[{ required: true, message: '请选择 Project' }]}>
            <Select showSearch optionFilterProp="label" options={projects.map((item) => ({ label: item.name, value: item.id }))} onChange={() => form.setFieldValue('scope_id', undefined)} />
          </Form.Item>
          <Form.Item name="scope_type" label="Scope Type" rules={[{ required: true, message: '请选择 Scope Type' }]}>
            <Select options={[{ label: 'Collection', value: 'collection' }, { label: 'TestCase', value: 'testcase' }]} onChange={() => form.setFieldValue('scope_id', undefined)} />
          </Form.Item>
          <Form.Item name="scope_id" label="Scope" rules={[{ required: true, message: '请选择具体 Scope' }]}>
            <Select showSearch optionFilterProp="label" options={scopeOptions} />
          </Form.Item>
          <Form.Item name="hook_type" label="Hook Type" rules={[{ required: true, message: '请选择 Hook Type' }]}>
            <Select options={[{ label: 'Pre', value: 'pre' }, { label: 'Post', value: 'post' }]} />
          </Form.Item>
          <Form.Item name="script_type" label="Script Type" rules={[{ required: true, message: '请选择 Script Type' }]}>
            <Select
              options={[
                { label: 'Builtin', value: 'builtin' },
                { label: 'JavaScript Placeholder', value: 'javascript_placeholder' },
                { label: 'Python Placeholder', value: 'python_placeholder' },
              ]}
            />
          </Form.Item>
          <Form.Item label="Builtin Action Template">
            <Select
              allowClear
              placeholder="选择模板快速填充"
              options={Object.keys(builtinTemplates).map((key) => ({ label: key, value: key }))}
              onChange={(action) => action && form.setFieldValue('script_content', JSON.stringify(builtinTemplates[action], null, 2))}
            />
          </Form.Item>
          <Form.Item name="script_content" label="Script Content" rules={[{ required: true, message: '请输入 JSON 配置' }]}>
            <Input.TextArea rows={8} />
          </Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
