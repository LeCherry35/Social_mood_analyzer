import { Card } from 'antd';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

function CompetitorMentions({ competitorData }) {
  if (competitorData.length === 0) return null;

  return (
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
  );
}

export default CompetitorMentions;
