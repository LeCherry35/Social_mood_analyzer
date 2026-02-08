import { Row, Col, Card, Statistic } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined, WarningOutlined } from '@ant-design/icons';

function AggregateMetrics({ avgTrustLevel, totalThreads, topicsCount, avgSwitchingIntent }) {
  return (
    <Row gutter={[16, 16]} style={{ marginBottom: '30px' }}>
      <Col xs={24} sm={12} lg={6}>
        <Card>
          <Statistic
            title="Average Trust Level"
            value={avgTrustLevel * 100}
            precision={0}
            suffix="%"
            prefix={avgTrustLevel > 0.6 ? <ArrowUpOutlined style={{ color: '#00C49F' }} /> : <ArrowDownOutlined style={{ color: '#FF8042' }} />}
            styles={{ content: { color: avgTrustLevel > 0.6 ? '#00C49F' : '#FF8042' } }}
          />
          <div style={{ marginTop: '10px', fontSize: '0.9rem', color: '#666' }}>
            {avgTrustLevel > 0.6 ? 'High' : avgTrustLevel > 0.4 ? 'Medium' : 'Low'} trust across threads
          </div>
        </Card>
      </Col>
      <Col xs={24} sm={12} lg={6}>
        <Card>
          <Statistic
            title="Total Comment Threads"
            value={totalThreads}
            styles={{ content: { color: '#667eea' } }}
          />
          <div style={{ marginTop: '10px', fontSize: '0.9rem', color: '#666' }}>
            Analyzed discussions
          </div>
        </Card>
      </Col>
      <Col xs={24} sm={12} lg={6}>
        <Card>
          <Statistic
            title="Unique Topics"
            value={topicsCount}
            styles={{ content: { color: '#667eea' } }}
          />
          <div style={{ marginTop: '10px', fontSize: '0.9rem', color: '#666' }}>
            Discussion themes identified
          </div>
        </Card>
      </Col>
      <Col xs={24} sm={12} lg={6}>
        <Card>
          <Statistic
            title="Switching Intent"
            value={parseFloat((avgSwitchingIntent * 100).toFixed(0))}
            precision={0}
            suffix="%"
            prefix={avgSwitchingIntent > 0.3 ? <WarningOutlined style={{ color: '#FF8042' }} /> : <ArrowUpOutlined style={{ color: '#00C49F' }} />}
            styles={{ content: { color: avgSwitchingIntent > 0.3 ? '#FF8042' : '#00C49F' } }}
          />
          <div style={{ marginTop: '10px', fontSize: '0.9rem', color: '#666' }}>
            Avg across topics
          </div>
        </Card>
      </Col>
    </Row>
  );
}

export default AggregateMetrics;
