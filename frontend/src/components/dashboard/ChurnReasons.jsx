import { Card } from 'antd';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

function ChurnReasons({ churnReasonsData }) {
  if (churnReasonsData.length === 0) return null;

  return (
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
  );
}

export default ChurnReasons;
