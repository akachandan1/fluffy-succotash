import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Loader2, AlertCircle, ArrowLeft, ChevronRight } from 'lucide-react';
import { aeoAPI } from '../services/api';
import {
  CitationAnalysis,
  QuestionDiscovery,
  SchemaAudit,
  EEATAnalysis,
  DistributionStrategy,
} from '../components/AdvancedFeatures';

const AdvancedResults = () => {
  const { brandName } = useParams<{ brandName: string }>();

  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadResults();
  }, [brandName]);

  const loadResults = async () => {
    if (!brandName) return;

    setLoading(true);
    setError('');

    try {
      // For now, get basic visibility data
      // In production, would detect if advanced scan was run and fetch that data
      const result = await aeoAPI.getVisibility(decodeURIComponent(brandName));
      setData(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load results');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="animate-spin mx-auto text-primary-600 mb-4" size={48} />
          <p className="text-gray-600">Loading advanced results...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 lg:p-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
          <AlertCircle className="mx-auto text-red-600 mb-4" size={48} />
          <h3 className="text-lg font-semibold text-red-900 mb-2">Error Loading Results</h3>
          <p className="text-red-700 mb-4">{error}</p>
          <Link
            to="/scanner"
            className="inline-block bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700"
          >
            Run New Scan
          </Link>
        </div>
      </div>
    );
  }

  const tabs = [
    { id: 'overview', label: 'Overview', badge: null },
    { id: 'citations', label: 'Citations', badge: data?.citation_analysis?.total_citations || 0 },
    { id: 'questions', label: 'Questions', badge: data?.question_discovery?.total_questions_found || 0 },
    { id: 'schema', label: 'Schema', badge: Math.round(data?.schema_audit?.overall_score || 0) },
    { id: 'eeat', label: 'E-E-A-T', badge: Math.round(data?.eeat_analysis?.overall_score || 0) },
    { id: 'distribution', label: 'Distribution', badge: null },
  ];

  return (
    <div className="p-6 lg:p-8">
      {/* Header */}
      <div className="mb-8">
        <Link
          to="/scanner"
          className="flex items-center space-x-2 text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft size={20} />
          <span>Back to Scanner</span>
        </Link>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              {decodeURIComponent(brandName || '')}
            </h1>
            <p className="text-gray-600">Advanced AEO Scan Results</p>
          </div>
          <div className="px-4 py-2 bg-gradient-to-r from-primary-600 to-purple-600 text-white rounded-lg font-semibold">
            ⭐ Advanced Scan
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-xl border border-gray-200 mb-6 overflow-hidden">
        <div className="flex overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-6 py-4 border-b-2 transition-colors whitespace-nowrap ${
                activeTab === tab.id
                  ? 'border-primary-600 bg-primary-50 text-primary-700 font-semibold'
                  : 'border-transparent text-gray-600 hover:text-gray-900 hover:bg-gray-50'
              }`}
            >
              <span>{tab.label}</span>
              {tab.badge !== null && (
                <span className="px-2 py-0.5 bg-gray-200 text-gray-700 text-xs rounded-full font-medium">
                  {tab.badge}
                </span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      <div className="space-y-6">
        {activeTab === 'overview' && (
          <div className="bg-white rounded-xl border border-gray-200 p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Scan Overview</h2>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
              <div className="p-4 bg-primary-50 rounded-lg">
                <div className="text-sm text-primary-700 mb-1">Visibility Score</div>
                <div className="text-3xl font-bold text-primary-900">
                  {data?.visibility_score?.overall_score || 0}/100
                </div>
              </div>
              <div className="p-4 bg-green-50 rounded-lg">
                <div className="text-sm text-green-700 mb-1">Citations Found</div>
                <div className="text-3xl font-bold text-green-900">
                  {data?.citation_analysis?.total_citations || 0}
                </div>
              </div>
              <div className="p-4 bg-purple-50 rounded-lg">
                <div className="text-sm text-purple-700 mb-1">Questions Discovered</div>
                <div className="text-3xl font-bold text-purple-900">
                  {data?.question_discovery?.total_questions_found || 0}
                </div>
              </div>
            </div>

            <div className="mb-6">
              <h3 className="font-semibold text-gray-900 mb-3">Advanced Features Analyzed:</h3>
              <div className="grid md:grid-cols-2 gap-3">
                {[
                  { label: 'Citation Tracking', available: !!data?.citation_analysis },
                  { label: 'Question Discovery', available: !!data?.question_discovery },
                  { label: 'Schema Audit', available: !!data?.schema_audit },
                  { label: 'E-E-A-T Analysis', available: !!data?.eeat_analysis },
                  { label: 'Knowledge Base Audit', available: !!data?.knowledge_base_audit },
                  { label: 'Distribution Strategy', available: !!data?.distribution_strategy },
                ].map((feature, index) => (
                  <div
                    key={index}
                    className={`p-3 rounded-lg flex items-center space-x-2 ${
                      feature.available ? 'bg-green-50 border border-green-200' : 'bg-gray-50 border border-gray-200'
                    }`}
                  >
                    {feature.available ? (
                      <span className="text-green-600">✓</span>
                    ) : (
                      <span className="text-gray-400">○</span>
                    )}
                    <span className={feature.available ? 'text-green-900' : 'text-gray-600'}>
                      {feature.label}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <p className="text-sm text-blue-900">
                <strong>👉 Click on the tabs above</strong> to explore each advanced feature in detail.
              </p>
            </div>
          </div>
        )}

        {activeTab === 'citations' && <CitationAnalysis data={data?.citation_analysis} />}
        {activeTab === 'questions' && <QuestionDiscovery data={data?.question_discovery} />}
        {activeTab === 'schema' && <SchemaAudit data={data?.schema_audit} />}
        {activeTab === 'eeat' && <EEATAnalysis data={data?.eeat_analysis} />}
        {activeTab === 'distribution' && <DistributionStrategy data={data?.distribution_strategy} />}
      </div>

      {/* No Data Message */}
      {activeTab !== 'overview' && !data?.[`${activeTab === 'eeat' ? 'eeat_analysis' : activeTab === 'citations' ? 'citation_analysis' : activeTab === 'questions' ? 'question_discovery' : activeTab === 'schema' ? 'schema_audit' : 'distribution_strategy'}`] && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
          <AlertCircle className="mx-auto text-yellow-600 mb-3" size={36} />
          <h4 className="font-semibold text-yellow-900 mb-2">No {activeTab} data available</h4>
          <p className="text-sm text-yellow-800 mb-4">
            This feature data is not available. Make sure you ran an <strong>Advanced Scan</strong>.
          </p>
          <Link
            to="/scanner"
            className="inline-flex items-center space-x-2 bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700"
          >
            <span>Run Advanced Scan</span>
            <ChevronRight size={16} />
          </Link>
        </div>
      )}
    </div>
  );
};

export default AdvancedResults;
