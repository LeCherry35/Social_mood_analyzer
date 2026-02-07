import { useState } from 'react';
import { mockAnalyticsData } from '../data/mockAnalytics';
import {
  BarChart, Bar, PieChart, Pie, LineChart, Line, RadarChart, Radar,
  PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, Cell, ResponsiveContainer
} from 'recharts';
import './Dashboard.css';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

function Dashboard() {
  const [selectedAnalysis, setSelectedAnalysis] = useState(mockAnalyticsData[0]);

  // Prepare data for mood chart
  const moodData = mockAnalyticsData.map(item => ({
    name: item.source.split(':')[1]?.trim() || item.source,
    positive: (item.mood.positive * 100).toFixed(1),
    neutral: (item.mood.neutral * 100).toFixed(1),
    negative: (item.mood.negative * 100).toFixed(1),
    trust: (item.trust_level * 100).toFixed(1)
  }));

  // Prepare data for countries pie chart
  const countryData = Object.entries(selectedAnalysis.countries).map(([key, value]) => ({
    name: key.toUpperCase(),
    value: (value * 100).toFixed(1)
  }));

  // Prepare data for languages pie chart
  const languageData = Object.entries(selectedAnalysis.languages).map(([key, value]) => ({
    name: key.toUpperCase(),
    value: (value * 100).toFixed(1)
  }));

  // Prepare data for stance distribution
  const stanceData = selectedAnalysis.topics.map(topic => ({
    topic: topic.topic.replace(/_/g, ' '),
    support: (topic.stance_distribution.support * 100).toFixed(1),
    oppose: (topic.stance_distribution.oppose * 100).toFixed(1),
    neutral: (topic.stance_distribution.neutral * 100).toFixed(1),
    indifferent: (topic.stance_distribution.indifferent * 100).toFixed(1)
  }));

  // Prepare data for communication styles
  const communicationData = selectedAnalysis.topics.flatMap(topic =>
    Object.entries(topic.communication_style).map(([key, value]) => ({
      style: key,
      value: (value * 100).toFixed(1),
      topic: topic.topic.replace(/_/g, ' ')
    }))
  );

  // Prepare VAD data for radar chart
  const vadData = selectedAnalysis.topics.map(topic => ({
    topic: topic.topic.replace(/_/g, ' ').substring(0, 15),
    valence: (topic.vad.valence * 100).toFixed(0),
    arousal: (topic.vad.arousal * 100).toFixed(0),
    dominance: (topic.vad.dominance * 100).toFixed(0)
  }));

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Social Mood Analytics Dashboard</h1>
        <p>Real-time sentiment analysis of social media comments and articles</p>
      </header>

      {/* Analysis Selector */}
      <div className="analysis-selector">
        <label>Select Analysis: </label>
        <select
          value={selectedAnalysis.id}
          onChange={(e) => setSelectedAnalysis(mockAnalyticsData.find(a => a.id === e.target.value))}
        >
          {mockAnalyticsData.map(analysis => (
            <option key={analysis.id} value={analysis.id}>
              {analysis.source}
            </option>
          ))}
        </select>
      </div>

      {/* Key Metrics Cards */}
      <div className="metrics-grid">
        <div className="metric-card">
          <h3>Trust Level</h3>
          <div className="metric-value" style={{ color: selectedAnalysis.trust_level > 0.6 ? '#00C49F' : '#FF8042' }}>
            {(selectedAnalysis.trust_level * 100).toFixed(0)}%
          </div>
        </div>
        <div className="metric-card">
          <h3>Dominant Topic</h3>
          <div className="metric-value small">
            {selectedAnalysis.dominant_topic.replace(/_/g, ' ')}
          </div>
        </div>
        <div className="metric-card">
          <h3>Topics Analyzed</h3>
          <div className="metric-value">
            {selectedAnalysis.topics.length}
          </div>
        </div>
        <div className="metric-card">
          <h3>Overall Mood</h3>
          <div className="metric-value small" style={{
            color: selectedAnalysis.mood.positive > selectedAnalysis.mood.negative ? '#00C49F' : '#FF8042'
          }}>
            {selectedAnalysis.mood.positive > selectedAnalysis.mood.negative ? 'Positive' : 'Negative'}
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">

        {/* Mood Comparison Across All Analyses */}
        <div className="chart-card full-width">
          <h3>Mood Distribution Across All Sources</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={moodData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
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

        {/* Stance Distribution */}
        <div className="chart-card full-width">
          <h3>Stance Distribution by Topic</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={stanceData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="topic" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="support" fill="#00C49F" name="Support %" />
              <Bar dataKey="oppose" fill="#FF8042" name="Oppose %" />
              <Bar dataKey="neutral" fill="#FFBB28" name="Neutral %" />
              <Bar dataKey="indifferent" fill="#8884D8" name="Indifferent %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* VAD Radar Chart */}
        <div className="chart-card">
          <h3>VAD Analysis (Valence, Arousal, Dominance)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={vadData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="topic" />
              <PolarRadiusAxis angle={90} domain={[0, 100]} />
              <Radar name="Valence" dataKey="valence" stroke="#8884d8" fill="#8884d8" fillOpacity={0.6} />
              <Radar name="Arousal" dataKey="arousal" stroke="#82ca9d" fill="#82ca9d" fillOpacity={0.6} />
              <Radar name="Dominance" dataKey="dominance" stroke="#ffc658" fill="#ffc658" fillOpacity={0.6} />
              <Legend />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        {/* Communication Styles */}
        <div className="chart-card">
          <h3>Communication Styles</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={communicationData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="style" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#8884d8" name="Percentage %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

      </div>

      {/* Topics Table */}
      <div className="topics-section">
        <h2>Detailed Topic Analysis</h2>
        {selectedAnalysis.topics.map((topic, index) => (
          <div key={topic.topic_id} className="topic-card">
            <div className="topic-header">
              <h3>
                {index + 1}. {topic.topic.replace(/_/g, ' ')}
                <span className="topic-weight">Weight: {(topic.weight * 100).toFixed(0)}%</span>
              </h3>
              <div className="topic-meta">
                <span>Target: <strong>{topic.target}</strong></span>
                <span>Polarization: <strong>{(topic.polarization_degree * 100).toFixed(0)}%</strong></span>
                <span>Conflict: <strong>{(topic.conflict_intensity * 100).toFixed(0)}%</strong></span>
              </div>
            </div>

            <div className="topic-details">
              <div className="detail-section">
                <h4>Categories</h4>
                <div className="tags">
                  {topic.categories.map((cat, i) => (
                    <span key={i} className="tag">{cat}</span>
                  ))}
                </div>
              </div>

              <div className="detail-section">
                <h4>Keywords</h4>
                <div className="tags">
                  {topic.keywords.map((keyword, i) => (
                    <span key={i} className="tag keyword">{keyword}</span>
                  ))}
                </div>
              </div>

              <div className="detail-section">
                <h4>Emotions Detected</h4>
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
    </div>
  );
}

export default Dashboard;
