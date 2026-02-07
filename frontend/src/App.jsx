import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom'
import { ConfigProvider, Layout, Menu } from 'antd'
import { HomeOutlined, BarChartOutlined, HeartOutlined } from '@ant-design/icons'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import Health from './pages/Health'

const { Header, Content, Footer } = Layout

const theme = {
  token: {
    colorPrimary: '#667eea',
    colorSuccess: '#00C49F',
    colorWarning: '#FFBB28',
    colorError: '#FF8042',
    borderRadius: 8,
  },
}

function AppContent() {
  const location = useLocation()

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: 'Home',
      onClick: () => window.location.href = '/'
    },
    {
      key: '/dashboard',
      icon: <BarChartOutlined />,
      label: 'Dashboard',
      onClick: () => window.location.href = '/dashboard'
    },
    {
      key: '/health',
      icon: <HeartOutlined />,
      label: 'Health',
      onClick: () => window.location.href = '/health'
    }
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header
        style={{
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          paddingInline: '50px',
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)'
        }}
      >
        <h1 style={{ color: 'white', margin: 0, fontSize: '1.5rem' }}>Social Mood Analyzer</h1>
        <Menu
          theme="dark"
          mode="horizontal"
          selectedKeys={[location.pathname]}
          items={menuItems}
          style={{
            background: 'transparent',
            border: 'none',
            color: 'white'
          }}
        />
      </Header>

      <Content style={{ padding: '0 50px', marginTop: '20px' }}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/health" element={<Health />} />
        </Routes>
      </Content>

      <Footer style={{ textAlign: 'center', marginTop: '50px' }}>
        Social Mood Analyzer ©2026
      </Footer>
    </Layout>
  )
}

function App() {
  return (
    <ConfigProvider theme={theme}>
      <Router>
        <AppContent />
      </Router>
    </ConfigProvider>
  )
}

export default App
