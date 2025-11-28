import React from 'react';
import { TrendingUp, TrendingDown, DollarSign, Activity } from 'lucide-react';
import { clsx } from 'clsx';

interface StockCardProps {
  title: string;
  value: string | number;
  change?: number;
  changePercent?: number;
  prefix?: string;
  icon?: React.ReactNode;
  color?: 'blue' | 'purple' | 'green';
}

const StockCard: React.FC<StockCardProps> = ({
  title,
  value,
  change,
  changePercent,
  prefix = '',
  icon,
  color = 'blue'
}) => {
  const isPositive = change && change >= 0;

  const colorMap = {
    blue: 'text-neon-blue border-neon-blue/20',
    purple: 'text-neon-purple border-neon-purple/20',
    green: 'text-neon-green border-neon-green/20'
  };

  return (
    <div className="glass-panel rounded-xl p-6 flex flex-col justify-between h-full relative overflow-hidden group">
      {/* Background decoration */}
      <div className={clsx(
        "absolute -right-10 -top-10 w-32 h-32 rounded-full blur-3xl opacity-10 transition-opacity group-hover:opacity-20",
        color === 'blue' && "bg-neon-blue",
        color === 'purple' && "bg-neon-purple",
        color === 'green' && "bg-neon-green",
      )} />

      <div className="flex justify-between items-start mb-4 relative z-10">
        <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider">{title}</h3>
        {icon && <div className={clsx("p-2 rounded-lg bg-white/5", colorMap[color])}>{icon}</div>}
      </div>

      <div className="relative z-10">
        <div className="text-3xl font-bold text-white mb-2 font-mono">
          {prefix}{typeof value === 'number' ? value.toLocaleString() : value}
        </div>

        {change !== undefined && changePercent !== undefined && (
          <div className="flex items-center space-x-2">
            <span className={clsx(
              "flex items-center text-sm font-medium px-2 py-0.5 rounded",
              isPositive ? "text-green-400 bg-green-400/10" : "text-red-400 bg-red-400/10"
            )}>
              {isPositive ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
              {Math.abs(changePercent).toFixed(2)}%
            </span>
            <span className="text-gray-500 text-sm">vs previous close</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default StockCard;
