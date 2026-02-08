import { Card, Row, Typography, Select, Divider, Collapse, Pagination, Space, Tag } from 'antd';
import SentimentChart from './SentimentChart';
import ThreadDetails from './ThreadDetails';

function ThreadAnalysis({
  currentPage,
  setCurrentPage,
  totalThreads,
  pageSize,
  setPageSize,
  moodTrendData,
  paginatedData,
  startIdx
}) {
  return (
    <Card style={{ marginTop: '30px' }}>
      <Row justify="space-between" align="middle" style={{ marginBottom: '16px' }}>
        <div>
          <Typography.Title level={3} style={{ margin: 0 }}>Individual Comment Thread Analysis</Typography.Title>
          <Typography.Paragraph type="secondary" style={{ margin: '4px 0 0 0' }}>
            Page {currentPage} of {Math.ceil(totalThreads / pageSize) || 1} - Click to expand for details
          </Typography.Paragraph>
        </div>
        <Select
          value={pageSize}
          onChange={setPageSize}
          style={{ width: 120 }}
        >
          <Select.Option value={5}>5 per page</Select.Option>
          <Select.Option value={7}>7 per page</Select.Option>
          <Select.Option value={10}>10 per page</Select.Option>
          <Select.Option value={25}>25 per page</Select.Option>
          <Select.Option value={50}>50 per page</Select.Option>
        </Select>
      </Row>
      <Divider style={{ margin: '16px 0' }} />

      <SentimentChart moodTrendData={moodTrendData} />

      <Collapse
        items={paginatedData.map((thread, threadIndex) => ({
          key: thread.id,
          label: (
            <Space>
              <Typography.Text strong>
                #{startIdx + threadIndex + 1}. {thread.dominant_topic.replace(/_/g, ' ')}
              </Typography.Text>
              <Tag color={thread.trust_level > 0.6 ? 'green' : 'orange'}>
                Trust: {(thread.trust_level * 100).toFixed(0)}%
              </Tag>
              <Tag color={thread.mood.positive > thread.mood.negative ? 'blue' : 'red'}>
                {thread.mood.positive > thread.mood.negative ? '😊 Positive' : '😟 Negative'}
              </Tag>
              <Tag>{thread.topics.length} topics</Tag>
            </Space>
          ),
          children: (
            <ThreadDetails
              thread={thread}
              threadIndex={threadIndex}
              startIdx={startIdx}
            />
          )
        }))}
      />

      <div style={{ marginTop: '24px', textAlign: 'center' }}>
        <Pagination
          current={currentPage}
          pageSize={pageSize}
          total={totalThreads}
          onChange={setCurrentPage}
          showSizeChanger={false}
          style={{ display: 'inline-block' }}
        />
      </div>
    </Card>
  );
}

export default ThreadAnalysis;
