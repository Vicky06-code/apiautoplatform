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
  message,
} from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import {
  Collection,
  CollectionCase,
  CollectionPayload,
  CollectionResult,
  createCollection,
  deleteCollection,
  getCollectionById,
  getCollections,
  runCollection,
  updateCollection,
} from '../api/collectionApi';
import { Environment, getEnvironments } from '../api/environmentApi';
import { getProjects, Project } from '../api/projectApi';
import { getTestCases, TestCase } from '../api/testcaseApi';

interface CollectionFormValues extends Omit<CollectionPayload, 'cases'> {
  case_ids: number[];
}

export default function CollectionList() {
  const navigate = useNavigate();
  const [form] = Form.useForm<CollectionFormValues>();
  const [collections, setCollections] = useState<Collection[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [cases, setCases] = useState<TestCase[]>([]);
  const [environments, setEnvironments] = useState<Environment[]>([]);
  const [orderedCaseIds, setOrderedCaseIds] = useState<number[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [running, setRunning] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [resultOpen, setResultOpen] = useState(false);
  const [editingCollection, setEditingCollection] = useState<Collection | null>(null);
  const [detailCollection, setDetailCollection] = useState<Collection | null>(null);
  const [runResult, setRunResult] = useState<CollectionResult | null>(null);
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedEnvironmentId, setSelectedEnvironmentId] = useState<number | undefined>();
  const [continueOnFailure, setContinueOnFailure] = useState(false);
  const [keyword, setKeyword] = useState('');
  const [filters, setFilters] = useState<{ project_id?: number; name?: string }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, project) => ({ ...map, [project.id]: project.name }), {}),
    [projects],
  );
  const caseNameMap = useMemo(
    () => cases.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [cases],
  );

  const fetchSelectData = async () => {
    const [projectRes, caseRes, envRes] = await Promise.all([
      getProjects({ page: 1, page_size: 100 }),
      getTestCases({ page: 1, page_size: 100 }),
      getEnvironments({ page: 1, page_size: 100 }),
    ]);
    setProjects(projectRes.data.items);
    setCases(caseRes.data.items);
    setEnvironments(envRes.data.items);
  };

  const fetchCollections = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getCollections({ ...currentFilters, page, page_size: pageSize });
      setCollections(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSelectData().catch(() => message.error('项目、用例或环境数据加载失败'));
  }, []);

  useEffect(() => {
    fetchCollections(1, pagination.pageSize, filters);
  }, [filters]);

  const filteredCases = useMemo(() => {
    const projectId = form.getFieldValue('project_id') || selectedProjectId;
    return projectId ? cases.filter((item) => item.project_id === projectId) : cases;
  }, [cases, selectedProjectId, form]);

  const openCreate = () => {
    setEditingCollection(null);
    setOrderedCaseIds([]);
    form.resetFields();
    form.setFieldsValue({ enabled: true, case_ids: [] });
    setModalOpen(true);
  };

  const openEdit = (record: Collection) => {
    setEditingCollection(record);
    const caseIds = [...record.cases].sort((a, b) => a.execution_order - b.execution_order).map((item) => item.case_id);
    setOrderedCaseIds(caseIds);
    form.setFieldsValue({
      project_id: record.project_id,
      name: record.name,
      description: record.description || '',
      enabled: record.enabled,
      case_ids: caseIds,
    });
    setModalOpen(true);
  };

  const buildPayload = (values: CollectionFormValues): CollectionPayload => ({
    project_id: values.project_id,
    name: values.name,
    description: values.description || null,
    enabled: values.enabled,
    cases: orderedCaseIds.map<CollectionCase>((caseId, index) => ({
      case_id: caseId,
      execution_order: index + 1,
      enabled: true,
    })),
  });

  const submitCollection = async () => {
    const values = await form.validateFields();
    const payload = buildPayload(values);
    setSubmitting(true);
    try {
      if (editingCollection) {
        await updateCollection(editingCollection.id, payload);
        message.success('测试集合更新成功');
      } else {
        await createCollection(payload);
        message.success('测试集合创建成功');
      }
      setModalOpen(false);
      await fetchCollections();
    } finally {
      setSubmitting(false);
    }
  };

  const moveCase = (caseId: number, direction: -1 | 1) => {
    const index = orderedCaseIds.indexOf(caseId);
    const target = index + direction;
    if (target < 0 || target >= orderedCaseIds.length) return;
    const next = [...orderedCaseIds];
    [next[index], next[target]] = [next[target], next[index]];
    setOrderedCaseIds(next);
  };

  const openDetail = async (record: Collection) => {
    const response = await getCollectionById(record.id);
    setDetailCollection(response.data);
    setDetailOpen(true);
  };

  const handleRun = async (record: Collection) => {
    setRunning(true);
    try {
      const response = await runCollection(record.id, {
        environment_id: selectedEnvironmentId,
        continue_on_failure: continueOnFailure,
      });
      setRunResult(response.data);
      setResultOpen(true);
      message.success(
        response.data.report_id
          ? `集合执行完成，已生成报告 #${response.data.report_id}`
          : response.data.status === 'PASS'
            ? '测试集合执行通过'
            : '测试集合执行完成，存在失败',
      );
    } finally {
      setRunning(false);
    }
  };

  const columns: ColumnsType<Collection> = [
    { title: '集合名称', dataIndex: 'name', ellipsis: true },
    { title: '项目', dataIndex: 'project_id', render: (id: number) => projectNameMap[id] || `项目 ${id}` },
    { title: '用例数', dataIndex: 'cases', render: (items: CollectionCase[]) => items?.length || 0 },
    { title: '状态', dataIndex: 'enabled', render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '禁用'}</Tag> },
    {
      title: '操作',
      width: 300,
      render: (_, record) => (
        <Space>
          <Button type="link" icon={<PlayCircleOutlined />} loading={running} onClick={() => handleRun(record)}>Run</Button>
          <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record)}>详情</Button>
          <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确认删除该集合？" onConfirm={async () => { await deleteCollection(record.id); message.success('测试集合删除成功'); fetchCollections(); }}>
            <Button type="link" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  const caseColumns: ColumnsType<number> = [
    { title: '执行顺序', render: (_, __, index) => index + 1 },
    { title: '测试用例', render: (caseId: number) => caseNameMap[caseId] || `Case ${caseId}` },
    {
      title: '排序',
      render: (caseId: number) => (
        <Space>
          <Button size="small" onClick={() => moveCase(caseId, -1)}>上移</Button>
          <Button size="small" onClick={() => moveCase(caseId, 1)}>下移</Button>
        </Space>
      ),
    },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">CollectionList 测试集合</h1>
          <p className="page-subtitle">按顺序组合多个测试用例，并通过执行引擎串行运行。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>新建集合</Button>
      </div>

      <Space wrap>
        <Select allowClear showSearch optionFilterProp="label" placeholder="筛选项目" style={{ width: 200 }} value={selectedProjectId} options={projects.map((project) => ({ label: project.name, value: project.id }))} onChange={setSelectedProjectId} />
        <Input allowClear placeholder="集合名称搜索" style={{ width: 220 }} value={keyword} onChange={(event) => setKeyword(event.target.value)} onPressEnter={() => setFilters({ project_id: selectedProjectId, name: keyword.trim() || undefined })} />
        <Button icon={<SearchOutlined />} onClick={() => setFilters({ project_id: selectedProjectId, name: keyword.trim() || undefined })}>搜索</Button>
        <Button onClick={() => { setKeyword(''); setSelectedProjectId(undefined); setFilters({}); }}>重置</Button>
        <Select allowClear showSearch optionFilterProp="label" placeholder="执行环境" style={{ width: 200 }} value={selectedEnvironmentId} options={environments.map((env) => ({ label: env.name, value: env.id }))} onChange={setSelectedEnvironmentId} />
        <Switch checkedChildren="失败继续" unCheckedChildren="失败停止" checked={continueOnFailure} onChange={setContinueOnFailure} />
      </Space>

      <Table<Collection> rowKey="id" loading={loading} columns={columns} dataSource={collections} pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }} onChange={(p: TablePaginationConfig) => fetchCollections(p.current || 1, p.pageSize || 10)} />

      <Modal title={editingCollection ? '编辑测试集合' : '新建测试集合'} open={modalOpen} width={760} confirmLoading={submitting} onOk={submitCollection} onCancel={() => setModalOpen(false)} destroyOnClose>
        <Form<CollectionFormValues> form={form} layout="vertical" preserve={false}>
          <Form.Item name="project_id" label="所属项目" rules={[{ required: true, message: '请选择项目' }]}>
            <Select showSearch optionFilterProp="label" options={projects.map((project) => ({ label: project.name, value: project.id }))} onChange={() => { form.setFieldValue('case_ids', []); setOrderedCaseIds([]); }} />
          </Form.Item>
          <Form.Item name="name" label="集合名称" rules={[{ required: true, message: '请输入集合名称' }]}><Input /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked"><Switch /></Form.Item>
          <Form.Item name="case_ids" label="测试用例">
            <Select
              mode="multiple"
              showSearch
              optionFilterProp="label"
              options={filteredCases.map((item) => ({ label: item.name, value: item.id }))}
              onChange={(ids: number[]) => setOrderedCaseIds(ids)}
            />
          </Form.Item>
          <Table<number> rowKey={(id) => String(id)} pagination={false} size="small" columns={caseColumns} dataSource={orderedCaseIds} />
        </Form>
      </Modal>

      <Drawer title="测试集合详情" open={detailOpen} width={640} onClose={() => setDetailOpen(false)}>
        {detailCollection && (
          <Descriptions column={1} bordered>
            <Descriptions.Item label="集合名称">{detailCollection.name}</Descriptions.Item>
            <Descriptions.Item label="项目">{projectNameMap[detailCollection.project_id]}</Descriptions.Item>
            <Descriptions.Item label="描述">{detailCollection.description || '-'}</Descriptions.Item>
            <Descriptions.Item label="用例顺序">
              <pre>{JSON.stringify(detailCollection.cases.map((item) => ({ order: item.execution_order, case: caseNameMap[item.case_id] || item.case_id })), null, 2)}</pre>
            </Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>

      <Drawer title="测试集合执行结果" open={resultOpen} width={860} onClose={() => setResultOpen(false)}>
        {runResult && (
          <Space direction="vertical" style={{ width: '100%' }} size="middle">
            <Space wrap>
              <Tag color={runResult.status === 'PASS' ? 'green' : 'red'}>Overall {runResult.status}</Tag>
              <Tag>Total {runResult.total_cases}</Tag>
              <Tag color="green">Passed {runResult.passed_cases}</Tag>
              <Tag color="red">Failed {runResult.failed_cases}</Tag>
              <Tag>{runResult.duration} ms</Tag>
              {runResult.report_id && <Tag color="blue">Report #{runResult.report_id}</Tag>}
              {runResult.report_id && (
                <Button type="primary" onClick={() => navigate(`/reports?report_id=${runResult.report_id}`)}>
                  查看报告
                </Button>
              )}
            </Space>
            <Table
              rowKey="case_id"
              pagination={false}
              dataSource={runResult.results}
              columns={[
                { title: 'Case', dataIndex: 'case_name' },
                { title: 'Result', dataIndex: 'status', render: (status) => <Tag color={status === 'PASS' ? 'green' : 'red'}>{status}</Tag> },
                { title: '耗时(ms)', dataIndex: 'elapsed_time' },
                { title: 'HTTP Status', dataIndex: 'response_status', render: (value) => value ?? 'N/A' },
                { title: '断言', dataIndex: ['assertion_result', 'total'], render: (_, record) => `${record.assertion_result.passed_count}/${record.assertion_result.total}` },
              ]}
            />
            <Table
              rowKey={(record) => String(record.hook_id || `${record.scope_type}-${record.started_at}`)}
              pagination={false}
              title={() => 'Hook Results'}
              dataSource={runResult.hook_results || []}
              columns={[
                { title: 'Scope', render: (_, record) => `${record.scope_type || '-'} ${record.case_id ? `#${record.case_id}` : record.collection_id ? `#${record.collection_id}` : ''}` },
                { title: 'Hook Type', dataIndex: 'hook_type' },
                { title: 'Status', dataIndex: 'status', render: (status) => <Tag color={status === 'PASS' ? 'green' : 'red'}>{status}</Tag> },
                { title: 'Message', dataIndex: 'message', render: (value) => value || '-' },
                { title: 'Duration(ms)', dataIndex: 'duration' },
              ]}
            />
          </Space>
        )}
      </Drawer>
    </div>
  );
}
