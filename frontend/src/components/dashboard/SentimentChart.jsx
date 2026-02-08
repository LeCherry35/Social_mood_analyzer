import { Typography } from 'antd';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function SentimentChart({ moodTrendData }) {
  if (moodTrendData.length === 0) return null;

  return (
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
  );
}

export default SentimentChart;
