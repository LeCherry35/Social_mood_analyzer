import { Card, Row, Col, Typography, Input, Button, Space, DatePicker } from 'antd'
import { SendOutlined, DatabaseOutlined } from '@ant-design/icons'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { submitAnalysis } from '../services/api'
import { showSuccess, showError } from '../services/notification'

const { Title, Paragraph } = Typography

function Home() {
  const navigate = useNavigate()
  const [request, setRequest] = useState('')
  const [dateRange, setDateRange] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async () => {
    if (!request.trim()) {
      showError('Invalid Input', 'Please enter a request')
      return
    }

    if (!dateRange || dateRange.length !== 2) {
      showError('Invalid Dates', 'Please select both start and end dates')
      return
    }

    setLoading(true)

    try {
      await submitAnalysis(
        request,
        dateRange[0].format('YYYY-MM-DD'),
        dateRange[1].format('YYYY-MM-DD')
      )

      showSuccess('Success', 'The survey has started and will process in the background')
      setRequest('')
      setDateRange(null)

      // Redirect to dashboard after successful request
      navigate('/dashboard')
    } catch (err) {
      showError('Error', err.response?.data?.message || err.message || 'Failed to submit request')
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
