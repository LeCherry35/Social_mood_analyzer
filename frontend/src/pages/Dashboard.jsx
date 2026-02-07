import { useState } from 'react';
import { mockAnalyticsData } from '../data/mockAnalytics';
import {
  BarChart, Bar, PieChart, Pie,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, Cell, ResponsiveContainer
} from 'recharts';
import './Dashboard.css';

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
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Apple Product Discussion - Aggregate Sentiment Analysis</h1>
        <p>Analyzing {totalThreads} comment threads discussing various Apple topics</p>
      </header>

      {/* Aggregate Metrics */}
      <div className="metrics-grid">
        <div className="metric-card">
          <h3>Average Trust Level</h3>
          <div className="metric-value" style={{ color: avgTrustLevel > 0.6 ? '#00C49F' : '#FF8042' }}>
            {(avgTrustLevel * 100).toFixed(0)}%
          </div>
          <p className="metric-label">{avgTrustLevel > 0.6 ? 'High' : avgTrustLevel > 0.4 ? 'Medium' : 'Low'} trust across threads</p>
        </div>
        <div className="metric-card">
          <h3>Total Comment Threads</h3>
          <div className="metric-value">
            {totalThreads}
          </div>
          <p className="metric-label">Analyzed discussions</p>
        </div>
        <div className="metric-card">
          <h3>Unique Topics</h3>
          <div className="metric-value">
            {Object.keys(allTopics).length}
          </div>
          <p className="metric-label">Discussion themes identified</p>
        </div>
        <div className="metric-card">
          <h3>Overall Sentiment</h3>
          <div className="metric-value small" style={{
            color: avgMood.positive > avgMood.negative ? '#00C49F' : '#FF8042'
          }}>
            {avgMood.positive > avgMood.negative ? 'Positive' : 'Negative'}
          </div>
          <p className="metric-label">{(Math.max(avgMood.positive, avgMood.negative) * 100).toFixed(0)}% average sentiment</p>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">

        {/* Topic Frequency Across All Threads */}
        <div className="chart-card full-width">
          <h3>Topic Frequency Across All Comment Threads</h3>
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
        </div>

        {/* Sentiment Trend Across Threads */}
        <div className="chart-card full-width">
          <h3>Sentiment Distribution Across Comment Threads</h3>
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
        </div>

        {/* Country Distribution */}
        <div className="chart-card">
          <h3>Geographic Distribution</h3>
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
        </div>

        {/* Language Distribution */}
        <div className="chart-card">
          <h3>Language Distribution</h3>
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
        </div>

        {/* Aggregate Stance Distribution */}
        <div className="chart-card">
          <h3>Overall Stance Distribution</h3>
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
        </div>

      </div>

      {/* Individual Thread Analysis */}
      <div className="topics-section">
        <h2>Individual Comment Thread Analysis</h2>
        <p className="section-description">Click on any thread to expand and see detailed analysis</p>

        {mockAnalyticsData.map((thread, threadIndex) => (
          <div key={thread.id} className="thread-card" onClick={() => setSelectedAnalysis(selectedAnalysis === thread.id ? null : thread.id)}>
            <div className="thread-header">
              <h3>Thread {threadIndex + 1}: {thread.dominant_topic.replace(/_/g, ' ')}</h3>
              <div className="thread-metrics">
                <span className="thread-metric">Trust: {(thread.trust_level * 100).toFixed(0)}%</span>
                <span className="thread-metric">Mood: {thread.mood.positive > thread.mood.negative ? '😊 Positive' : '😟 Negative'}</span>
                <span className="thread-metric">{thread.topics.length} topics</span>
              </div>
            </div>

            {selectedAnalysis === thread.id && (
              <div className="thread-details">
                {thread.topics.map((topic, index) => (
                  <div key={topic.topic_id} className="topic-card">
                    <div className="topic-header">
                      <h4>
                        {index + 1}. {topic.topic.replace(/_/g, ' ')}
                        <span className="topic-weight">Weight: {(topic.weight * 100).toFixed(0)}%</span>
                      </h4>
                      <div className="topic-meta">
                        <span>Target: <strong>{topic.target}</strong></span>
                        <span>Polarization: <strong>{(topic.polarization_degree * 100).toFixed(0)}%</strong></span>
                        <span>Conflict: <strong>{(topic.conflict_intensity * 100).toFixed(0)}%</strong></span>
                      </div>
                    </div>

                    <div className="topic-details">
                      <div className="detail-section">
                        <h5>Categories</h5>
                        <div className="tags">
                          {topic.categories.map((cat, i) => (
                            <span key={i} className="tag">{cat}</span>
                          ))}
                        </div>
                      </div>

                      <div className="detail-section">
                        <h5>Keywords</h5>
                        <div className="tags">
                          {topic.keywords.map((keyword, i) => (
                            <span key={i} className="tag keyword">{keyword}</span>
                          ))}
                        </div>
                      </div>

                      <div className="detail-section">
                        <h5>Emotions Detected</h5>
                        {topic.emotions.map((emotion, i) => (
                          <div key={i} className="emotion-item">
                            <div className="emotion-header">
                              <strong>{emotion.emotion}</strong>
                              <span className="intensity">Intensity: {(emotion.intensity * 100).toFixed(0)}%</span>
                            </div>
                            <p className="emotion-description">{emotion.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default Dashboard;
