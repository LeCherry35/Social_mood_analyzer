import { Card } from 'antd';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

function CommunicationStyle({ communicationStyleData }) {
  return (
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
  );
}

export default CommunicationStyle;
