import { Card, Row, Col, Typography, Input, Button, Space, DatePicker, Alert } from 'antd'
import { SendOutlined, DatabaseOutlined } from '@ant-design/icons'
import { useState } from 'react'
import { submitAnalysis } from '../services/api'

const { Title, Paragraph } = Typography

function Home() {
  const [request, setRequest] = useState('')
  const [dateRange, setDateRange] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSubmit = async () => {
    if (!request.trim()) {
      setError('Please enter a request')
      return
    }

    if (!dateRange || dateRange.length !== 2) {
      setError('Please select both start and end dates')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const result = await submitAnalysis(
        request,
        dateRange[0].format('YYYY-MM-DD'),
        dateRange[1].format('YYYY-MM-DD')
      )

      setResult(result)
      setRequest('')
      setDateRange(null)
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to submit request')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Row gutter={[24, 24]} style={{ maxWidth: '900px', margin: '0 auto', paddingBottom: '40px' }}>
      <Col xs={24}>
        <Card>
          <Space style={{ width: '100%' }} size="large">
            <div style={{ width: '100%' }}>
              <Title level={2}>Social Mood Analyzer</Title>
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
              <span>Enter your request</span>
            </Space>
          }>
          <Space orientation="vertical" style={{ width: '100%' }} size="middle">
            {error && (
              <Alert message={error} type="error" showIcon closable onClose={() => setError(null)} />
            )}

            {result && (
              <Alert
                message="Success"
                description={result.message}
                type="success"
                showIcon
                closable
                onClose={() => setResult(null)}
              />
            )}

            <Input
              placeholder="Type your request here..."
              value={request}
              onChange={(e) => setRequest(e.target.value)}
              onPressEnter={handleSubmit}
              disabled={loading}
              style={{ height: '40px' }}
            />
            <DatePicker.RangePicker
              style={{ width: '100%', height: '40px' }}
              placeholder={['Start date', 'End date']}
              value={dateRange}
              onChange={setDateRange}
              disabled={loading}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSubmit}
              loading={loading}
              disabled={loading}
              block
              style={{ height: '40px' }}
            >
              {loading ? 'Processing...' : 'Start research'}
            </Button>
          </Space>
        </Card>
      </Col>
    </Row>
  )
}

export default Home
