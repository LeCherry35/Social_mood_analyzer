import { Space, Card, Typography, Tag, Divider, Row, Col, Progress } from 'antd';

function ThreadDetails({ thread }) {
  return (
    <Space direction="vertical" style={{ width: '100%' }} size="large">
        {thread.topics.map((topic, index) => (
          <Card key={topic.topic_id} size="small" style={{ background: '#fafafa' }}>
            <Space direction="vertical" style={{ width: '100%' }} size="middle">
              <div>
                <Space>
                  <Typography.Text strong>
                    {index + 1}. {topic.topic.replace(/_/g, ' ')}
                  </Typography.Text>
                  <Tag color="purple">{(topic.weight * 100).toFixed(0)}% Weight</Tag>
                </Space>
                <Divider style={{ margin: '8px 0' }} />
                <Row gutter={16}>
                  <Col span={8}>
                    <Typography.Text>
                      <strong>Target:</strong> {topic.target}
                    </Typography.Text>
                  </Col>
                  <Col span={8}>
                    <Typography.Text>
                      <strong>Polarization:</strong> {(topic.polarization_degree * 100).toFixed(0)}%
                    </Typography.Text>
                  </Col>
                  <Col span={8}>
                    <Typography.Text>
                      <strong>Conflict:</strong> {(topic.conflict_intensity * 100).toFixed(0)}%
                    </Typography.Text>
                  </Col>
                </Row>
              </div>

              <div>
                <Typography.Text strong>Categories</Typography.Text>
                <Space wrap style={{ marginTop: '8px' }}>
                  {topic.categories.map((cat, i) => (
                    <Tag key={i} color="blue">{cat}</Tag>
                  ))}
                </Space>
              </div>

              <div>
                <Typography.Text strong>Keywords</Typography.Text>
                <Space wrap style={{ marginTop: '8px' }}>
                  {topic.keywords.map((keyword, i) => (
                    <Tag key={i} color="orange">{keyword}</Tag>
                  ))}
                </Space>
              </div>

              <div>
                <Typography.Text strong>Emotions Detected</Typography.Text>
                <Divider style={{ margin: '8px 0' }} />
                {topic.emotions?.map((emotion, i) => (
                  <div key={i} style={{ marginBottom: '12px', paddingBottom: '12px', borderBottom: i < topic.emotions.length - 1 ? '1px solid #e0e0e0' : 'none' }}>
                    <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                      <Typography.Text strong>{emotion.emotion}</Typography.Text>
                      <Progress
                        type="circle"
                        percent={Math.round(emotion.intensity * 100)}
                        width={50}
                      />
                    </Space>
                    <Typography.Paragraph style={{ marginTop: '8px', marginBottom: 0, color: '#666' }}>
                      {emotion.description}
                    </Typography.Paragraph>
                  </div>
                ))}
              </div>

              <div>
                <Typography.Text strong>Communication Style</Typography.Text>
                <Divider style={{ margin: '8px 0' }} />
                <Row gutter={16}>
                  <Col span={12}>
                    <Typography.Text>Aggressive: {(topic.communication_style.aggressive * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.communication_style.aggressive * 100)} />
                  </Col>
                  <Col span={12}>
                    <Typography.Text>Ironic: {(topic.communication_style.ironic * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.communication_style.ironic * 100)} />
                  </Col>
                  <Col span={12}>
                    <Typography.Text>Constructive: {(topic.communication_style.constructive * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.communication_style.constructive * 100)} />
                  </Col>
                  <Col span={12}>
                    <Typography.Text>Passive: {(topic.communication_style.passive * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.communication_style.passive * 100)} />
                  </Col>
                </Row>
              </div>

              <div>
                <Typography.Text strong>Emotional Dimensions</Typography.Text>
                <Divider style={{ margin: '8px 0' }} />
                <Row gutter={16}>
                  <Col span={8}>
                    <Typography.Text>Valence: {(topic.vad.valence * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.vad.valence * 100)} strokeColor="#52c41a" />
                  </Col>
                  <Col span={8}>
                    <Typography.Text>Arousal: {(topic.vad.arousal * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.vad.arousal * 100)} strokeColor="#faad14" />
                  </Col>
                  <Col span={8}>
                    <Typography.Text>Dominance: {(topic.vad.dominance * 100).toFixed(0)}%</Typography.Text>
                    <Progress percent={Math.round(topic.vad.dominance * 100)} strokeColor="#1890ff" />
                  </Col>
                </Row>
              </div>

              {topic.competitor_mentions && topic.competitor_mentions.length > 0 && (
                <div>
                  <Typography.Text strong>Competitor Mentions</Typography.Text>
                  <Divider style={{ margin: '8px 0' }} />
                  {topic.competitor_mentions.map((competitor, i) => (
                    <div key={i} style={{ marginBottom: '8px', padding: '8px', background: '#f5f5f5', borderRadius: '4px' }}>
                      <Space>
                        <Typography.Text strong>{competitor.name}</Typography.Text>
                        <Tag color={competitor.sentiment === 'positive' ? 'green' : competitor.sentiment === 'negative' ? 'red' : 'blue'}>
                          {competitor.sentiment}
                        </Tag>
                        <Typography.Text type="secondary">{(competitor.share * 100).toFixed(0)}% share</Typography.Text>
                      </Space>
                    </div>
                  ))}
                </div>
              )}

              {(topic.switching_intent > 0 || topic.competitive_disadvantage_detected) && (
                <div>
                  <Typography.Text strong>Risk Indicators</Typography.Text>
                  <Divider style={{ margin: '8px 0' }} />
                  <Row gutter={16}>
                    <Col span={12}>
                      <Typography.Text>Switching Intent: {(topic.switching_intent * 100).toFixed(0)}%</Typography.Text>
                      <Progress
                        percent={Math.round(topic.switching_intent * 100)}
                        strokeColor={topic.switching_intent > 0.3 ? '#ff4d4f' : '#52c41a'}
                      />
                    </Col>
                    {topic.competitive_disadvantage_detected && (
                      <Col span={12}>
                        <Tag color="red" style={{ marginBottom: '8px' }}>
                          ⚠️ Competitive Disadvantage Detected
                        </Tag>
                      </Col>
                    )}
                  </Row>
                  {topic.churn_reasons && topic.churn_reasons.length > 0 && (
                    <div style={{ marginTop: '12px' }}>
                      <Typography.Text type="secondary" style={{ fontSize: '0.85em' }}>Churn reasons:</Typography.Text>
                      <Space wrap style={{ marginTop: '6px' }}>
                        {topic.churn_reasons.map((reason, i) => (
                          <Tag key={i} color="orange">{reason.replace(/_/g, ' ')}</Tag>
                        ))}
                      </Space>
                    </div>
                  )}
                </div>
              )}
            </Space>
          </Card>
        ))}
    </Space>
  );
}

export default ThreadDetails;
