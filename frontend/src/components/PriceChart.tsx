import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface ChartData {
  date: string;
  close: number;
}

interface PriceChartProps {
  data: ChartData[];
  ticker: string;
}

const PriceChart: React.FC<PriceChartProps> = ({ data, ticker }) => {
  const isPositive = data.length > 1 && data[data.length - 1].close >= data[0].close;
  const color = isPositive ? '#0aff00' : '#ef4444'; // neon green or red

  return (
    <div className="glass-panel rounded-xl p-6 h-[400px]">
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider">Price History ({ticker})</h3>
        <div className="flex space-x-4">
            <span className="flex items-center space-x-2">
                <span className="w-3 h-3 rounded-full bg-neon-blue"></span>
                <span className="text-xs text-gray-400">Close Price</span>
            </span>
        </div>
      </div>

      <div className="w-full h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={color} stopOpacity={0.3}/>
                <stop offset="95%" stopColor={color} stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
            <XAxis
              dataKey="date"
              stroke="#64748b"
              fontSize={12}
              tickLine={false}
              axisLine={false}
              tickMargin={10}
              minTickGap={30}
            />
            <YAxis
              stroke="#64748b"
              fontSize={12}
              tickLine={false}
              axisLine={false}
              tickFormatter={(value) => `$${value}`}
              domain={['auto', 'auto']}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#0f172a',
                borderColor: 'rgba(255,255,255,0.1)',
                borderRadius: '0.5rem',
                color: '#fff'
              }}
              itemStyle={{ color: '#fff' }}
              labelStyle={{ color: '#94a3b8' }}
            />
            <Area
              type="monotone"
              dataKey="close"
              stroke={color}
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorPrice)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default PriceChart;
