import { Card, Typography } from 'antd';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

function GeographicDistribution({ countryDataForChart, allCountriesData }) {
  return (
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
  );
}

export default GeographicDistribution;
