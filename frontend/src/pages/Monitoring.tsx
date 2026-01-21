import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, AlertCircle, Loader2, ArrowLeft } from 'lucide-react';
import { aeoAPI } from '../services/api';

const Monitoring = () => {
  const { brandName } = useParams<{ brandName: string }>();
  const [loading, setLoading] = useState(true);
  const [trendData, setTrendData] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [error, setError] = useState('');
  const [timeRange, setTimeRange] = useState(30);

  useEffect(() => {
    loadData();
  }, [brandName, timeRange]);

  const loadData = async () => {
    if (!brandName) return;

    setLoading(true);
    setError('');

    try {
      const [trend, alertsData] = await Promise.all([
        aeoAPI.getVisibilityTrend(decodeURIComponent(brandName), timeRange),
        aeoAPI.getAlerts(decodeURIComponent(brandName)),
      ]);

      setTrendData(trend);
      setAlerts(alertsData.alerts || []);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load monitoring data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="animate-spin mx-auto text-primary-600 mb-4" size={48} />
          <p className="text-gray-600">Loading monitoring data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 lg:p-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
          <AlertCircle className="mx-auto text-red-600 mb-4" size={48} />
          <h3 className="text-lg font-semibold text-red-900 mb-2">Error Loading Data</h3>
          <p className="text-red-700 mb-4">{error}</p>
          <Link
            to="/dashboard"
            className="inline-block bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700"
          >
            Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const chartData = trendData?.trend || [];
  const latestScore = chartData.length > 0 ? chartData[chartData.length - 1]?.score : 0;
  const previousScore = chartData.length > 1 ? chartData[chartData.length - 2]?.score : latestScore;
  const scoreDiff = latestScore - previousScore;
  const isIncreasing = scoreDiff > 0;

  return (
    <div className="p-6 lg:p-8">
      {/* Header */}
      <div className="mb-8">
        <Link
          to={`/results/${brandName}`}
          className="flex items-center space-x-2 text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft size={20} />
          <span>Back to Results</span>
        </Link>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          {decodeURIComponent(brandName || '')} - Monitoring
        </h1>
        <p className="text-gray-600">Track AI visibility over time</p>
      </div>

      {/* Time Range Selector */}
      <div className="flex space-x-2 mb-6">
        {[7, 30, 90].map((days) => (
          <button
            key={days}
            onClick={() => setTimeRange(days)}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              timeRange === days
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
            }`}
          >
            {days} days
          </button>
        ))}
      </div>

      {/* Current Score Card */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-8">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-600 mb-1">Current Visibility Score</p>
            <div className="flex items-center space-x-3">
              <span className="text-4xl font-bold text-gray-900">{Math.round(latestScore)}</span>
              <div
                className={`flex items-center space-x-1 px-3 py-1 rounded-full text-sm font-medium ${
                  isIncreasing
                    ? 'bg-green-100 text-green-700'
                    : scoreDiff === 0
                    ? 'bg-gray-100 text-gray-700'
                    : 'bg-red-100 text-red-700'
                }`}
              >
                {isIncreasing ? (
                  <TrendingUp size={16} />
                ) : scoreDiff === 0 ? null : (
                  <TrendingDown size={16} />
                )}
                <span>
                  {scoreDiff > 0 && '+'}
                  {Math.round(scoreDiff)}
                </span>
              </div>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600 mb-1">vs. Previous</p>
            <p className="text-2xl font-bold text-gray-900">{Math.round(previousScore)}</p>
          </div>
        </div>
      </div>

      {/* Trend Chart */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-8">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Visibility Trend</h3>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                dataKey="date"
                stroke="#6b7280"
                tick={{ fontSize: 12 }}
              />
              <YAxis
                stroke="#6b7280"
                tick={{ fontSize: 12 }}
                domain={[0, 100]}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                }}
              />
              <Line
                type="monotone"
                dataKey="score"
                stroke="#0ea5e9"
                strokeWidth={2}
                dot={{ fill: '#0ea5e9', r: 4 }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="text-center py-12 text-gray-500">
            <p>No trend data available yet. Run more scans to see trends.</p>
          </div>
        )}
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Recent Alerts</h3>
          <div className="space-y-3">
            {alerts.map((alert: any, index: number) => (
              <AlertCard key={index} alert={alert} />
            ))}
          </div>
        </div>
      )}

      {/* Insights */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mt-8">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Insights</h3>
        <div className="space-y-3 text-sm">
          {isIncreasing ? (
            <div className="flex items-start space-x-2 text-green-700">
              <TrendingUp className="flex-shrink-0 mt-0.5" size={16} />
              <p>
                Your visibility is improving! Keep optimizing your content and monitoring AI responses.
              </p>
            </div>
          ) : scoreDiff < 0 ? (
            <div className="flex items-start space-x-2 text-red-700">
              <TrendingDown className="flex-shrink-0 mt-0.5" size={16} />
              <p>
                Visibility has decreased. Review your content strategy and check for competitor gains.
              </p>
            </div>
          ) : (
            <div className="flex items-start space-x-2 text-gray-700">
              <AlertCircle className="flex-shrink-0 mt-0.5" size={16} />
              <p>Visibility is stable. Continue monitoring and optimizing your AEO strategy.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const AlertCard = ({ alert }: { alert: any }) => {
  const severityColors = {
    high: 'bg-red-50 border-red-200 text-red-800',
    medium: 'bg-yellow-50 border-yellow-200 text-yellow-800',
    low: 'bg-blue-50 border-blue-200 text-blue-800',
  };

  const severityIcons = {
    high: AlertCircle,
    medium: AlertCircle,
    low: AlertCircle,
  };

  const Icon = severityIcons[alert.severity as keyof typeof severityIcons];

  return (
    <div
      className={`p-4 rounded-lg border ${
        severityColors[alert.severity as keyof typeof severityColors]
      }`}
    >
      <div className="flex items-start space-x-3">
        <Icon className="flex-shrink-0 mt-0.5" size={20} />
        <div className="flex-1">
          <p className="font-medium mb-1">{alert.alert_type.replace('_', ' ').toUpperCase()}</p>
          <p className="text-sm">{alert.message}</p>
          {alert.timestamp && (
            <p className="text-xs mt-2 opacity-75">
              {new Date(alert.timestamp).toLocaleDateString()}
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default Monitoring;
