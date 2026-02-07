import { useState, useEffect } from 'react'
import { Card, Spin, Alert, Button, Descriptions, Tag, Row, Col, Typography, Space } from 'antd'
import { DatabaseOutlined, HeartOutlined, ReloadOutlined } from '@ant-design/icons'
import { getHealth } from '../services/api'

const { Title, Paragraph } = Typography

function Home() {
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchHealth()
  }, [])

  const fetchHealth = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getHealth()
      setHealth(data)
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to connect to API')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Row gutter={[24, 24]} style={{ maxWidth: '900px', margin: '0 auto', paddingBottom: '40px' }}>
      <Col xs={24}>
        <Card>
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            <div>
              <Title level={2}>Welcome to Social Mood Analyzer</Title>
              <Paragraph>
                This platform analyzes social media comments and articles to provide insights into public sentiment, emotions, and trends.
              </Paragraph>
            </div>
          </Space>
        </Card>
      </Col>

      <Col xs={24}>
        <Card
          title={
            <Space>
              <DatabaseOutlined />
              <span>Backend Health Status</span>
            </Space>
          }
          extra={
            <Button
              type="primary"
              icon={<ReloadOutlined />}
              onClick={fetchHealth}
              loading={loading}
            >
              Refresh
            </Button>
          }
        >
          {loading && (
            <div style={{ textAlign: 'center', padding: '40px 20px' }}>
              <Spin size="large" />
            </div>
          )}

          {error && !loading && (
            <Alert
              message="Error"
              description={error}
              type="error"
              showIcon
              action={
                <Button size="small" type="text" onClick={fetchHealth}>
                  Retry
                </Button>
              }
              style={{ marginBottom: '20px' }}
            />
          )}

          {health && !loading && (
            <Descriptions column={1} bordered>
              <Descriptions.Item label="Status">
                <Tag color={health.status === 'ok' ? 'green' : 'red'}>
                  {health.status.toUpperCase()}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="Environment">
                {health.environment}
              </Descriptions.Item>
              <Descriptions.Item label="MongoDB">
                <Tag color={health.mongodb === 'connected' ? 'success' : 'error'}>
                  {health.mongodb.toUpperCase()}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="Uptime">
                {Math.round(health.uptime)}s
              </Descriptions.Item>
              <Descriptions.Item label="Timestamp">
                {new Date(health.timestamp).toLocaleString()}
              </Descriptions.Item>
            </Descriptions>
          )}
        </Card>
      </Col>
    </Row>
  )
}

export default Home
