import { Card, Col, Row, Statistic } from 'antd';

export default function Dashboard() {
  return (
    <div className="page-shell">
      <div>
        <h1 className="page-title">Dashboard 首页</h1>
        <p className="page-subtitle">接口自动化测试平台运行概览。</p>
      </div>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false}>
            <Statistic title="项目数" value={0} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false}>
            <Statistic title="接口数" value={0} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false}>
            <Statistic title="用例数" value={0} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card bordered={false}>
            <Statistic title="通过率" value={0} suffix="%" />
          </Card>
        </Col>
      </Row>
      <Card bordered={false} title="阶段说明">
        第一阶段完成前后端分离基础框架、路由菜单、统一响应、基础表结构、Docker Compose 编排。
      </Card>
    </div>
  );
}
