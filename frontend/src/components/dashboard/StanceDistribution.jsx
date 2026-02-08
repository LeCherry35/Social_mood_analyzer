import { Card } from 'antd';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

function StanceDistribution({ stanceData }) {
  return (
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
  );
}

export default StanceDistribution;
