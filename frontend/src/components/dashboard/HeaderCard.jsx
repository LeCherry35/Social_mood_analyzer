import { Card, Typography } from 'antd';

function HeaderCard({ requestInfo, totalThreads, topicsCount }) {
  return (
    <Card style={{ marginBottom: '30px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white', border: 'none' }}>
      {requestInfo && requestInfo.query && (
        <Typography.Title level={2} style={{ color: 'white', margin: '0 0 16px 0' }}>
          {requestInfo.query}
        </Typography.Title>
      )}
      <Typography.Paragraph style={{ color: 'rgba(255, 255, 255, 0.9)', marginTop: '10px', marginBottom: 0 }}>
        Analyzing {totalThreads} comment threads across {topicsCount} topics - Comprehensive sentiment and engagement analysis
      </Typography.Paragraph>
    </Card>
  );
}

export default HeaderCard;
