import { Card } from 'antd';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

function VADScores({ vadData }) {
  return (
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
  );
}

export default VADScores;
