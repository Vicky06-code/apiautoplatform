import { DeleteOutlined, EyeOutlined, SearchOutlined } from '@ant-design/icons';
import {
  Button,
  Card,
  Descriptions,
  Drawer,
  Popconfirm,
  Progress,
  Select,
  Space,
  Statistic,
  Table,
  Tag,
  message,
} from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Collection, getCollections } from '../api/collectionApi';
import { getProjects, Project } from '../api/projectApi';
import { HookLog } from '../api/hookApi';
import {
  Report,
  ReportAssertion,
  ReportCase,
  deleteReport,
  getReportById,
  getReports,
} from '../api/reportApi';

const statusOptions = [
  { label: 'PASS', value: 'PASS' },
  { label: 'FAIL', value: 'FAIL' },
];

function statusTag(status: string) {
  return <Tag color={status === 'PASS' ? 'green' : status === 'SKIPPED' ? 'default' : 'red'}>{status}</Tag>;
}

function formatJson(value: unknown) {
  if (value === undefined || value === null || value === '') return '-';
  if (typeof value === 'string') return value;
  return JSON.stringify(value, null, 2);
}

export default function ReportList() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [reports, setReports] = useState<Report[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [collections, setCollections] = useState<Collection[]>([]);
  const [loading, setLoading] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [detail, setDetail] = useState<Report | null>(null);
  const [filters, setFilters] = useState<{ project_id?: number; collection_id?: number; status?: string }>({});
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>();
  const [selectedCollectionId, setSelectedCollectionId] = useState<number | undefined>();
  const [selectedStatus, setSelectedStatus] = useState<string | undefined>();
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const projectNameMap = useMemo(
    () => projects.reduce<Record<number, string>>((map, item) => ({ ...map, [item.id]: item.name }), {}),
    [projects],
  );

  const fetchSelectData = async () => {
    const [projectRes, collectionRes] = await Promise.all([
      getProjects({ page: 1, page_size: 100 }),
      getCollections({ page: 1, page_size: 100 }),
    ]);
    setProjects(projectRes.data.items);
    setCollections(collectionRes.data.items);
  };

  const fetchReports = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getReports({ ...currentFilters, page, page_size: pageSize });
      setReports(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  const openDetail = async (reportId: number) => {
    setDetailLoading(true);
    setDetailOpen(true);
    try {
      const response = await getReportById(reportId);
      setDetail(response.data);
    } finally {
      setDetailLoading(false);
    }
  };

  useEffect(() => {
    fetchSelectData().catch(() => message.error('筛选数据加载失败'));
  }, []);

  useEffect(() => {
    fetchReports(1, pagination.pageSize, filters);
  }, [filters]);

  useEffect(() => {
    const reportId = Number(searchParams.get('report_id'));
    if (reportId > 0) {
      openDetail(reportId);
      setSearchParams({});
    }
  }, [searchParams, setSearchParams]);

  const columns: ColumnsType<Report> = [
    { title: '报告名称', dataIndex: 'name', ellipsis: true },
    { title: '项目', dataIndex: 'project_id', width: 160, render: (id: number) => projectNameMap[id] || `Project ${id}` },
    { title: '测试集合', dataIndex: 'collection_name', width: 180, render: (value) => value || '-' },
    { title: '状态', dataIndex: 'status', width: 100, render: statusTag },
    {
      title: '通过率',
      dataIndex: 'pass_rate',
      width: 170,
      render: (value: number) => <Progress percent={Number(value.toFixed(2))} size="small" />,
    },
    { title: '用例', width: 120, render: (_, record) => `${record.passed_cases}/${record.total_cases}` },
    { title: '耗时(ms)', dataIndex: 'duration', width: 120 },
    { title: '执行时间', dataIndex: 'created_at', width: 190, render: (value: string) => new Date(value).toLocaleString() },
    {
      title: '操作',
      width: 150,
      render: (_, record) => (
        <Space>
          <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record.id)}>
            详情
          </Button>
          <Popconfirm
            title="确认删除该报告？"
            onConfirm={async () => {
              await deleteReport(record.id);
              message.success('报告已删除');
              fetchReports();
            }}
          >
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  const assertionColumns: ColumnsType<ReportAssertion> = [
    { title: '类型', dataIndex: 'assertion_type', width: 130 },
    { title: '表达式', dataIndex: 'expression', render: (value) => value || '-' },
    { title: '操作符', dataIndex: 'operator', width: 90, render: (value) => value || '-' },
    { title: '期望值', dataIndex: 'expected', render: (value) => value || '-' },
    { title: '实际值', dataIndex: 'actual', render: (value) => <pre>{formatJson(value)}</pre> },
    { title: '结果', dataIndex: 'passed', width: 90, render: (passed: boolean) => statusTag(passed ? 'PASS' : 'FAIL') },
    { title: '消息', dataIndex: 'message', render: (value) => value || '-' },
  ];

  const caseColumns: ColumnsType<ReportCase> = [
    { title: 'Case Name', dataIndex: 'case_name' },
    { title: '状态', dataIndex: 'status', width: 100, render: statusTag },
    { title: 'HTTP Status', dataIndex: 'response_status', width: 120, render: (value) => value ?? '-' },
    { title: '耗时(ms)', dataIndex: 'elapsed_time', width: 120 },
    { title: '错误信息', dataIndex: 'error_message', render: (value) => value || '-' },
  ];

  const hookLogColumns: ColumnsType<HookLog> = [
    { title: 'Hook Type', dataIndex: 'hook_type', width: 120 },
    { title: 'Scope', render: (_, record) => `${record.scope_type || '-'} ${record.case_id ? `#${record.case_id}` : record.collection_id ? `#${record.collection_id}` : ''}` },
    { title: 'Status', dataIndex: 'status', width: 100, render: statusTag },
    { title: 'Message', dataIndex: 'message', render: (value) => value || '-' },
    { title: 'Duration(ms)', dataIndex: 'duration', width: 130 },
    { title: 'Started At', dataIndex: 'started_at', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
    { title: 'Finished At', dataIndex: 'finished_at', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
  ];

  const applyFilters = () => {
    setFilters({
      project_id: selectedProjectId,
      collection_id: selectedCollectionId,
      status: selectedStatus,
    });
  };

  const resetFilters = () => {
    setSelectedProjectId(undefined);
    setSelectedCollectionId(undefined);
    setSelectedStatus(undefined);
    setFilters({});
  };

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">ReportList 测试报告</h1>
          <p className="page-subtitle">查看集合执行历史、用例结果和断言明细。</p>
        </div>
      </div>

      <Space wrap>
        <Select
          allowClear
          showSearch
          optionFilterProp="label"
          placeholder="筛选项目"
          style={{ width: 200 }}
          value={selectedProjectId}
          options={projects.map((project) => ({ label: project.name, value: project.id }))}
          onChange={(value) => {
            setSelectedProjectId(value);
            setSelectedCollectionId(undefined);
          }}
        />
        <Select
          allowClear
          showSearch
          optionFilterProp="label"
          placeholder="筛选集合"
          style={{ width: 220 }}
          value={selectedCollectionId}
          options={collections
            .filter((item) => !selectedProjectId || item.project_id === selectedProjectId)
            .map((item) => ({ label: item.name, value: item.id }))}
          onChange={setSelectedCollectionId}
        />
        <Select
          allowClear
          placeholder="状态"
          style={{ width: 140 }}
          value={selectedStatus}
          options={statusOptions}
          onChange={setSelectedStatus}
        />
        <Button icon={<SearchOutlined />} onClick={applyFilters}>
          搜索
        </Button>
        <Button onClick={resetFilters}>重置</Button>
      </Space>

      <Table<Report>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={reports}
        pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }}
        onChange={(p: TablePaginationConfig) => fetchReports(p.current || 1, p.pageSize || 10)}
      />

      <Drawer title="测试报告详情" open={detailOpen} width={980} onClose={() => setDetailOpen(false)}>
        {detail && (
          <Space direction="vertical" size="middle" style={{ width: '100%' }}>
            <Card loading={detailLoading} bordered={false}>
              <Space wrap size="large">
                <Statistic title="总用例数" value={detail.total_cases} />
                <Statistic title="通过数" value={detail.passed_cases} valueStyle={{ color: '#389e0d' }} />
                <Statistic title="失败数" value={detail.failed_cases} valueStyle={{ color: '#cf1322' }} />
                <Statistic title="跳过数" value={detail.skipped_cases} />
                <Statistic title="通过率" value={detail.pass_rate} precision={2} suffix="%" />
                <Statistic title="总耗时(ms)" value={detail.duration} />
              </Space>
              <Progress percent={Number(detail.pass_rate.toFixed(2))} status={detail.status === 'PASS' ? 'success' : 'exception'} />
            </Card>

            <Descriptions bordered column={2}>
              <Descriptions.Item label="报告名称" span={2}>{detail.name}</Descriptions.Item>
              <Descriptions.Item label="测试集合">{detail.collection_name || '-'}</Descriptions.Item>
              <Descriptions.Item label="执行环境">{detail.environment_name || '-'}</Descriptions.Item>
              <Descriptions.Item label="执行状态">{statusTag(detail.status)}</Descriptions.Item>
              <Descriptions.Item label="报告 ID">{detail.id}</Descriptions.Item>
              <Descriptions.Item label="开始时间">{detail.started_at ? new Date(detail.started_at).toLocaleString() : '-'}</Descriptions.Item>
              <Descriptions.Item label="结束时间">{detail.finished_at ? new Date(detail.finished_at).toLocaleString() : '-'}</Descriptions.Item>
            </Descriptions>

            <Table<ReportCase>
              rowKey="id"
              columns={caseColumns}
              dataSource={detail.cases}
              pagination={false}
              expandable={{
                expandedRowRender: (record) => (
                  <Space direction="vertical" style={{ width: '100%' }}>
                    <Table<ReportAssertion>
                      rowKey="id"
                      size="small"
                      columns={assertionColumns}
                      dataSource={record.assertions}
                      pagination={false}
                    />
                    <Descriptions bordered column={1} size="small">
                      <Descriptions.Item label="Response Headers">
                        <pre>{formatJson(record.response_headers)}</pre>
                      </Descriptions.Item>
                      <Descriptions.Item label="Response Body">
                        <pre>{formatJson(record.response_body)}</pre>
                      </Descriptions.Item>
                    </Descriptions>
                  </Space>
                ),
              }}
            />

            <Table<HookLog>
              rowKey={(record) => String(record.id || `${record.hook_id}-${record.started_at}`)}
              columns={hookLogColumns}
              dataSource={detail.hook_logs || []}
              pagination={false}
              title={() => 'Hook Logs'}
            />
          </Space>
        )}
      </Drawer>
    </div>
  );
}
