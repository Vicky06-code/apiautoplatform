import {
  ClearOutlined,
  CompressOutlined,
  FormatPainterOutlined,
  PlayCircleOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import {
  Alert,
  Button,
  Card,
  Col,
  Form,
  Input,
  InputNumber,
  Row,
  Select,
  Space,
  Table,
  Tag,
  Typography,
  message,
} from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { useEffect, useMemo, useState } from 'react';
import { useLocation } from 'react-router-dom';

import { DebugSendResult, sendDebugRequest } from '../api/debugApi';
import { ApiEndpoint, HttpMethod } from '../api/endpointApi';

interface KeyValueRow {
  id: string;
  key: string;
  value: string;
  enabled: boolean;
}

interface DebugFormValues {
  method: HttpMethod;
  url: string;
  timeout: number;
  body: string;
}

interface ApiDebugLocationState {
  endpoint?: ApiEndpoint;
}

const methodOptions: Array<{ label: HttpMethod; value: HttpMethod }> = [
  { label: 'GET', value: 'GET' },
  { label: 'POST', value: 'POST' },
  { label: 'PUT', value: 'PUT' },
  { label: 'DELETE', value: 'DELETE' },
  { label: 'PATCH', value: 'PATCH' },
];

const methodColors: Record<HttpMethod, string> = {
  GET: 'blue',
  POST: 'green',
  PUT: 'orange',
  DELETE: 'red',
  PATCH: 'purple',
};

function createRow(key = '', value = '', enabled = true): KeyValueRow {
  return {
    id: `${Date.now()}-${Math.random()}`,
    key,
    value,
    enabled,
  };
}

function objectToRows(value?: Record<string, unknown> | null) {
  const entries = Object.entries(value || {});
  return entries.length > 0 ? entries.map(([key, item]) => createRow(key, String(item), true)) : [createRow()];
}

function endpointHeadersToRows(endpoint?: ApiEndpoint) {
  return objectToRows({
    ...(endpoint?.content_type ? { 'Content-Type': endpoint.content_type } : {}),
    ...(endpoint?.headers || {}),
  });
}

function rowsToObject(rows: KeyValueRow[]) {
  return rows.reduce<Record<string, string>>((acc, row) => {
    if (row.enabled && row.key.trim()) {
      acc[row.key.trim()] = row.value;
    }
    return acc;
  }, {});
}

function formatJson(value: unknown) {
  return JSON.stringify(value, null, 2);
}

function normalizeResponseBody(value: unknown) {
  if (value === undefined || value === null) {
    return '';
  }
  if (typeof value === 'string') {
    try {
      return formatJson(JSON.parse(value));
    } catch {
      return value;
    }
  }
  return formatJson(value);
}

export default function ApiDebug() {
  const location = useLocation();
  const state = location.state as ApiDebugLocationState | null;
  const endpoint = state?.endpoint;
  const [form] = Form.useForm<DebugFormValues>();
  const [headers, setHeaders] = useState<KeyValueRow[]>([createRow('Content-Type', 'application/json')]);
  const [queryParams, setQueryParams] = useState<KeyValueRow[]>([createRow()]);
  const [sending, setSending] = useState(false);
  const [response, setResponse] = useState<DebugSendResult | null>(null);

  useEffect(() => {
    form.setFieldsValue({
      method: endpoint?.method || 'GET',
      url: endpoint?.url || endpoint?.path || '',
      timeout: 30,
      body: formatJson(endpoint?.body || {}),
    });
    setHeaders(endpointHeadersToRows(endpoint));
    setQueryParams(objectToRows(endpoint?.query_params));
  }, [endpoint, form]);

  const updateRow = (
    rows: KeyValueRow[],
    setRows: (rows: KeyValueRow[]) => void,
    id: string,
    field: keyof KeyValueRow,
    value: string | boolean,
  ) => {
    setRows(rows.map((row) => (row.id === id ? { ...row, [field]: value } : row)));
  };

  const createColumns = (
    rows: KeyValueRow[],
    setRows: (rows: KeyValueRow[]) => void,
  ): ColumnsType<KeyValueRow> => [
    {
      title: 'Enable',
      dataIndex: 'enabled',
      width: 90,
      render: (enabled: boolean, row) => (
        <Select
          value={enabled}
          options={[
            { label: 'On', value: true },
            { label: 'Off', value: false },
          ]}
          onChange={(value) => updateRow(rows, setRows, row.id, 'enabled', value)}
        />
      ),
    },
    {
      title: 'Key',
      dataIndex: 'key',
      render: (value: string, row) => (
        <Input value={value} onChange={(event) => updateRow(rows, setRows, row.id, 'key', event.target.value)} />
      ),
    },
    {
      title: 'Value',
      dataIndex: 'value',
      render: (value: string, row) => (
        <Input value={value} onChange={(event) => updateRow(rows, setRows, row.id, 'value', event.target.value)} />
      ),
    },
    {
      title: '',
      width: 80,
      render: (_, row) => (
        <Button
          danger
          type="link"
          onClick={() => setRows(rows.length > 1 ? rows.filter((item) => item.id !== row.id) : [createRow()])}
        >
          删除
        </Button>
      ),
    },
  ];

  const headerColumns = useMemo(() => createColumns(headers, setHeaders), [headers]);
  const queryColumns = useMemo(() => createColumns(queryParams, setQueryParams), [queryParams]);

  const prettyBody = () => {
    const body = form.getFieldValue('body') || '';
    try {
      form.setFieldValue('body', formatJson(JSON.parse(body || '{}')));
    } catch {
      message.error('Body 不是合法 JSON');
    }
  };

  const minifyBody = () => {
    const body = form.getFieldValue('body') || '';
    try {
      form.setFieldValue('body', JSON.stringify(JSON.parse(body || '{}')));
    } catch {
      message.error('Body 不是合法 JSON');
    }
  };

  const clearBody = () => {
    form.setFieldValue('body', '{}');
  };

  const resetRequest = () => {
    form.setFieldsValue({
      method: endpoint?.method || 'GET',
      url: endpoint?.url || endpoint?.path || '',
      timeout: 30,
      body: formatJson(endpoint?.body || {}),
    });
    setHeaders(endpointHeadersToRows(endpoint));
    setQueryParams(objectToRows(endpoint?.query_params));
    setResponse(null);
  };

  const sendRequest = async () => {
    const values = await form.validateFields();
    let body: Record<string, unknown>;

    try {
      body = JSON.parse(values.body || '{}');
      if (body === null || Array.isArray(body) || typeof body !== 'object') {
        throw new Error('Body must be an object');
      }
    } catch {
      message.error('Body 必须是合法 JSON 对象');
      return;
    }

    setSending(true);
    try {
      const result = await sendDebugRequest({
        project_id: endpoint?.project_id || null,
        method: values.method,
        url: values.url,
        headers: rowsToObject(headers),
        query_params: rowsToObject(queryParams),
        body,
        body_type: 'json',
        timeout: values.timeout || 30,
      });
      setResponse(result.data);
      if (result.data.success) {
        message.success('请求发送成功');
      } else {
        message.error(result.data.error || '请求失败');
      }
    } catch {
      message.error('调试请求发送失败');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">接口调试</h1>
          <p className="page-subtitle">发送单个接口请求，并查看状态码、耗时、响应头和响应体。</p>
        </div>
        {endpoint && (
          <Tag color={methodColors[endpoint.method]}>
            {endpoint.method} {endpoint.name}
          </Tag>
        )}
      </div>

      <Row gutter={[16, 16]}>
        <Col xs={24} xl={12}>
          <Card bordered={false} title="请求配置">
            <Form<DebugFormValues> form={form} layout="vertical">
              <Space.Compact style={{ width: '100%' }}>
                <Form.Item name="method" style={{ width: 130 }} rules={[{ required: true }]}>
                  <Select options={methodOptions} />
                </Form.Item>
                <Form.Item name="url" style={{ width: '100%' }} rules={[{ required: true, message: '请输入 URL' }]}>
                  <Input placeholder="https://example.com/api/users" />
                </Form.Item>
              </Space.Compact>
              <Form.Item name="timeout" label="Timeout 秒" rules={[{ required: true, message: '请输入超时时间' }]}>
                <InputNumber min={1} max={300} style={{ width: 180 }} />
              </Form.Item>

              <Typography.Title level={5}>Headers</Typography.Title>
              <Table<KeyValueRow>
                rowKey="id"
                size="small"
                pagination={false}
                columns={headerColumns}
                dataSource={headers}
              />
              <Button style={{ marginTop: 8 }} onClick={() => setHeaders([...headers, createRow()])}>
                添加 Header
              </Button>

              <Typography.Title level={5} style={{ marginTop: 20 }}>
                Query Params
              </Typography.Title>
              <Table<KeyValueRow>
                rowKey="id"
                size="small"
                pagination={false}
                columns={queryColumns}
                dataSource={queryParams}
              />
              <Button style={{ marginTop: 8 }} onClick={() => setQueryParams([...queryParams, createRow()])}>
                添加 Query
              </Button>

              <Space style={{ marginTop: 20, marginBottom: 8 }}>
                <Typography.Title level={5} style={{ margin: 0 }}>
                  Body raw JSON
                </Typography.Title>
                <Button size="small" icon={<FormatPainterOutlined />} onClick={prettyBody}>
                  Pretty
                </Button>
                <Button size="small" icon={<CompressOutlined />} onClick={minifyBody}>
                  Minify
                </Button>
                <Button size="small" icon={<ClearOutlined />} onClick={clearBody}>
                  Clear
                </Button>
              </Space>
              <Form.Item name="body">
                <Input.TextArea rows={10} spellCheck={false} />
              </Form.Item>

              <Space>
                <Button type="primary" icon={<PlayCircleOutlined />} loading={sending} onClick={sendRequest}>
                  Send
                </Button>
                <Button icon={<ReloadOutlined />} disabled={sending} onClick={resetRequest}>
                  重置
                </Button>
              </Space>
            </Form>
          </Card>
        </Col>

        <Col xs={24} xl={12}>
          <Card bordered={false} title="响应结果">
            {!response && <Alert type="info" showIcon message="发送请求后将在这里展示响应。" />}
            {response && (
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                {!response.success && response.error && <Alert type="error" showIcon message={response.error} />}
                <Space wrap>
                  <Tag color={response.success ? 'green' : 'red'}>
                    Status {response.status_code ?? 'N/A'}
                  </Tag>
                  <Tag color="blue">{response.elapsed_time} ms</Tag>
                </Space>
                <div>
                  <Typography.Title level={5}>Response Headers</Typography.Title>
                  <Input.TextArea rows={8} value={formatJson(response.headers || {})} readOnly spellCheck={false} />
                </div>
                <div>
                  <Typography.Title level={5}>Response Body</Typography.Title>
                  <Input.TextArea
                    rows={18}
                    value={normalizeResponseBody(response.body)}
                    readOnly
                    spellCheck={false}
                  />
                </div>
              </Space>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
}
