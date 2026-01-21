import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  TrendingUp,
  AlertTriangle,
  FileText,
  Package,
  Users,
  Loader2,
  CheckCircle,
  XCircle,
  AlertCircle,
  Copy,
  Check,
} from 'lucide-react';
import { aeoAPI } from '../services/api';

const Results = () => {
  const { brandName } = useParams<{ brandName: string }>();
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

  useEffect(() => {
    loadResults();
  }, [brandName]);

  const loadResults = async () => {
    if (!brandName) return;

    setLoading(true);
    setError('');

    try {
      const result = await aeoAPI.getVisibility(decodeURIComponent(brandName));
      setData(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load results');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text: string, index: number) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="animate-spin mx-auto text-primary-600 mb-4" size={48} />
          <p className="text-gray-600">Loading results...</p>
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

  if (!data) {
    return (
      <div className="p-6 lg:p-8">
        <div className="text-center">
          <p className="text-gray-600 mb-4">No results found for this brand</p>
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

  const visibilityScore = data.visibility_score?.overall_score || 0;
  const scoreColor =
    visibilityScore >= 70 ? 'text-green-600' : visibilityScore >= 40 ? 'text-yellow-600' : 'text-red-600';
  const scoreBgColor =
    visibilityScore >= 70 ? 'bg-green-100' : visibilityScore >= 40 ? 'bg-yellow-100' : 'bg-red-100';

  return (
    <div className="p-6 lg:p-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              {decodeURIComponent(brandName || '')}
            </h1>
            <p className="text-gray-600">AEO Scan Results</p>
          </div>
          <Link
            to="/scanner"
            className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium"
          >
            Run New Scan
          </Link>
        </div>
      </div>

      {/* Visibility Score Card */}
      <div className="bg-white rounded-xl border border-gray-200 p-8 mb-8">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900">AI Visibility Score</h2>
          <Link
            to={`/monitoring/${brandName}`}
            className="flex items-center space-x-2 text-primary-600 hover:text-primary-700 font-medium"
          >
            <TrendingUp size={20} />
            <span>View Trends</span>
          </Link>
        </div>

        <div className="flex items-center space-x-8">
          <div className={`w-32 h-32 rounded-full ${scoreBgColor} flex items-center justify-center`}>
            <div className="text-center">
              <div className={`text-4xl font-bold ${scoreColor}`}>
                {Math.round(visibilityScore)}
              </div>
              <div className="text-sm text-gray-600">/ 100</div>
            </div>
          </div>

          <div className="flex-1">
            <div className="grid md:grid-cols-3 gap-4">
              {data.visibility_score?.by_engine &&
                Object.entries(data.visibility_score.by_engine).map(([engine, score]: [string, any]) => (
                  <div key={engine} className="p-4 bg-gray-50 rounded-lg">
                    <div className="text-sm text-gray-600 mb-1 capitalize">{engine.replace('_', ' ')}</div>
                    <div className="text-2xl font-bold text-gray-900">{Math.round(score)}%</div>
                  </div>
                ))}
            </div>
          </div>
        </div>

        {data.visibility_score?.missed_questions?.length > 0 && (
          <div className="mt-6 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
            <h4 className="font-semibold text-yellow-900 mb-2">Missed Questions</h4>
            <div className="space-y-1">
              {data.visibility_score.missed_questions.slice(0, 5).map((q: string, i: number) => (
                <p key={i} className="text-sm text-yellow-800">
                  • {q}
                </p>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Gaps */}
      {data.gap_report?.gaps && data.gap_report.gaps.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-8 mb-8">
          <div className="flex items-center space-x-3 mb-6">
            <AlertTriangle className="text-yellow-600" size={24} />
            <h2 className="text-2xl font-bold text-gray-900">AEO Gaps Detected</h2>
          </div>

          <div className="space-y-4">
            {data.gap_report.gaps.slice(0, 10).map((gap: any, index: number) => (
              <GapCard key={index} gap={gap} />
            ))}
          </div>
        </div>
      )}

      {/* Generated Content */}
      {data.generated_content && data.generated_content.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-8 mb-8">
          <div className="flex items-center space-x-3 mb-6">
            <FileText className="text-primary-600" size={24} />
            <h2 className="text-2xl font-bold text-gray-900">AI-Optimized Content</h2>
          </div>

          <div className="space-y-4">
            {data.generated_content.map((content: any, index: number) => (
              <ContentCard
                key={index}
                content={content}
                index={index}
                onCopy={copyToClipboard}
                copied={copiedIndex === index}
              />
            ))}
          </div>
        </div>
      )}

      {/* Product Optimizations */}
      {data.product_optimizations && data.product_optimizations.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-8 mb-8">
          <div className="flex items-center space-x-3 mb-6">
            <Package className="text-primary-600" size={24} />
            <h2 className="text-2xl font-bold text-gray-900">Product Optimizations</h2>
          </div>

          <div className="space-y-4">
            {data.product_optimizations.map((product: any, index: number) => (
              <ProductCard key={index} product={product} />
            ))}
          </div>
        </div>
      )}

      {/* Competitor Analysis */}
      {data.competitor_analysis && data.competitor_analysis.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-8">
          <div className="flex items-center space-x-3 mb-6">
            <Users className="text-primary-600" size={24} />
            <h2 className="text-2xl font-bold text-gray-900">Competitive Intelligence</h2>
          </div>

          <div className="space-y-4">
            {data.competitor_analysis.map((competitor: any, index: number) => (
              <CompetitorCard key={index} competitor={competitor} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

const GapCard = ({ gap }: { gap: any }) => {
  const severityColors = {
    high: 'bg-red-100 text-red-700 border-red-200',
    medium: 'bg-yellow-100 text-yellow-700 border-yellow-200',
    low: 'bg-blue-100 text-blue-700 border-blue-200',
  };

  return (
    <div className="p-4 border border-gray-200 rounded-lg">
      <div className="flex items-start justify-between mb-2">
        <h4 className="font-semibold text-gray-900">{gap.gap_type}</h4>
        <span
          className={`px-3 py-1 rounded-full text-xs font-medium ${
            severityColors[gap.severity as keyof typeof severityColors]
          }`}
        >
          {gap.severity.toUpperCase()}
        </span>
      </div>
      <p className="text-sm text-gray-600 mb-3">{gap.description}</p>
      <div className="p-3 bg-green-50 rounded-lg border border-green-200">
        <p className="text-sm font-medium text-green-900 mb-1">Fix:</p>
        <p className="text-sm text-green-800">{gap.fix_recommendation}</p>
      </div>
    </div>
  );
};

const ContentCard = ({
  content,
  index,
  onCopy,
  copied,
}: {
  content: any;
  index: number;
  onCopy: (text: string, index: number) => void;
  copied: boolean;
}) => {
  return (
    <div className="p-4 border border-gray-200 rounded-lg">
      <div className="flex items-start justify-between mb-2">
        <div>
          <h4 className="font-semibold text-gray-900">{content.title}</h4>
          <span className="text-xs text-gray-500 capitalize">{content.content_type}</span>
        </div>
        <button
          onClick={() => onCopy(content.content, index)}
          className="flex items-center space-x-1 px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
        >
          {copied ? <Check size={14} /> : <Copy size={14} />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <p className="text-sm text-gray-700 mb-3 whitespace-pre-wrap">{content.content.substring(0, 300)}...</p>
      <p className="text-sm text-primary-600 font-medium">{content.placement_suggestion}</p>
    </div>
  );
};

const ProductCard = ({ product }: { product: any }) => {
  return (
    <div className="p-4 border border-gray-200 rounded-lg">
      <h4 className="font-semibold text-gray-900 mb-3">{product.product_name}</h4>
      <div className="space-y-2 text-sm">
        <div>
          <span className="font-medium text-gray-700">Problem it solves:</span>
          <p className="text-gray-600">{product.problem_it_solves}</p>
        </div>
        <div>
          <span className="font-medium text-gray-700">Best for:</span>
          <p className="text-gray-600">{product.best_for.join(', ')}</p>
        </div>
        <div>
          <span className="font-medium text-gray-700">When NOT to buy:</span>
          <p className="text-gray-600">{product.when_not_to_buy}</p>
        </div>
      </div>
    </div>
  );
};

const CompetitorCard = ({ competitor }: { competitor: any }) => {
  return (
    <div className="p-4 border border-gray-200 rounded-lg">
      <div className="flex items-start justify-between mb-3">
        <h4 className="font-semibold text-gray-900">{competitor.competitor_brand}</h4>
        <div className="text-right">
          <div className="text-2xl font-bold text-primary-600">{Math.round(competitor.visibility_score)}%</div>
          <div className="text-xs text-gray-500">Visibility</div>
        </div>
      </div>
      <div className="grid md:grid-cols-2 gap-4 text-sm">
        {competitor.language_patterns?.length > 0 && (
          <div>
            <p className="font-medium text-gray-700 mb-1">Language Patterns:</p>
            <ul className="space-y-1">
              {competitor.language_patterns.slice(0, 3).map((pattern: string, i: number) => (
                <li key={i} className="text-gray-600">
                  • {pattern}
                </li>
              ))}
            </ul>
          </div>
        )}
        {competitor.replication_plan?.length > 0 && (
          <div>
            <p className="font-medium text-gray-700 mb-1">Replication Plan:</p>
            <ul className="space-y-1">
              {competitor.replication_plan.slice(0, 3).map((plan: string, i: number) => (
                <li key={i} className="text-gray-600">
                  • {plan}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default Results;
