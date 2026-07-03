import { EyeOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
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
  message,
} from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';

import {
  createProject,
  deleteProject,
  getProjectById,
  getProjects,
  Project,
  ProjectPayload,
  ProjectStatus,
  updateProject,
} from '../api/projectApi';

const statusOptions: Array<{ label: string; value: ProjectStatus }> = [
  { label: '启用', value: 'active' },
  { label: '归档', value: 'archived' },
];

const statusText: Record<ProjectStatus, string> = {
  active: '启用',
  archived: '归档',
};

function formatTime(value?: string) {
  if (!value) {
    return '-';
  }
  return new Date(value).toLocaleString();
}

export default function ProjectList() {
  const [form] = Form.useForm<ProjectPayload>();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingProject, setEditingProject] = useState<Project | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailProject, setDetailProject] = useState<Project | null>(null);
  const [keyword, setKeyword] = useState('');
  const [searchName, setSearchName] = useState('');
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const fetchProjects = async (page = pagination.current, pageSize = pagination.pageSize, name = searchName) => {
    setLoading(true);
    try {
      const response = await getProjects({
        name: name || undefined,
        page,
        page_size: pageSize,
      });
      setProjects(response.data.items);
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
    fetchProjects(1, pagination.pageSize, searchName);
  }, [searchName]);

  const openCreateModal = () => {
    setEditingProject(null);
    form.resetFields();
    form.setFieldsValue({ status: 'active' });
    setModalOpen(true);
  };

  const openEditModal = (project: Project) => {
    setEditingProject(project);
    form.setFieldsValue({
      name: project.name,
      description: project.description || '',
      owner: project.owner || '',
      status: project.status,
    });
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    setSubmitting(true);
    try {
      if (editingProject) {
        await updateProject(editingProject.id, values);
        message.success('项目更新成功');
      } else {
        await createProject(values);
        message.success('项目创建成功');
      }
      setModalOpen(false);
      await fetchProjects();
    } catch {
      message.error(editingProject ? '项目更新失败' : '项目创建失败');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (project: Project) => {
    setLoading(true);
    try {
      await deleteProject(project.id);
      message.success('项目删除成功');
      const nextPage =
        projects.length === 1 && pagination.current > 1 ? pagination.current - 1 : pagination.current;
      await fetchProjects(nextPage, pagination.pageSize);
    } catch {
      message.error('项目删除失败');
    } finally {
      setLoading(false);
    }
  };

  const openDetail = async (project: Project) => {
    setDetailOpen(true);
    setDetailProject(null);
    setDetailLoading(true);
    try {
      const response = await getProjectById(project.id);
      setDetailProject(response.data);
    } catch {
      message.error('项目详情加载失败');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleTableChange = (tablePagination: TablePaginationConfig) => {
    fetchProjects(tablePagination.current || 1, tablePagination.pageSize || 10);
  };

  const columns = useMemo<ColumnsType<Project>>(
    () => [
      {
        title: '项目名称',
        dataIndex: 'name',
        key: 'name',
        ellipsis: true,
      },
      {
        title: '项目描述',
        dataIndex: 'description',
        key: 'description',
        ellipsis: true,
        render: (value?: string | null) => value || '-',
      },
      {
        title: '负责人',
        dataIndex: 'owner',
        key: 'owner',
        width: 140,
        render: (value?: string | null) => value || '-',
      },
      {
        title: '状态',
        dataIndex: 'status',
        key: 'status',
        width: 100,
        render: (status: ProjectStatus) => (
          <Tag color={status === 'active' ? 'green' : 'default'}>{statusText[status]}</Tag>
        ),
      },
      {
        title: '创建时间',
        dataIndex: 'created_at',
        key: 'created_at',
        width: 190,
        render: formatTime,
      },
      {
        title: '操作',
        key: 'actions',
        fixed: 'right',
        width: 220,
        render: (_, record) => (
          <Space>
            <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record)}>
              详情
            </Button>
            <Button type="link" onClick={() => openEditModal(record)}>
              编辑
            </Button>
            <Popconfirm
              title="确认删除该项目？"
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
    [projects, pagination],
  );

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">ProjectList 项目管理</h1>
          <p className="page-subtitle">维护接口自动化测试项目、负责人和项目状态。</p>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreateModal}>
          新建项目
        </Button>
      </div>

      <Space.Compact style={{ width: 420, maxWidth: '100%' }}>
        <Input
          allowClear
          placeholder="按项目名称搜索"
          value={keyword}
          onChange={(event) => setKeyword(event.target.value)}
          onPressEnter={() => setSearchName(keyword.trim())}
        />
        <Button icon={<SearchOutlined />} onClick={() => setSearchName(keyword.trim())}>
          搜索
        </Button>
      </Space.Compact>

      <Table<Project>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={projects}
        scroll={{ x: 980 }}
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
        title={editingProject ? '编辑项目' : '新建项目'}
        open={modalOpen}
        confirmLoading={submitting}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        destroyOnClose
      >
        <Form<ProjectPayload> form={form} layout="vertical" preserve={false}>
          <Form.Item
            name="name"
            label="项目名称"
            rules={[
              { required: true, message: '请输入项目名称' },
              { max: 100, message: '项目名称不能超过 100 个字符' },
            ]}
          >
            <Input placeholder="请输入项目名称" />
          </Form.Item>
          <Form.Item name="description" label="项目描述">
            <Input.TextArea placeholder="请输入项目描述" rows={4} maxLength={1000} showCount />
          </Form.Item>
          <Form.Item name="owner" label="负责人" rules={[{ max: 100, message: '负责人不能超过 100 个字符' }]}>
            <Input placeholder="请输入负责人" />
          </Form.Item>
          <Form.Item name="status" label="项目状态" rules={[{ required: true, message: '请选择项目状态' }]}>
            <Select options={statusOptions} />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title="项目详情"
        open={detailOpen}
        width={520}
        loading={detailLoading}
        onClose={() => setDetailOpen(false)}
      >
        {detailProject && (
          <Descriptions column={1} bordered size="middle">
            <Descriptions.Item label="项目名称">{detailProject.name}</Descriptions.Item>
            <Descriptions.Item label="项目描述">{detailProject.description || '-'}</Descriptions.Item>
            <Descriptions.Item label="负责人">{detailProject.owner || '-'}</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={detailProject.status === 'active' ? 'green' : 'default'}>
                {statusText[detailProject.status]}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">{formatTime(detailProject.created_at)}</Descriptions.Item>
            <Descriptions.Item label="更新时间">{formatTime(detailProject.updated_at)}</Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>
    </div>
  );
}
