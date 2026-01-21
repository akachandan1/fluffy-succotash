import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Scan, TrendingUp, Target, Zap, ArrowRight, CheckCircle } from 'lucide-react';

const Dashboard = () => {
  const [recentScans] = useState([
    {
      brandName: 'Sample Brand',
      score: 0,
      timestamp: new Date().toISOString(),
      status: 'ready',
    },
  ]);

  return (
    <div className="p-6 lg:p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Answer Engine Optimization
        </h1>
        <p className="text-gray-600">
          Make your brand show up as the answer in AI-powered search
        </p>
      </div>

      {/* Hero CTA */}
      <div className="bg-gradient-to-br from-primary-600 to-primary-700 rounded-2xl p-8 mb-8 text-white">
        <div className="max-w-2xl">
          <h2 className="text-2xl font-bold mb-3">Ready to Win AI Search?</h2>
          <p className="text-primary-100 mb-6">
            Scan your brand to see how visible you are in ChatGPT, Perplexity, and Google AI Overviews.
            Get actionable fixes in minutes.
          </p>
          <Link
            to="/scanner"
            className="inline-flex items-center space-x-2 bg-white text-primary-700 px-6 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors"
          >
            <Scan size={20} />
            <span>Start AEO Scan</span>
            <ArrowRight size={16} />
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          icon={Target}
          label="AI Engines"
          value="4"
          description="ChatGPT, Perplexity, Claude, Google"
          color="blue"
        />
        <StatCard
          icon={TrendingUp}
          label="Visibility Tracking"
          value="Real-time"
          description="Monitor changes as they happen"
          color="green"
        />
        <StatCard
          icon={Zap}
          label="Quick Scans"
          value="< 2 min"
          description="Get results in under 2 minutes"
          color="yellow"
        />
        <StatCard
          icon={CheckCircle}
          label="Content Generated"
          value="AI-Ready"
          description="Optimized for AI consumption"
          color="purple"
        />
      </div>

      {/* Features */}
      <div className="bg-white rounded-xl border border-gray-200 p-8 mb-8">
        <h3 className="text-xl font-bold text-gray-900 mb-6">What You Get</h3>
        <div className="grid md:grid-cols-2 gap-6">
          <FeatureItem
            title="AI Visibility Score"
            description="See exactly how visible your brand is across AI engines. Score 0-100 with detailed breakdowns."
          />
          <FeatureItem
            title="Gap Analysis"
            description="Identify why you're invisible. Get prioritized fixes ranked by impact."
          />
          <FeatureItem
            title="AI-Optimized Content"
            description="Generate FAQs, comparisons, and positioning content AI engines actually use."
          />
          <FeatureItem
            title="Product Optimization"
            description="Optimize every SKU for AI recommendations. Make products discoverable."
          />
          <FeatureItem
            title="Competitive Intelligence"
            description="Reverse-engineer competitors winning AI search. Replicate their strategies."
          />
          <FeatureItem
            title="Monitoring & Alerts"
            description="Track visibility over time. Get alerted to significant changes."
          />
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-xl border border-gray-200 p-8">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold text-gray-900">Get Started</h3>
        </div>

        {recentScans.length === 0 ? (
          <div className="text-center py-12">
            <Scan className="mx-auto text-gray-400 mb-4" size={48} />
            <h4 className="text-lg font-semibold text-gray-900 mb-2">No scans yet</h4>
            <p className="text-gray-600 mb-6">
              Run your first AEO scan to see how visible your brand is in AI search.
            </p>
            <Link
              to="/scanner"
              className="inline-flex items-center space-x-2 bg-primary-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-primary-700 transition-colors"
            >
              <Scan size={20} />
              <span>Run First Scan</span>
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div>
                <p className="font-medium text-gray-900">Ready to scan your brand</p>
                <p className="text-sm text-gray-600">Click below to get started</p>
              </div>
              <Link
                to="/scanner"
                className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors font-medium"
              >
                Start Scan
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

interface StatCardProps {
  icon: React.ElementType;
  label: string;
  value: string;
  description: string;
  color: 'blue' | 'green' | 'yellow' | 'purple';
}

const StatCard = ({ icon: Icon, label, value, description, color }: StatCardProps) => {
  const colorClasses = {
    blue: 'bg-blue-100 text-blue-600',
    green: 'bg-green-100 text-green-600',
    yellow: 'bg-yellow-100 text-yellow-600',
    purple: 'bg-purple-100 text-purple-600',
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <div className={`w-12 h-12 rounded-lg ${colorClasses[color]} flex items-center justify-center mb-4`}>
        <Icon size={24} />
      </div>
      <div className="text-2xl font-bold text-gray-900 mb-1">{value}</div>
      <div className="text-sm font-medium text-gray-700 mb-1">{label}</div>
      <div className="text-sm text-gray-500">{description}</div>
    </div>
  );
};

interface FeatureItemProps {
  title: string;
  description: string;
}

const FeatureItem = ({ title, description }: FeatureItemProps) => {
  return (
    <div className="flex space-x-3">
      <CheckCircle className="text-primary-600 flex-shrink-0 mt-0.5" size={20} />
      <div>
        <h4 className="font-semibold text-gray-900 mb-1">{title}</h4>
        <p className="text-sm text-gray-600">{description}</p>
      </div>
    </div>
  );
};

export default Dashboard;
