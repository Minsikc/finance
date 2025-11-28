import React, { useState, useEffect } from 'react';
import axios from 'axios';
import SearchBar from './SearchBar';
import StockCard from './StockCard';
import PriceChart from './PriceChart';
import CompanyInfo from './CompanyInfo';
import { LayoutDashboard, DollarSign, Activity, BarChart3, Globe } from 'lucide-react';

interface StockData {
  symbol: string;
  shortName: string;
  longName: string;
  currentPrice: number;
  change: number;
  changePercent: number;
  marketCap: number;
  volume: number;
  sector: string;
  industry: string;
  description: string;
  website: string;
}

interface HistoryData {
  date: string;
  close: number;
}

const Dashboard: React.FC = () => {
  const [ticker, setTicker] = useState('AAPL');
  const [stockData, setStockData] = useState<StockData | null>(null);
  const [historyData, setHistoryData] = useState<HistoryData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStockData = async (symbol: string) => {
    setLoading(true);
    setError(null);
    try {
      const [infoRes, historyRes] = await Promise.all([
        axios.get(`http://localhost:8000/api/stock/${symbol}`),
        axios.get(`http://localhost:8000/api/stock/${symbol}/history`)
      ]);
      setStockData(infoRes.data);
      setHistoryData(historyRes.data);
    } catch (err) {
      setError('Failed to fetch stock data. Please check the ticker symbol.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStockData(ticker);
  }, []);

  const handleSearch = (symbol: string) => {
    setTicker(symbol);
    fetchStockData(symbol);
  };

  return (
    <div className="min-h-screen bg-[#0b0c15] p-6 lg:p-8 font-sans">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-center mb-10 gap-6">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2 flex items-center">
            <LayoutDashboard className="w-8 h-8 mr-3 text-neon-blue" />
            Stock<span className="text-neon-purple">Vision</span>
          </h1>
          <p className="text-gray-400">Futuristic Market Analysis</p>
        </div>
        <SearchBar onSearch={handleSearch} isLoading={loading} />
      </div>

      {loading && (
         <div className="flex justify-center items-center h-64">
             <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-neon-blue"></div>
         </div>
      )}

      {error && (
        <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-lg mb-8 text-center">
            {error}
        </div>
      )}

      {!loading && !error && stockData && (
        <div className="space-y-6">
          {/* Top Info Bar */}
          <div className="flex flex-col md:flex-row justify-between items-end pb-4 border-b border-white/10">
              <div>
                  <h2 className="text-4xl font-bold text-white mb-1">{stockData.symbol}</h2>
                  <p className="text-xl text-gray-400">{stockData.shortName}</p>
              </div>
              <div className="text-right mt-4 md:mt-0">
                  <div className="text-5xl font-bold text-white mb-1 font-mono tracking-tighter">
                    ${stockData.currentPrice.toLocaleString()}
                  </div>
                  <div className={`text-lg font-medium ${stockData.change >= 0 ? 'text-neon-green' : 'text-red-500'}`}>
                    {stockData.change >= 0 ? '+' : ''}{stockData.change} ({stockData.changePercent}%)
                  </div>
              </div>
          </div>

          {/* Key Metrics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StockCard
              title="Market Cap"
              value={stockData.marketCap}
              prefix="$"
              icon={<DollarSign className="w-5 h-5" />}
              color="blue"
            />
            <StockCard
              title="Volume"
              value={stockData.volume}
              icon={<Activity className="w-5 h-5" />}
              color="purple"
            />
             {/* We could add more cards here if we fetched more data */}
             <StockCard
              title="Previous Close"
              value={stockData.currentPrice - stockData.change} // Approximation or fetch real one
              prefix="$"
              icon={<BarChart3 className="w-5 h-5" />}
              color="green"
            />
             <StockCard
              title="Sector"
              value={stockData.sector}
              icon={<Globe className="w-5 h-5" />}
              color="blue"
            />
          </div>

          {/* Charts and Info Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <PriceChart data={historyData} ticker={stockData.symbol} />
            </div>
            <div>
              <CompanyInfo
                description={stockData.description}
                sector={stockData.sector}
                industry={stockData.industry}
                website={stockData.website}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
