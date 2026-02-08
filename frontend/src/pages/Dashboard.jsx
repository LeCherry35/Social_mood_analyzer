import { useState } from 'react';
import { mockAnalyticsData } from '../data/mockAnalytics';
import {
  BarChart, Bar, PieChart, Pie,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, Cell, ResponsiveContainer
} from 'recharts';
import { Card, Row, Col, Statistic, Collapse, Tag, Progress, Space, Divider, Typography } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined } from '@ant-design/icons';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

function Dashboard() {
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);

  // Calculate aggregate metrics across all threads
  const totalThreads = mockAnalyticsData.length;

  const avgTrustLevel = mockAnalyticsData.reduce((sum, item) => sum + item.trust_level, 0) / totalThreads;

  const avgMood = {
    positive: mockAnalyticsData.reduce((sum, item) => sum + item.mood.positive, 0) / totalThreads,
    neutral: mockAnalyticsData.reduce((sum, item) => sum + item.mood.neutral, 0) / totalThreads,
    negative: mockAnalyticsData.reduce((sum, item) => sum + item.mood.negative, 0) / totalThreads
  };

  // Aggregate all topics across threads
  const allTopics = {};
  mockAnalyticsData.forEach(thread => {
    thread.topics.forEach(topic => {
      if (!allTopics[topic.topic]) {
        allTopics[topic.topic] = { count: 0, totalWeight: 0, avgIntensity: 0, intensityCount: 0 };
      }
      allTopics[topic.topic].count++;
      allTopics[topic.topic].totalWeight += topic.weight;

      topic.emotions.forEach(emotion => {
        allTopics[topic.topic].avgIntensity += emotion.intensity;
        allTopics[topic.topic].intensityCount++;
      });
    });
  });

  // Prepare topic frequency data for chart
  const topicFrequencyData = Object.entries(allTopics)
    .map(([topic, data]) => ({
      topic: topic.replace(/_/g, ' '),
      count: data.count,
      avgWeight: parseFloat((data.totalWeight / data.count * 100).toFixed(1)),
      avgIntensity: parseFloat((data.avgIntensity / data.intensityCount * 100).toFixed(1))
    }))
    .sort((a, b) => b.count - a.count);

  // Prepare mood data for trend chart
  const moodTrendData = mockAnalyticsData.map((item, index) => ({
    thread: `T${index + 1}`,
    positive: parseFloat((item.mood.positive * 100).toFixed(1)),
    neutral: parseFloat((item.mood.neutral * 100).toFixed(1)),
    negative: parseFloat((item.mood.negative * 100).toFixed(1)),
    trust: parseFloat((item.trust_level * 100).toFixed(1))
  }));

  // Aggregate countries across all threads
  const aggregatedCountries = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread.countries).forEach(([country, value]) => {
      if (!aggregatedCountries[country]) aggregatedCountries[country] = 0;
      aggregatedCountries[country] += value;
    });
  });
  const countryData = Object.entries(aggregatedCountries)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Aggregate languages across all threads
  const aggregatedLanguages = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread.languages).forEach(([lang, value]) => {
      if (!aggregatedLanguages[lang]) aggregatedLanguages[lang] = 0;
      aggregatedLanguages[lang] += value;
    });
  });
  const languageData = Object.entries(aggregatedLanguages)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Aggregate stance distribution across all topics
  const aggregatedStance = { support: 0, oppose: 0, neutral: 0, indifferent: 0 };
  let stanceCount = 0;
  mockAnalyticsData.forEach(thread => {
    thread.topics.forEach(topic => {
      aggregatedStance.support += topic.stance_distribution.support;
      aggregatedStance.oppose += topic.stance_distribution.oppose;
      aggregatedStance.neutral += topic.stance_distribution.neutral;
      aggregatedStance.indifferent += topic.stance_distribution.indifferent;
      stanceCount++;
    });
  });
  const stanceData = [
    {
      category: 'Overall',
      support: parseFloat((aggregatedStance.support / stanceCount * 100).toFixed(1)),
      oppose: parseFloat((aggregatedStance.oppose / stanceCount * 100).toFixed(1)),
      neutral: parseFloat((aggregatedStance.neutral / stanceCount * 100).toFixed(1)),
      indifferent: parseFloat((aggregatedStance.indifferent / stanceCount * 100).toFixed(1))
    }
  ];

  return (
    <div style={{ padding: '0 0 40px 0' }}>
      <Card style={{ marginBottom: '30px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white', border: 'none' }}>
        <Typography.Title level={2} style={{ color: 'white', margin: 0 }}>
          Apple Product Discussion - Aggregate Sentiment Analysis
        </Typography.Title>
        <Typography.Paragraph style={{ color: 'rgba(255, 255, 255, 0.9)', marginTop: '10px', marginBottom: 0 }}>
          Analyzing {totalThreads} comment threads discussing various Apple topics
        </Typography.Paragraph>
      </Card>

      {/* Aggregate Metrics */}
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
              value={Object.keys(allTopics).length}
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
              title="Overall Sentiment"
              value={avgMood.positive > avgMood.negative ? 'Positive' : 'Negative'}
              styles={{ content: { color: avgMood.positive > avgMood.negative ? '#00C49F' : '#FF8042' } }}
            />
            <div style={{ marginTop: '10px', fontSize: '0.9rem', color: '#666' }}>
              {(Math.max(avgMood.positive, avgMood.negative) * 100).toFixed(0)}% average sentiment
            </div>
          </Card>
        </Col>
      </Row>

      {/* Charts Grid */}
      <Row gutter={[16, 16]} style={{ marginBottom: '30px' }}>
        {/* Topic Frequency Across All Threads */}
        <Col xs={24}>
          <Card title="Topic Frequency Across All Comment Threads">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={topicFrequencyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="topic" angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="count" fill="#667eea" name="Times Mentioned" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Sentiment Trend Across Threads */}
        <Col xs={24}>
          <Card title="Sentiment Distribution Across Comment Threads">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={moodTrendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="thread" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="positive" fill="#00C49F" name="Positive %" />
                <Bar dataKey="neutral" fill="#FFBB28" name="Neutral %" />
                <Bar dataKey="negative" fill="#FF8042" name="Negative %" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Country Distribution */}
        <Col xs={24} sm={12}>
          <Card title="Geographic Distribution">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={countryData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {countryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Language Distribution */}
        <Col xs={24} sm={12}>
          <Card title="Language Distribution">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={languageData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {languageData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Aggregate Stance Distribution */}
        <Col xs={24} sm={12}>
          <Card title="Overall Stance Distribution">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={[
                    { name: 'Support', value: stanceData[0].support },
                    { name: 'Oppose', value: stanceData[0].oppose },
                    { name: 'Neutral', value: stanceData[0].neutral },
                    { name: 'Indifferent', value: stanceData[0].indifferent }
                  ]}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={80}
                  dataKey="value"
                >
                  {[0, 1, 2, 3].map((index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Individual Thread Analysis */}
      <Card style={{ marginTop: '30px' }}>
        <Typography.Title level={3}>Individual Comment Thread Analysis</Typography.Title>
        <Typography.Paragraph type="secondary">
          Click on any thread to expand and see detailed analysis
        </Typography.Paragraph>
        <Divider style={{ margin: '16px 0' }} />

        <Collapse
          items={mockAnalyticsData.map((thread, threadIndex) => ({
            key: thread.id,
            label: (
              <Space>
                <Typography.Text strong>
                  Thread {threadIndex + 1}: {thread.dominant_topic.replace(/_/g, ' ')}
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
                        {topic.emotions.map((emotion, i) => (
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
                    </Space>
                  </Card>
                ))}
              </Space>
            ),
          }))}
        />
      </Card>
    </div>
  );
}

export default Dashboard;
