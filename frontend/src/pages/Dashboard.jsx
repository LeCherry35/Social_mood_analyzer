import { useState, useEffect } from 'react';
import { getAnalytics, getRequestInfo } from '../services/api';
import {
  BarChart, Bar, PieChart, Pie, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, Cell, ResponsiveContainer
} from 'recharts';
import { Card, Row, Col, Statistic, Collapse, Tag, Progress, Space, Divider, Typography, Alert, Pagination, Input, Select, Button } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined, WarningOutlined, ExclamationCircleOutlined } from '@ant-design/icons';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

function Dashboard() {
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);
  const [analyticsData, setAnalyticsData] = useState([]);
  const [requestInfo, setRequestInfo] = useState(null);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(7);
  const [searchDominantTopic, setSearchDominantTopic] = useState('');
  const [filterTrustLevel, setFilterTrustLevel] = useState(null);
  const [filterSentiment, setFilterSentiment] = useState(null);

  // Fetch request info once on component mount
  useEffect(() => {
    const fetchRequestInfo = async () => {
      try {
        const requestInfoResponse = await getRequestInfo().catch(() => null);
        setRequestInfo(requestInfoResponse);
      } catch (err) {
        console.error('Failed to fetch request info:', err);
      }
    };

    fetchRequestInfo();
  }, []);

  // Fetch analytics data continuously (data comes in portions)
  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setError(null);
        const analyticsResponse = await getAnalytics();
        setAnalyticsData(Array.isArray(analyticsResponse) ? analyticsResponse : analyticsResponse.data || []);
      } catch (err) {
        console.error('Failed to fetch analytics:', err);
        setError(err.message || 'Failed to load analytics data');
        setAnalyticsData([]);
      }
    };

    // Initial fetch
    fetchAnalytics();

    // Set up polling - fetch every 5 seconds continuously (data comes in portions)
    const pollInterval = setInterval(() => {
      if (!error) {
        fetchAnalytics();
      }
    }, 5000);

    // Cleanup interval on unmount
    return () => clearInterval(pollInterval);
  }, [error]);

  // Handle error state
  if (error) {
    return (
      <div style={{ padding: '20px' }}>
        <Alert
          message="Error Loading Analytics"
          description={error}
          type="error"
          showIcon
          icon={<ExclamationCircleOutlined />}
        />
      </div>
    );
  }

  if (analyticsData.length === 0) {
    return (
      <div style={{ padding: '20px' }}>
        <Alert
          message="No Data Available Yet"
          description="Your survey is processing in the background. Analytics data will appear here once the analysis is complete."
          type="info"
          showIcon
        />
      </div>
    );
  }

  const mockAnalyticsData = analyticsData;

  // Filter data based on user selections
  const filteredData = mockAnalyticsData.filter(thread => {
    const matchesTopic = !searchDominantTopic ||
      thread.dominant_topic.toLowerCase().includes(searchDominantTopic.toLowerCase());
    const matchesTrust = filterTrustLevel === null ||
      (filterTrustLevel === 'high' && thread.trust_level > 0.6) ||
      (filterTrustLevel === 'medium' && thread.trust_level >= 0.4 && thread.trust_level <= 0.6) ||
      (filterTrustLevel === 'low' && thread.trust_level < 0.4);
    const matchesSentiment = filterSentiment === null ||
      (filterSentiment === 'positive' && thread.mood.positive > thread.mood.negative) ||
      (filterSentiment === 'negative' && thread.mood.negative > thread.mood.positive) ||
      (filterSentiment === 'neutral' && thread.mood.neutral > Math.max(thread.mood.positive, thread.mood.negative));

    return matchesTopic && matchesTrust && matchesSentiment;
  });

  // Pagination
  const totalThreads = filteredData.length;
  const startIdx = (currentPage - 1) * pageSize;
  const paginatedData = filteredData.slice(startIdx, startIdx + pageSize);

  // For aggregations, use ALL data (not just paginated) to show overall insights
  const mockAnalyticsDataForAggregation = mockAnalyticsData;

  const avgTrustLevel = mockAnalyticsDataForAggregation.length > 0
    ? mockAnalyticsDataForAggregation.reduce((sum, item) => sum + item.trust_level, 0) / mockAnalyticsDataForAggregation.length
    : 0;

  const avgMood = {
    positive: mockAnalyticsDataForAggregation.length > 0
      ? mockAnalyticsDataForAggregation.reduce((sum, item) => sum + item.mood.positive, 0) / mockAnalyticsDataForAggregation.length
      : 0,
    neutral: mockAnalyticsDataForAggregation.length > 0
      ? mockAnalyticsDataForAggregation.reduce((sum, item) => sum + item.mood.neutral, 0) / mockAnalyticsDataForAggregation.length
      : 0,
    negative: mockAnalyticsDataForAggregation.length > 0
      ? mockAnalyticsDataForAggregation.reduce((sum, item) => sum + item.mood.negative, 0) / mockAnalyticsDataForAggregation.length
      : 0
  };

  // Aggregate all topics across threads (use all data for true distribution)
  const allTopics = {};
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      if (!allTopics[topic.topic]) {
        allTopics[topic.topic] = { count: 0, totalWeight: 0, avgIntensity: 0, intensityCount: 0 };
      }
      allTopics[topic.topic].count++;
      allTopics[topic.topic].totalWeight += topic.weight;

      topic?.emotions?.forEach(emotion => {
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

  // Prepare mood data for paginated threads - will display with bottom pagination
  const moodTrendData = paginatedData.map((item, index) => ({
    id: item.id,
    thread: `#${startIdx + index + 1}`,
    dominant_topic: item.dominant_topic.replace(/_/g, ' '),
    positive: parseFloat((item.mood.positive * 100).toFixed(1)),
    neutral: parseFloat((item.mood.neutral * 100).toFixed(1)),
    negative: parseFloat((item.mood.negative * 100).toFixed(1)),
    trust: parseFloat((item.trust_level * 100).toFixed(1))
  }));

  // Aggregate countries across all threads
  const aggregatedCountries = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread?.countries || {}).forEach(([country, value]) => {
      if (!aggregatedCountries[country]) aggregatedCountries[country] = 0;
      aggregatedCountries[country] += value;
    });
  });
  const allCountriesData = Object.entries(aggregatedCountries)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Group countries: show top 5, group rest as "Others"
  const countryDataForChart = (() => {
    const top5 = allCountriesData.slice(0, 5);
    const others = allCountriesData.slice(5);
    const othersSum = others.reduce((sum, item) => sum + item.value, 0);
    return othersSum > 0 ? [...top5, { name: 'Others', value: parseFloat(othersSum.toFixed(1)) }] : top5;
  })();

  // Aggregate languages across all threads
  const aggregatedLanguages = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread?.languages || {}).forEach(([lang, value]) => {
      if (!aggregatedLanguages[lang]) aggregatedLanguages[lang] = 0;
      aggregatedLanguages[lang] += value;
    });
  });
  const allLanguagesData = Object.entries(aggregatedLanguages)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Group languages: show top 5, group rest as "Others"
  const languageDataForChart = (() => {
    const top5 = allLanguagesData.slice(0, 5);
    const others = allLanguagesData.slice(5);
    const othersSum = others.reduce((sum, item) => sum + item.value, 0);
    return othersSum > 0 ? [...top5, { name: 'Others', value: parseFloat(othersSum.toFixed(1)) }] : top5;
  })();

  // Limit topics to top 15 for visualization
  const topTopicsData = topicFrequencyData.slice(0, 15);

  // Aggregate stance distribution across all topics (use all data)
  const aggregatedStance = { support: 0, oppose: 0, neutral: 0, indifferent: 0 };
  let stanceCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedStance.support += topic?.stance_distribution?.support || 0;
      aggregatedStance.oppose += topic?.stance_distribution?.oppose || 0;
      aggregatedStance.neutral += topic?.stance_distribution?.neutral || 0;
      aggregatedStance.indifferent += topic?.stance_distribution?.indifferent || 0;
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

  // Aggregate communication styles across all topics (use all data)
  const aggregatedCommunicationStyle = { aggressive: 0, ironic: 0, constructive: 0, passive: 0, positive: 0 };
  let communicationCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedCommunicationStyle.aggressive += topic?.communication_style?.aggressive || 0;
      aggregatedCommunicationStyle.ironic += topic?.communication_style?.ironic || 0;
      aggregatedCommunicationStyle.constructive += topic?.communication_style?.constructive || 0;
      aggregatedCommunicationStyle.passive += topic?.communication_style?.passive || 0;
      aggregatedCommunicationStyle.positive += topic?.communication_style?.positive || 0;
      communicationCount++;
    });
  });
  const communicationStyleData = [
    {
      name: 'Aggressive',
      value: parseFloat((aggregatedCommunicationStyle.aggressive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Ironic',
      value: parseFloat((aggregatedCommunicationStyle.ironic / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Constructive',
      value: parseFloat((aggregatedCommunicationStyle.constructive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Passive',
      value: parseFloat((aggregatedCommunicationStyle.passive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Positive',
      value: parseFloat((aggregatedCommunicationStyle.positive / communicationCount * 100).toFixed(1))
    }
  ];

  // Aggregate VAD (Valence, Arousal, Dominance) scores (use all data)
  const aggregatedVAD = { valence: 0, arousal: 0, dominance: 0 };
  let vadCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedVAD.valence += topic?.vad?.valence || 0;
      aggregatedVAD.arousal += topic?.vad?.arousal || 0;
      aggregatedVAD.dominance += topic?.vad?.dominance || 0;
      vadCount++;
    });
  });
  const vadData = [
    {
      dimension: 'Valence',
      score: parseFloat((aggregatedVAD.valence / vadCount * 100).toFixed(1))
    },
    {
      dimension: 'Arousal',
      score: parseFloat((aggregatedVAD.arousal / vadCount * 100).toFixed(1))
    },
    {
      dimension: 'Dominance',
      score: parseFloat((aggregatedVAD.dominance / vadCount * 100).toFixed(1))
    }
  ];

  // Aggregate competitor mentions (use all data)
  const competitorMentions = {};
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      topic?.competitor_mentions?.forEach(competitor => {
        if (!competitorMentions[competitor.name]) {
          competitorMentions[competitor.name] = { share: 0, sentiments: {} };
        }
        competitorMentions[competitor.name].share += competitor.share;
        competitorMentions[competitor.name].sentiments[competitor.sentiment] = (competitorMentions[competitor.name].sentiments[competitor.sentiment] || 0) + 1;
      });
    });
  });
  const competitorData = Object.entries(competitorMentions)
    .map(([name, data]) => ({
      name,
      share: parseFloat((data.share * 100).toFixed(1))
    }))
    .sort((a, b) => b.share - a.share);

  // Calculate switching intent and competitive disadvantages (use all data)
  let totalSwitchingIntent = 0;
  let switchingIntentCount = 0;
  let competitiveDisadvantageThreads = 0;
  const allChurnReasons = {};

  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      if (topic?.switching_intent > 0) {
        totalSwitchingIntent += topic.switching_intent;
        switchingIntentCount++;
      }
      if (topic?.competitive_disadvantage_detected) {
        competitiveDisadvantageThreads++;
        topic?.churn_reasons?.forEach(reason => {
          allChurnReasons[reason] = (allChurnReasons[reason] || 0) + 1;
        });
      }
    });
  });
  const avgSwitchingIntent = switchingIntentCount > 0 ? totalSwitchingIntent / switchingIntentCount : 0;
  const churnReasonsData = Object.entries(allChurnReasons)
    .map(([reason, count]) => ({
      reason: reason.replace(/_/g, ' '),
      count
    }))
    .sort((a, b) => b.count - a.count);

  return (
    <div style={{ padding: '0 0 40px 0' }}>
      <Card style={{ marginBottom: '30px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white', border: 'none' }}>
        {requestInfo && requestInfo.query && (
          <Typography.Title level={2} style={{ color: 'white', margin: '0 0 16px 0' }}>
            {requestInfo.query}
          </Typography.Title>
        )}
        <Typography.Paragraph style={{ color: 'rgba(255, 255, 255, 0.9)', marginTop: '10px', marginBottom: 0 }}>
          Analyzing {totalThreads} comment threads across {Object.keys(allTopics).length} topics - Comprehensive sentiment and engagement analysis
        </Typography.Paragraph>
      </Card>

      {/* Competitive Disadvantage Alert */}
      {competitiveDisadvantageThreads > 0 && (
        <Alert
          message="⚠️ Competitive Disadvantage Detected"
          description={`${competitiveDisadvantageThreads} topic(s) show competitive disadvantage with ${switchingIntentCount} mentions of switching intent. See churn analysis below.`}
          type="warning"
          showIcon
          icon={<WarningOutlined />}
          style={{ marginBottom: '20px' }}
          closable
        />
      )}

      {/* Filters Section */}
      <Card style={{ marginBottom: '20px', background: '#fafafa' }}>
        <Typography.Title level={5} style={{ marginTop: 0 }}>
          Filters & Search
        </Typography.Title>
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} lg={6}>
            <Input
              placeholder="Search by dominant topic..."
              value={searchDominantTopic}
              onChange={(e) => {
                setSearchDominantTopic(e.target.value);
                setCurrentPage(1);
              }}
            />
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Select
              placeholder="Filter by trust level"
              value={filterTrustLevel}
              onChange={(val) => {
                setFilterTrustLevel(val);
                setCurrentPage(1);
              }}
              allowClear
            >
              <Select.Option value="high">High (&gt;60%)</Select.Option>
              <Select.Option value="medium">Medium (40-60%)</Select.Option>
              <Select.Option value="low">Low (&lt;40%)</Select.Option>
            </Select>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Select
              placeholder="Filter by sentiment"
              value={filterSentiment}
              onChange={(val) => {
                setFilterSentiment(val);
                setCurrentPage(1);
              }}
              allowClear
            >
              <Select.Option value="positive">Positive</Select.Option>
              <Select.Option value="negative">Negative</Select.Option>
              <Select.Option value="neutral">Neutral</Select.Option>
            </Select>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Button
              block
              onClick={() => {
                setSearchDominantTopic('');
                setFilterTrustLevel(null);
                setFilterSentiment(null);
                setCurrentPage(1);
              }}
            >
              Clear Filters
            </Button>
          </Col>
        </Row>
        <div style={{ marginTop: '12px', color: '#666', fontSize: '0.9rem' }}>
          Showing {paginatedData.length} of {totalThreads} threads (from {mockAnalyticsDataForAggregation.length} total)
        </div>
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

      {/* Charts Grid */}
      <Row gutter={[16, 16]} style={{ marginBottom: '30px' }}>
        {/* Topic Frequency Across All Threads - Limited to Top 15 */}
        <Col xs={24}>
          <Card title={`Top 15 Topics (${allTopics.length ? Object.keys(allTopics).length : 0} unique total)`}>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={topTopicsData}>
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

        {/* Country Distribution */}
        <Col xs={24} sm={12}>
          <Card title={`Geographic Distribution (Top 5 + Others)`}>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={countryDataForChart}
                  cx="50%"
                  cy="50%"
                  labelLine={true}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {countryDataForChart.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `${value}%`} />
              </PieChart>
            </ResponsiveContainer>
            {/* Show all countries in a compact table */}
            {allCountriesData.length > 5 && (
              <div style={{ marginTop: '12px', fontSize: '0.85rem', maxHeight: '150px', overflowY: 'auto' }}>
                <Typography.Text strong style={{ display: 'block', marginBottom: '8px' }}>
                  All Countries:
                </Typography.Text>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4px' }}>
                  {allCountriesData.map((country, idx) => (
                    <div key={idx} style={{ color: '#666' }}>
                      <span style={{ fontWeight: 500 }}>{country.name}:</span> {country.value}%
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Card>
        </Col>

        {/* Language Distribution */}
        <Col xs={24} sm={12}>
          <Card title={`Language Distribution (Top 5 + Others)`}>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={languageDataForChart}
                  cx="50%"
                  cy="50%"
                  labelLine={true}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {languageDataForChart.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `${value}%`} />
              </PieChart>
            </ResponsiveContainer>
            {/* Show all languages in a compact table */}
            {allLanguagesData.length > 5 && (
              <div style={{ marginTop: '12px', fontSize: '0.85rem', maxHeight: '150px', overflowY: 'auto' }}>
                <Typography.Text strong style={{ display: 'block', marginBottom: '8px' }}>
                  All Languages:
                </Typography.Text>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4px' }}>
                  {allLanguagesData.map((lang, idx) => (
                    <div key={idx} style={{ color: '#666' }}>
                      <span style={{ fontWeight: 500 }}>{lang.name}:</span> {lang.value}%
                    </div>
                  ))}
                </div>
              </div>
            )}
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

        {/* Communication Style Breakdown */}
        <Col xs={24} sm={12}>
          <Card title="Communication Style Distribution">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={communicationStyleData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#667eea" name="%" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* VAD Scores */}
        <Col xs={24} sm={12}>
          <Card title="Emotional Dimensions (VAD)">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={vadData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="dimension" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="score" fill="#82CA9D" name="Score %" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Competitor Mentions */}
        {competitorData.length > 0 && (
          <Col xs={24} sm={12}>
            <Card title="Competitor Mentions">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={competitorData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="share" fill="#FFBB28" name="Share %" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        )}

        {/* Churn Reasons */}
        {churnReasonsData.length > 0 && (
          <Col xs={24} sm={12}>
            <Card title="Churn Reasons">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={churnReasonsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="reason" angle={-45} textAnchor="end" height={80} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#FF8042" name="Mentions" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        )}
      </Row>

      {/* Individual Thread Analysis */}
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

        {/* Sentiment Distribution Chart */}
        {moodTrendData.length > 0 && (
          <div style={{ marginBottom: '24px' }}>
            <Typography.Title level={4} style={{ margin: '0 0 12px 0' }}>
              Sentiment Distribution
            </Typography.Title>
            <ResponsiveContainer width="100%" height={350}>
              <BarChart data={moodTrendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="thread"
                  angle={-45}
                  textAnchor="end"
                  height={90}
                  interval={0}
                  tick={{ fontSize: 11 }}
                />
                <YAxis label={{ value: 'Percentage (%)', angle: -90, position: 'insideLeft', offset: 10 }} />
                <Tooltip
                  formatter={(value) => `${value}%`}
                  labelFormatter={(label) => `Thread ${label}`}
                  contentStyle={{ backgroundColor: 'rgba(255, 255, 255, 0.95)' }}
                />
                <Legend wrapperStyle={{ paddingTop: '16px' }} />
                <Bar dataKey="positive" fill="#00C49F" name="Positive %" />
                <Bar dataKey="neutral" fill="#FFBB28" name="Neutral %" />
                <Bar dataKey="negative" fill="#FF8042" name="Negative %" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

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

                      {/* Communication Style */}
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

                      {/* VAD Scores */}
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

                      {/* Competitor Analysis */}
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

                      {/* Switching Intent & Churn */}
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
            ),
          }))}
        />

        {/* Pagination Controls */}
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
    </div>
  );
}

export default Dashboard;
