import { PlusOutlined, SearchOutlined } from '@ant-design/icons';
import { Button, Drawer, Form, Input, Modal, Popconfirm, Select, Space, Switch, Table, Tag, message } from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';

import {
  Environment,
  EnvironmentPayload,
  EnvironmentVariable,
  EnvironmentVariablePayload,
  createEnvironment,
  createEnvironmentVariable,
  deleteEnvironment,
  deleteEnvironmentVariable,
  getEnvironmentVariables,
  getEnvironments,
  updateEnvironment,
  updateEnvironmentVariable,
} from '../api/environmentApi';
import { getProjects, Project } from '../api/projectApi';

export default function EnvironmentList() {
  const [environmentForm] = Form.useForm<EnvironmentPayload>();
  const [variableForm] = Form.useForm<EnvironmentVariablePayload>();
  const [projects, setProjects] = useState<Project[]>([]);
  const [environments, setEnvironments] = useState<Environment[]>([]);
  const [variables, setVariables] = useState<EnvironmentVariable[]>([]);
  const [loading, setLoading] = useState(false);
  const [variableLoading, setVariableLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [variableModalOpen, setVariableModalOpen] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [editingEnvironment, setEditingEnvironment] = useState<Environment | null>(null);
  const [editingVariable, setEditingVariable] = useState<EnvironmentVariable | null>(null);
  const [currentEnvironment, setCurrentEnvironment] = useState<Environment | null>(null);
  const [keyword, setKeyword] = useState('');
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [filters, setFilters] = useState<{ project_id?: number; name?: string }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, project) => ({ ...map, [project.id]: project.name }), {}),
    [projects],
  );

  const fetchProjects = async () => {
    const response = await getProjects({ page: 1, page_size: 100 });
    setProjects(response.data.items);
  };

  const fetchEnvironments = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getEnvironments({ ...currentFilters, page, page_size: pageSize });
      setEnvironments(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  const fetchVariables = async (environment: Environment) => {
    setVariableLoading(true);
    try {
      const response = await getEnvironmentVariables({ environment_id: environment.id, page: 1, page_size: 100 });
      setVariables(response.data.items);
    } finally {
      setVariableLoading(false);
    }
  };

  useEffect(() => {
    fetchProjects().catch(() => message.error('项目数据加载失败'));
  }, []);

  useEffect(() => {
    fetchEnvironments(1, pagination.pageSize, filters);
  }, [filters]);

  const openCreate = () => {
    setEditingEnvironment(null);
    environmentForm.resetFields();
    environmentForm.setFieldsValue({ enabled: true });
    setModalOpen(true);
  };

  const openEdit = (record: Environment) => {
    setEditingEnvironment(record);
    environmentForm.setFieldsValue(record);
    setModalOpen(true);
  };

  const submitEnvironment = async () => {
    const values = await environmentForm.validateFields();
    if (editingEnvironment) {
      await updateEnvironment(editingEnvironment.id, values);
      message.success('环境更新成功');
    } else {
      await createEnvironment(values);
      message.success('环境创建成功');
    }
    setModalOpen(false);
    await fetchEnvironments();
  };

  const openVariables = async (record: Environment) => {
    setCurrentEnvironment(record);
    setDrawerOpen(true);
    await fetchVariables(record);
  };

  const openCreateVariable = () => {
    if (!currentEnvironment) return;
    setEditingVariable(null);
    variableForm.resetFields();
    variableForm.setFieldsValue({ environment_id: currentEnvironment.id, enabled: true });
    setVariableModalOpen(true);
  };

  const openEditVariable = (record: EnvironmentVariable) => {
    setEditingVariable(record);
    variableForm.setFieldsValue(record);
    setVariableModalOpen(true);
  };

  const submitVariable = async () => {
    const values = await variableForm.validateFields();
    if (editingVariable) {
      await updateEnvironmentVariable(editingVariable.id, values);
      message.success('变量更新成功');
    } else {
      await createEnvironmentVariable(values);
      message.success('变量创建成功');
    }
    setVariableModalOpen(false);
    if (currentEnvironment) await fetchVariables(currentEnvironment);
  };

  const columns: ColumnsType<Environment> = [
    { title: '环境名称', dataIndex: 'name' },
    { title: '项目', dataIndex: 'project_id', render: (id: number) => projectNameMap[id] || `项目 ${id}` },
    { title: 'Base URL', dataIndex: 'base_url', ellipsis: true },
    { title: '描述', dataIndex: 'description', render: (value) => value || '-' },
    { title: '状态', dataIndex: 'enabled', render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '禁用'}</Tag> },
    {
      title: '操作',
      width: 260,
      render: (_, record) => (
        <Space>
          <Button type="link" onClick={() => openVariables(record)}>变量</Button>
          <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确认删除该环境？" onConfirm={async () => { await deleteEnvironment(record.id); message.success('环境删除成功'); fetchEnvironments(); }}>
            <Button type="link" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  const variableColumns: ColumnsType<EnvironmentVariable> = [
    { title: 'Key', dataIndex: 'key' },
    { title: 'Value', dataIndex: 'value', ellipsis: true },
    { title: '描述', dataIndex: 'description', render: (value) => value || '-' },
    { title: '状态', dataIndex: 'enabled', render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '禁用'}</Tag> },
    {
      title: '操作',
      width: 160,
      render: (_, record) => (
        <Space>
          <Button type="link" onClick={() => openEditVariable(record)}>编辑</Button>
          <Popconfirm title="确认删除该变量？" onConfirm={async () => { await deleteEnvironmentVariable(record.id); message.success('变量删除成功'); if (currentEnvironment) fetchVariables(currentEnvironment); }}>
            <Button type="link" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">EnvironmentList 环境管理</h1>
          <p className="page-subtitle">管理环境 Base URL 与环境变量，支持用例执行时变量替换。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>新建环境</Button>
      </div>

      <Space wrap>
        <Select allowClear showSearch optionFilterProp="label" placeholder="筛选项目" style={{ width: 220 }} value={selectedProjectId} options={projects.map((project) => ({ label: project.name, value: project.id }))} onChange={setSelectedProjectId} />
        <Input allowClear placeholder="环境名称搜索" style={{ width: 220 }} value={keyword} onChange={(event) => setKeyword(event.target.value)} onPressEnter={() => setFilters({ project_id: selectedProjectId, name: keyword.trim() || undefined })} />
        <Button icon={<SearchOutlined />} onClick={() => setFilters({ project_id: selectedProjectId, name: keyword.trim() || undefined })}>搜索</Button>
        <Button onClick={() => { setKeyword(''); setSelectedProjectId(undefined); setFilters({}); }}>重置</Button>
      </Space>

      <Table<Environment> rowKey="id" loading={loading} columns={columns} dataSource={environments} pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }} onChange={(p: TablePaginationConfig) => fetchEnvironments(p.current || 1, p.pageSize || 10)} />

      <Modal title={editingEnvironment ? '编辑环境' : '新建环境'} open={modalOpen} onOk={submitEnvironment} onCancel={() => setModalOpen(false)} destroyOnClose>
        <Form<EnvironmentPayload> form={environmentForm} layout="vertical" preserve={false}>
          <Form.Item name="project_id" label="所属项目" rules={[{ required: true, message: '请选择项目' }]}>
            <Select showSearch optionFilterProp="label" options={projects.map((project) => ({ label: project.name, value: project.id }))} />
          </Form.Item>
          <Form.Item name="name" label="环境名称" rules={[{ required: true, message: '请输入环境名称' }]}>
            <Input placeholder="开发环境 / 测试环境 / 预发布环境 / 生产环境" />
          </Form.Item>
          <Form.Item name="base_url" label="Base URL" rules={[{ required: true, message: '请输入 Base URL' }]}>
            <Input placeholder="https://api.example.com" />
          </Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked"><Switch /></Form.Item>
        </Form>
      </Modal>

      <Drawer title={currentEnvironment ? `${currentEnvironment.name} 变量` : '环境变量'} open={drawerOpen} width={760} onClose={() => setDrawerOpen(false)} extra={<Button type="primary" onClick={openCreateVariable}>新增变量</Button>}>
        <Table<EnvironmentVariable> rowKey="id" loading={variableLoading} columns={variableColumns} dataSource={variables} pagination={false} />
      </Drawer>

      <Modal title={editingVariable ? '编辑变量' : '新增变量'} open={variableModalOpen} onOk={submitVariable} onCancel={() => setVariableModalOpen(false)} destroyOnClose>
        <Form<EnvironmentVariablePayload> form={variableForm} layout="vertical" preserve={false}>
          <Form.Item name="environment_id" hidden><Input /></Form.Item>
          <Form.Item name="key" label="Key" rules={[{ required: true, message: '请输入 Key' }]}><Input placeholder="token" /></Form.Item>
          <Form.Item name="value" label="Value"><Input.TextArea rows={4} /></Form.Item>
          <Form.Item name="description" label="Description"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked"><Switch /></Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
