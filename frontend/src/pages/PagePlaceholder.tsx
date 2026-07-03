import { Card, Empty, Space, Tag, Typography } from 'antd';

interface PagePlaceholderProps {
  title: string;
  description: string;
  tags?: string[];
}

export default function PagePlaceholder({ title, description, tags = [] }: PagePlaceholderProps) {
  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">{title}</h1>
          <p className="page-subtitle">{description}</p>
        </div>
        <Space wrap>
          {tags.map((tag) => (
            <Tag color="blue" key={tag}>
              {tag}
            </Tag>
          ))}
        </Space>
      </div>
      <Card bordered={false}>
        <Empty
          image={Empty.PRESENTED_IMAGE_SIMPLE}
          description={
            <Typography.Text type="secondary">
              当前为第一阶段占位页面，后续会接入列表、表单和执行能力。
            </Typography.Text>
          }
        />
      </Card>
    </div>
  );
}
