import { DeleteOutlined, PlayCircleOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
import { Button, Form, Input, Modal, Popconfirm, Select, Space, Switch, Table, Tag, message } from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';

import { Collection, getCollections } from '../api/collectionApi';
import { getProjects, Project } from '../api/projectApi';
import {
  Schedule,
  SchedulePayload,
  createSchedule,
  deleteSchedule,
  getSchedules,
  runPendingSchedules,
  updateSchedule,
} from '../api/scheduleApi';

export default function ScheduleList() {
  const [form] = Form.useForm<SchedulePayload>();
  const [schedules, setSchedules] = useState<Schedule[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [collections, setCollections] = useState<Collection[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingSchedule, setEditingSchedule] = useState<Schedule | null>(null);
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedEnabled, setSelectedEnabled] = useState<boolean | undefined>();
  const [filters, setFilters] = useState<{ project_id?: number; enabled?: boolean }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [projects],
  );
  const watchedProjectId = Form.useWatch('project_id', form);

  const fetchSelectData = async () => {
    const [projectRes, collectionRes] = await Promise.all([
      getProjects({ page: 1, page_size: 100 }),
      getCollections({ page: 1, page_size: 100 }),
    ]);
    setProjects(projectRes.data.items);
    setCollections(collectionRes.data.items);
  };

  const fetchSchedules = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getSchedules({ ...currentFilters, page, page_size: pageSize });
      setSchedules(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSelectData().catch(() => message.error('调度依赖数据加载失败'));
  }, []);

  useEffect(() => {
    fetchSchedules(1, pagination.pageSize, filters);
  }, [filters]);

  const openCreate = () => {
    setEditingSchedule(null);
    form.resetFields();
    form.setFieldsValue({ cron_expression: '0 * * * *', enabled: true });
    setModalOpen(true);
  };

  const openEdit = (record: Schedule) => {
    setEditingSchedule(record);
    form.setFieldsValue({
      project_id: record.project_id,
      collection_id: record.collection_id,
      cron_expression: record.cron_expression,
      enabled: record.enabled,
    });
    setModalOpen(true);
  };

  const submitSchedule = async () => {
    const values = await form.validateFields();
    setSubmitting(true);
    try {
      if (editingSchedule) {
        await updateSchedule(editingSchedule.id, values);
        message.success('Schedule 更新成功');
      } else {
        await createSchedule(values);
        message.success('Schedule 创建成功');
      }
      setModalOpen(false);
      fetchSchedules();
    } finally {
      setSubmitting(false);
    }
  };

  const columns: ColumnsType<Schedule> = [
    { title: 'Project', dataIndex: 'project_id', render: (id: number) => projectNameMap[id] || `Project ${id}` },
    { title: 'Collection', dataIndex: 'collection_name', render: (value) => value || '-' },
    { title: 'Cron', dataIndex: 'cron_expression', width: 150 },
    { title: 'Enabled', dataIndex: 'enabled', width: 100, render: (enabled: boolean) => <Tag color={enabled ? 'green' : 'default'}>{enabled ? '启用' : '停用'}</Tag> },
    { title: 'Next Run', dataIndex: 'next_run_time', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
    { title: 'Last Run', dataIndex: 'last_run_time', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
    {
      title: '操作',
      width: 170,
      render: (_, record) => (
        <Space>
          <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确认删除该 Schedule？" onConfirm={async () => { await deleteSchedule(record.id); message.success('Schedule 已删除'); fetchSchedules(); }}>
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
          <h1 className="page-title">Schedule 任务调度</h1>
          <p className="page-subtitle">维护 Collection 定时执行计划，当前阶段支持手动扫描入队。</p>
        </div>
        <Space>
          <Button icon={<PlayCircleOutlined />} onClick={async () => { const res = await runPendingSchedules(); message.success(`已入队 ${res.data.enqueued_count} 个任务`); }}>Run Pending</Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>新建 Schedule</Button>
        </Space>
      </div>

      <Space wrap>
        <Select allowClear showSearch optionFilterProp="label" placeholder="Project" style={{ width: 200 }} value={selectedProjectId} options={projects.map((item) => ({ label: item.name, value: item.id }))} onChange={setSelectedProjectId} />
        <Select allowClear placeholder="Enabled" style={{ width: 140 }} value={selectedEnabled} options={[{ label: '启用', value: true }, { label: '停用', value: false }]} onChange={setSelectedEnabled} />
        <Button icon={<SearchOutlined />} onClick={() => setFilters({ project_id: selectedProjectId, enabled: selectedEnabled })}>搜索</Button>
        <Button onClick={() => { setSelectedProjectId(undefined); setSelectedEnabled(undefined); setFilters({}); }}>重置</Button>
      </Space>

      <Table<Schedule>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={schedules}
        pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }}
        onChange={(p: TablePaginationConfig) => fetchSchedules(p.current || 1, p.pageSize || 10)}
      />

      <Modal title={editingSchedule ? '编辑 Schedule' : '新建 Schedule'} open={modalOpen} confirmLoading={submitting} onOk={submitSchedule} onCancel={() => setModalOpen(false)} destroyOnClose>
        <Form<SchedulePayload> form={form} layout="vertical" preserve={false}>
          <Form.Item name="project_id" label="Project" rules={[{ required: true, message: '请选择 Project' }]}>
            <Select showSearch optionFilterProp="label" options={projects.map((item) => ({ label: item.name, value: item.id }))} onChange={() => form.setFieldValue('collection_id', undefined)} />
          </Form.Item>
          <Form.Item name="collection_id" label="Collection" rules={[{ required: true, message: '请选择 Collection' }]}>
            <Select showSearch optionFilterProp="label" options={collections.filter((item) => !watchedProjectId || item.project_id === watchedProjectId).map((item) => ({ label: item.name, value: item.id }))} />
          </Form.Item>
          <Form.Item name="cron_expression" label="Cron Expression" rules={[{ required: true, message: '请输入 Cron' }]}>
            <Input placeholder="0 * * * *" />
          </Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
