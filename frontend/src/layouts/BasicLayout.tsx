import {
  ApiOutlined,
  AppstoreOutlined,
  BarsOutlined,
  ClockCircleOutlined,
  DashboardOutlined,
  DatabaseOutlined,
  ExperimentOutlined,
  FileSearchOutlined,
  FolderOpenOutlined,
  FunctionOutlined,
  OrderedListOutlined,
} from '@ant-design/icons';
import { Layout, Menu, Typography } from 'antd';
import type { MenuProps } from 'antd';
import { Outlet, useLocation, useNavigate } from 'react-router-dom';

const { Header, Sider, Content } = Layout;

const menuItems: MenuProps['items'] = [
  { key: '/dashboard', icon: <DashboardOutlined />, label: 'Dashboard 首页' },
  { key: '/projects', icon: <FolderOpenOutlined />, label: '项目管理' },
  { key: '/apis', icon: <ApiOutlined />, label: '接口管理' },
  { key: '/cases', icon: <ExperimentOutlined />, label: '用例管理' },
  { key: '/collections', icon: <BarsOutlined />, label: '测试集合' },
  { key: '/reports', icon: <FileSearchOutlined />, label: '测试报告' },
  { key: '/environments', icon: <DatabaseOutlined />, label: '环境管理' },
  { key: '/hooks', icon: <FunctionOutlined />, label: 'Hook 管理' },
  { key: '/schedules', icon: <ClockCircleOutlined />, label: '任务调度' },
  { key: '/queues', icon: <OrderedListOutlined />, label: '执行队列' },
];

export default function BasicLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider breakpoint="lg" collapsedWidth="0" width={240}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            height: 64,
            padding: '0 20px',
            color: '#fff',
          }}
        >
          <AppstoreOutlined style={{ fontSize: 24 }} />
          <Typography.Text strong style={{ color: '#fff', fontSize: 16 }}>
            API 自动化平台
          </Typography.Text>
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            height: 64,
            padding: '0 24px',
            background: '#fff',
            borderBottom: '1px solid #eef0f4',
          }}
        >
          <Typography.Title level={4} style={{ margin: 0 }}>
            企业级接口自动化测试平台
          </Typography.Title>
          <Typography.Text type="secondary">第一阶段基础框架</Typography.Text>
        </Header>
        <Content style={{ padding: 24 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
