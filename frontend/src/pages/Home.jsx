import { Card, Row, Col, Typography, Input, Button, Space, DatePicker } from 'antd'
import { SendOutlined, DatabaseOutlined } from '@ant-design/icons'
import { useState } from 'react'

const { Title, Paragraph } = Typography

function Home() {
  const [request, setRequest] = useState('')
  const [dateRange, setDateRange] = useState(null)

  const handleSubmit = () => {
    if (request.trim()) {
      console.log('Request submitted:', {
        request,
        dateRange: dateRange ? [dateRange[0].format('YYYY-MM-DD'), dateRange[1].format('YYYY-MM-DD')] : null
      })
      // Handle request submission here
      setRequest('')
      setDateRange(null)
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
              <span>Enter your request below</span>
            </Space>
          }>
          <Space orientation="vertical" style={{ width: '100%' }} size="middle">
            <Input
              placeholder="Type your request here..."
              value={request}
              onChange={(e) => setRequest(e.target.value)}
              onPressEnter={handleSubmit}
              style={{ height: '40px' }}
            />
            <DatePicker.RangePicker
              style={{ width: '100%', height: '40px' }}
              placeholder={['Start date', 'End date']}
              value={dateRange}
              onChange={setDateRange}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSubmit}
              block
              style={{ height: '40px' }}
            >
              Submit
            </Button>
          </Space>
        </Card>
      </Col>
    </Row>
  )
}

export default Home
