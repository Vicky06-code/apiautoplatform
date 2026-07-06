import { Card, Col, Progress, Row, Space, Statistic, Table, Tag, message } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { useEffect, useState } from 'react';

import { DashboardSummary, LatestRun, getDashboardSummary } from '../api/dashboardApi';

const defaultSummary: DashboardSummary = {
  project_count: 0,
  endpoint_count: 0,
  testcase_count: 0,
  collection_count: 0,
  report_count: 0,
  today_run_count: 0,
  today_failed_count: 0,
  pending_queue_count: 0,
  running_queue_count: 0,
  latest_pass_rate: 0,
  latest_runs: [],
};

export default function Dashboard() {
  const [summary, setSummary] = useState<DashboardSummary>(defaultSummary);
  const [loading, setLoading] = useState(false);

  const fetchSummary = async () => {
    setLoading(true);
    try {
      const response = await getDashboardSummary();
      setSummary(response.data);
    } catch {
      message.error('Dashboard 数据加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSummary();
  }, []);

  const columns: ColumnsType<LatestRun> = [
    { title: '报告 ID', dataIndex: 'report_id', width: 100 },
    { title: '测试集合', dataIndex: 'collection_name', render: (value) => value || '-' },
    {
      title: '状态',
      dataIndex: 'status',
      width: 100,
      render: (status: string) => <Tag color={status === 'PASS' ? 'green' : 'red'}>{status}</Tag>,
    },
    {
      title: '通过率',
      dataIndex: 'pass_rate',
      width: 180,
      render: (value: number) => <Progress percent={Number(value.toFixed(2))} size="small" />,
    },
    { title: '耗时(ms)', dataIndex: 'duration', width: 120 },
    { title: '执行时间', dataIndex: 'created_at', width: 190, render: (value: string) => new Date(value).toLocaleString() },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard 首页</h1>
          <p className="page-subtitle">接口自动化测试平台运行概览、最近执行和报告统计。</p>
        </div>
      </div>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="项目总数" value={summary.project_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="接口总数" value={summary.endpoint_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="用例总数" value={summary.testcase_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="集合总数" value={summary.collection_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="报告总数" value={summary.report_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={4}>
          <Card bordered={false} loading={loading}>
            <Statistic title="最近通过率" value={summary.latest_pass_rate} precision={2} suffix="%" />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false} loading={loading}>
            <Statistic title="今日执行次数" value={summary.today_run_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false} loading={loading}>
            <Statistic title="今日失败次数" value={summary.today_failed_count} valueStyle={{ color: '#cf1322' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false} loading={loading}>
            <Statistic title="等待队列数量" value={summary.pending_queue_count} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false} loading={loading}>
            <Statistic title="运行中数量" value={summary.running_queue_count} />
          </Card>
        </Col>
      </Row>

      <Card bordered={false} title="最近执行记录">
        <Space direction="vertical" style={{ width: '100%' }}>
          <Progress percent={Number(summary.latest_pass_rate.toFixed(2))} status={summary.latest_pass_rate >= 100 ? 'success' : 'active'} />
          <Table<LatestRun>
            rowKey="report_id"
            loading={loading}
            columns={columns}
            dataSource={summary.latest_runs}
            pagination={false}
          />
        </Space>
      </Card>
    </div>
  );
}
