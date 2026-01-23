import { CheckCircle, XCircle, AlertTriangle, TrendingUp, FileCode, Lightbulb, Copy, Check } from 'lucide-react';
import { useState } from 'react';

// Citation Analysis Component
export const CitationAnalysis = ({ data }: { data: any }) => {
  if (!data) return null;

  const qualityColor =
    data.citation_quality_score >= 70
      ? 'text-green-600 bg-green-100'
      : data.citation_quality_score >= 40
      ? 'text-yellow-600 bg-yellow-100'
      : 'text-red-600 bg-red-100';

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">📎 Citation Tracking</h3>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Total Citations</div>
          <div className="text-3xl font-bold text-gray-900">{data.total_citations}</div>
        </div>
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Citation Quality</div>
          <div className={`text-3xl font-bold ${qualityColor.split(' ')[0]}`}>
            {Math.round(data.citation_quality_score)}
          </div>
        </div>
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Uncited Pages</div>
          <div className="text-3xl font-bold text-gray-900">{data.uncited_pages?.length || 0}</div>
        </div>
      </div>

      {data.cited_urls && data.cited_urls.length > 0 && (
        <div className="mb-6">
          <h4 className="font-semibold text-gray-900 mb-3">Cited URLs</h4>
          <div className="space-y-2">
            {data.cited_urls.slice(0, 5).map((citation: any, index: number) => (
              <div key={index} className="p-3 bg-gray-50 rounded-lg">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="text-sm font-medium text-gray-900 truncate">{citation.url}</div>
                    <div className="text-xs text-gray-600 mt-1">{citation.context}</div>
                  </div>
                  <span className="ml-2 px-2 py-1 bg-primary-100 text-primary-700 text-xs rounded">
                    #{citation.position}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {data.recommendations && data.recommendations.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Recommendations</h4>
          <ul className="space-y-2">
            {data.recommendations.map((rec: string, index: number) => (
              <li key={index} className="flex items-start space-x-2 text-sm">
                <Lightbulb className="text-yellow-600 flex-shrink-0 mt-0.5" size={16} />
                <span className="text-gray-700">{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

// Question Discovery Component
export const QuestionDiscovery = ({ data }: { data: any }) => {
  if (!data) return null;

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">❓ Question Discovery</h3>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Questions Found</div>
          <div className="text-3xl font-bold text-gray-900">{data.total_questions_found}</div>
        </div>
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Unanswered</div>
          <div className="text-3xl font-bold text-orange-600">{data.unanswered_questions?.length || 0}</div>
        </div>
        <div className="p-4 bg-gray-50 rounded-lg">
          <div className="text-sm text-gray-600 mb-1">Competitor Gap</div>
          <div className="text-3xl font-bold text-green-600">{Math.round(data.competitor_coverage_gap)}%</div>
        </div>
      </div>

      {data.trending_questions && data.trending_questions.length > 0 && (
        <div className="mb-6">
          <h4 className="font-semibold text-gray-900 mb-3 flex items-center space-x-2">
            <TrendingUp size={18} className="text-primary-600" />
            <span>Trending Questions</span>
          </h4>
          <div className="space-y-2">
            {data.trending_questions.slice(0, 10).map((q: any, index: number) => (
              <div key={index} className="p-3 bg-gradient-to-r from-primary-50 to-purple-50 border border-primary-200 rounded-lg">
                <div className="text-sm font-medium text-gray-900">{q.question}</div>
                <div className="flex items-center space-x-4 mt-2 text-xs text-gray-600">
                  <span>Source: {q.source}</span>
                  <span>•</span>
                  <span>Score: {Math.round(q.opportunity_score)}/100</span>
                  {q.trend_direction === 'rising' && (
                    <>
                      <span>•</span>
                      <span className="text-green-600 font-medium">🔥 Rising</span>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {data.question_clusters && data.question_clusters.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Question Clusters</h4>
          <div className="grid md:grid-cols-2 gap-3">
            {data.question_clusters.map((cluster: any, index: number) => (
              <div key={index} className="p-3 bg-gray-50 rounded-lg">
                <div className="font-medium text-gray-900">{cluster.theme}</div>
                <div className="text-sm text-gray-600 mt-1">
                  {cluster.questions.length} questions • {cluster.priority} priority
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

// Schema Audit Component
export const SchemaAudit = ({ data }: { data: any }) => {
  const [copiedSchema, setCopiedSchema] = useState<string | null>(null);

  if (!data) return null;

  const copySchema = (schemaType: string, schema: any) => {
    const schemaText = JSON.stringify(schema, null, 2);
    navigator.clipboard.writeText(schemaText);
    setCopiedSchema(schemaType);
    setTimeout(() => setCopiedSchema(null), 2000);
  };

  const scoreColor =
    data.overall_score >= 70
      ? 'text-green-600 bg-green-100'
      : data.overall_score >= 40
      ? 'text-yellow-600 bg-yellow-100'
      : 'text-red-600 bg-red-100';

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">📋 Schema Audit</h3>

      <div className="p-4 bg-gray-50 rounded-lg mb-6">
        <div className="text-sm text-gray-600 mb-1">Overall Schema Score</div>
        <div className={`text-4xl font-bold ${scoreColor.split(' ')[0]}`}>
          {Math.round(data.overall_score)}/100
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6 mb-6">
        {data.found_schemas && data.found_schemas.length > 0 && (
          <div>
            <h4 className="font-semibold text-gray-900 mb-3 flex items-center space-x-2">
              <CheckCircle className="text-green-600" size={18} />
              <span>Found Schemas ({data.found_schemas.length})</span>
            </h4>
            <div className="space-y-2">
              {data.found_schemas.map((schema: any, index: number) => (
                <div key={index} className="p-3 bg-green-50 border border-green-200 rounded-lg">
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-green-900">{schema.schema_type}</span>
                    {schema.is_valid ? (
                      <CheckCircle className="text-green-600" size={16} />
                    ) : (
                      <XCircle className="text-red-600" size={16} />
                    )}
                  </div>
                  <div className="text-xs text-green-700 mt-1">
                    Completeness: {Math.round(schema.completeness)}%
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {data.missing_schemas && data.missing_schemas.length > 0 && (
          <div>
            <h4 className="font-semibold text-gray-900 mb-3 flex items-center space-x-2">
              <AlertTriangle className="text-yellow-600" size={18} />
              <span>Missing Schemas ({data.missing_schemas.length})</span>
            </h4>
            <div className="space-y-2">
              {data.missing_schemas.map((schemaType: string, index: number) => (
                <div key={index} className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <div className="font-medium text-yellow-900">{schemaType}</div>
                  <div className="text-xs text-yellow-700 mt-1">Recommended to add</div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {data.generated_schemas && Object.keys(data.generated_schemas).length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3 flex items-center space-x-2">
            <FileCode className="text-primary-600" size={18} />
            <span>Generated Schemas</span>
          </h4>
          <div className="space-y-3">
            {Object.entries(data.generated_schemas).map(([schemaType, schema]: [string, any]) => (
              <div key={schemaType} className="border border-gray-300 rounded-lg">
                <div className="flex items-center justify-between p-3 bg-gray-50 border-b border-gray-300">
                  <span className="font-medium text-gray-900">{schemaType}</span>
                  <button
                    onClick={() => copySchema(schemaType, schema)}
                    className="flex items-center space-x-1 px-3 py-1 bg-primary-600 text-white rounded text-sm hover:bg-primary-700"
                  >
                    {copiedSchema === schemaType ? (
                      <>
                        <Check size={14} />
                        <span>Copied!</span>
                      </>
                    ) : (
                      <>
                        <Copy size={14} />
                        <span>Copy</span>
                      </>
                    )}
                  </button>
                </div>
                <div className="p-3 bg-gray-900 text-gray-100 text-xs overflow-x-auto">
                  <pre>{JSON.stringify(schema, null, 2)}</pre>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

// E-E-A-T Analysis Component
export const EEATAnalysis = ({ data }: { data: any }) => {
  if (!data) return null;

  const getScoreColor = (score: number) => {
    if (score >= 70) return 'text-green-600';
    if (score >= 40) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">🎯 E-E-A-T Analysis</h3>

      <div className="p-4 bg-gray-50 rounded-lg mb-6">
        <div className="text-sm text-gray-600 mb-1">Overall E-E-A-T Score</div>
        <div className={`text-4xl font-bold ${getScoreColor(data.overall_score)}`}>
          {Math.round(data.overall_score)}/100
        </div>
      </div>

      {data.signals && data.signals.length > 0 && (
        <div className="grid md:grid-cols-2 gap-4 mb-6">
          {data.signals.map((signal: any, index: number) => (
            <div key={index} className="p-4 border border-gray-300 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-gray-900 capitalize">{signal.signal_type}</span>
                <span className={`text-2xl font-bold ${getScoreColor(signal.strength)}`}>
                  {Math.round(signal.strength)}
                </span>
              </div>
              {signal.evidence && signal.evidence.length > 0 && (
                <div className="mt-2">
                  <div className="text-xs text-gray-600 mb-1">Evidence:</div>
                  {signal.evidence.slice(0, 2).map((e: string, i: number) => (
                    <div key={i} className="text-xs text-green-700 flex items-start space-x-1">
                      <span>✓</span>
                      <span>{e}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {data.action_items && data.action_items.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Action Items</h4>
          <ul className="space-y-2">
            {data.action_items.map((item: string, index: number) => (
              <li key={index} className="flex items-start space-x-2 text-sm">
                <span className="text-primary-600 mt-0.5">→</span>
                <span className="text-gray-700">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

// Distribution Strategy Component
export const DistributionStrategy = ({ data }: { data: any }) => {
  if (!data) return null;

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">📍 Distribution Strategy</h3>

      {data.high_priority_channels && data.high_priority_channels.length > 0 && (
        <div className="mb-6">
          <h4 className="font-semibold text-gray-900 mb-3">High-Priority Channels</h4>
          <div className="grid md:grid-cols-2 gap-4">
            {data.high_priority_channels.map((channel: any, index: number) => (
              <div key={index} className="p-4 border border-gray-300 rounded-lg">
                <div className="font-semibold text-gray-900 mb-2">{channel.platform}</div>
                <div className="grid grid-cols-2 gap-2 text-sm mb-2">
                  <div>
                    <div className="text-xs text-gray-600">AI Index Rate</div>
                    <div className="font-bold text-primary-600">{Math.round(channel.ai_index_rate)}%</div>
                  </div>
                  <div>
                    <div className="text-xs text-gray-600">Authority</div>
                    <div className="font-bold text-green-600">{Math.round(channel.authority_score)}</div>
                  </div>
                </div>
                {channel.best_content_types && (
                  <div className="text-xs text-gray-600">
                    Best for: {channel.best_content_types.join(', ')}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {data.implementation_steps && data.implementation_steps.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Implementation Roadmap</h4>
          <ol className="space-y-2">
            {data.implementation_steps.map((step: string, index: number) => (
              <li key={index} className="flex items-start space-x-3 text-sm">
                <span className="flex-shrink-0 w-6 h-6 bg-primary-600 text-white rounded-full flex items-center justify-center text-xs font-bold">
                  {index + 1}
                </span>
                <span className="text-gray-700 pt-0.5">{step}</span>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
};
