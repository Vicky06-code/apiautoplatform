import { EyeOutlined, PlayCircleOutlined, SearchOutlined } from '@ant-design/icons';
import { Button, Descriptions, Drawer, Select, Space, Table, Tag, message } from 'antd';
import type { ColumnsType, TablePaginationConfig } from 'antd/es/table';
import { useEffect, useState } from 'react';

import { QueueItem, QueueStatus, getQueueById, getQueues, processNextQueue } from '../api/queueApi';

const statusOptions: QueueStatus[] = ['Pending', 'Running', 'Success', 'Failed', 'Canceled'];

function statusTag(status: string) {
  const colorMap: Record<string, string> = {
    Pending: 'default',
    Running: 'blue',
    Success: 'green',
    Failed: 'red',
    Canceled: 'orange',
  };
  return <Tag color={colorMap[status] || 'default'}>{status}</Tag>;
}

export default function QueueList() {
  const [queues, setQueues] = useState<QueueItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [detail, setDetail] = useState<QueueItem | null>(null);
  const [selectedStatus, setSelectedStatus] = useState<QueueStatus | undefined>();
  const [filters, setFilters] = useState<{ status?: QueueStatus }>({});
  const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });

  const fetchQueues = async (page = pagination.current, pageSize = pagination.pageSize, currentFilters = filters) => {
    setLoading(true);
    try {
      const response = await getQueues({ ...currentFilters, page, page_size: pageSize });
      setQueues(response.data.items);
      setPagination({ current: response.data.page, pageSize: response.data.page_size, total: response.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQueues(1, pagination.pageSize, filters);
  }, [filters]);

  const openDetail = async (record: QueueItem) => {
    const response = await getQueueById(record.id);
    setDetail(response.data);
    setDetailOpen(true);
  };

  const columns: ColumnsType<QueueItem> = [
    { title: 'Queue ID', dataIndex: 'id', width: 100 },
    { title: 'Schedule ID', dataIndex: 'schedule_id', width: 120, render: (value) => value || '-' },
    { title: 'Collection', dataIndex: 'collection_name', render: (value) => value || '-' },
    { title: 'Status', dataIndex: 'status', width: 120, render: statusTag },
    { title: 'Retry', dataIndex: 'retry_count', width: 90 },
    { title: 'Started At', dataIndex: 'started_at', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
    { title: 'Finished At', dataIndex: 'finished_at', width: 190, render: (value: string | null) => value ? new Date(value).toLocaleString() : '-' },
    {
      title: '操作',
      width: 110,
      render: (_, record) => <Button type="link" icon={<EyeOutlined />} onClick={() => openDetail(record)}>详情</Button>,
    },
  ];

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">Execution Queue 执行队列</h1>
          <p className="page-subtitle">查看调度任务入队、运行、成功和失败状态。</p>
        </div>
        <Button icon={<PlayCircleOutlined />} onClick={async () => { await processNextQueue(); message.success('Worker 已尝试处理下一条队列'); fetchQueues(); }}>
          Process Next
        </Button>
      </div>

      <Space wrap>
        <Select allowClear placeholder="Status" style={{ width: 160 }} value={selectedStatus} options={statusOptions.map((item) => ({ label: item, value: item }))} onChange={setSelectedStatus} />
        <Button icon={<SearchOutlined />} onClick={() => setFilters({ status: selectedStatus })}>搜索</Button>
        <Button onClick={() => { setSelectedStatus(undefined); setFilters({}); }}>重置</Button>
      </Space>

      <Table<QueueItem>
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={queues}
        pagination={{ current: pagination.current, pageSize: pagination.pageSize, total: pagination.total, showSizeChanger: true }}
        onChange={(p: TablePaginationConfig) => fetchQueues(p.current || 1, p.pageSize || 10)}
      />

      <Drawer title="Queue Detail" width={560} open={detailOpen} onClose={() => setDetailOpen(false)}>
        {detail && (
          <Descriptions bordered column={1}>
            <Descriptions.Item label="Queue ID">{detail.id}</Descriptions.Item>
            <Descriptions.Item label="Schedule ID">{detail.schedule_id || '-'}</Descriptions.Item>
            <Descriptions.Item label="Collection">{detail.collection_name || detail.collection_id}</Descriptions.Item>
            <Descriptions.Item label="Status">{statusTag(detail.status)}</Descriptions.Item>
            <Descriptions.Item label="Retry Count">{detail.retry_count}</Descriptions.Item>
            <Descriptions.Item label="Started At">{detail.started_at ? new Date(detail.started_at).toLocaleString() : '-'}</Descriptions.Item>
            <Descriptions.Item label="Finished At">{detail.finished_at ? new Date(detail.finished_at).toLocaleString() : '-'}</Descriptions.Item>
            <Descriptions.Item label="Created At">{new Date(detail.created_at).toLocaleString()}</Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>
    </div>
  );
}
