import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface BrandInput {
  brand_name: string;
  website_url: string;
  product_catalog_url?: string;
  faq_url?: string;
  blog_url?: string;
  competitor_urls?: string[];
  categories: string[];
}

export interface ScanRequest {
  brand_input: BrandInput;
  scan_depth?: 'quick' | 'standard' | 'deep';
}

export interface VisibilityScore {
  brand_name: string;
  overall_score: number;
  by_engine: Record<string, number>;
  mention_stats: Record<string, number>;
  total_prompts_tested: number;
  missed_questions: string[];
  timestamp: string;
}

export interface AEOGap {
  gap_type: string;
  severity: 'high' | 'medium' | 'low';
  description: string;
  impact_score: number;
  fix_recommendation: string;
  affected_prompts: string[];
}

export interface GeneratedContent {
  content_type: string;
  title: string;
  content: string;
  target_prompts: string[];
  schema_markup?: any;
  placement_suggestion: string;
}

export interface ProductOptimization {
  product_name: string;
  product_url?: string;
  problem_it_solves: string;
  best_for: string[];
  better_than_alternatives: string;
  when_not_to_buy: string;
  ai_summary: string;
  recommended_when: string[];
}

export interface CompetitorAnalysis {
  competitor_brand: string;
  visibility_score: number;
  mention_frequency: number;
  language_patterns: string[];
  content_formats: string[];
  authority_signals: string[];
  replication_plan: string[];
}

export interface ScanResult {
  brand_name: string;
  visibility_score: VisibilityScore;
  gap_report: {
    brand_name: string;
    gaps: AEOGap[];
    priority_fixes: string[];
    timestamp: string;
  };
  generated_content: GeneratedContent[];
  product_optimizations: ProductOptimization[];
  competitor_analysis: CompetitorAnalysis[];
  timestamp: string;
}

export const aeoAPI = {
  // Run full scan
  async scanBrand(request: ScanRequest): Promise<ScanResult> {
    const response = await api.post('/scan', request);
    return response.data;
  },

  // Quick scan
  async quickScan(brandName: string, category: string): Promise<any> {
    const response = await api.post('/quick-scan', null, {
      params: { brand_name: brandName, category },
    });
    return response.data;
  },

  // Get visibility dashboard
  async getVisibility(brandName: string): Promise<any> {
    const response = await api.get(`/visibility/${brandName}`);
    return response.data;
  },

  // Get visibility trend
  async getVisibilityTrend(brandName: string, days: number = 30): Promise<any> {
    const response = await api.get(`/visibility/${brandName}/trend`, {
      params: { days },
    });
    return response.data;
  },

  // Get alerts
  async getAlerts(brandName: string): Promise<any> {
    const response = await api.get(`/visibility/${brandName}/alerts`);
    return response.data;
  },

  // Generate content
  async generateContent(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/generate-content', brandInput);
    return response.data;
  },

  // Advanced features
  async advancedScan(
    brandInput: BrandInput,
    scanDepth: string = 'standard',
    enableRealTimeAPI: boolean = false
  ): Promise<any> {
    const response = await api.post('/advanced-scan', brandInput, {
      params: { scan_depth: scanDepth, enable_real_time_api: enableRealTimeAPI },
    });
    return response.data;
  },

  async quickAdvancedScan(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/advanced-scan/quick', brandInput);
    return response.data;
  },

  async analyzeCitations(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/citations/analyze', brandInput);
    return response.data;
  },

  async discoverQuestions(brandInput: BrandInput, depth: string = 'standard'): Promise<any> {
    const response = await api.post('/questions/discover', brandInput, {
      params: { depth },
    });
    return response.data;
  },

  async getTrendingQuestions(category: string, limit: number = 20): Promise<any> {
    const response = await api.get('/questions/trending', {
      params: { category, limit },
    });
    return response.data;
  },

  async auditSchema(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/schema/audit', brandInput);
    return response.data;
  },

  async generateSchema(schemaType: string, brandName: string, websiteUrl: string): Promise<any> {
    const response = await api.get(`/schema/generate/${schemaType}`, {
      params: { brand_name: brandName, website_url: websiteUrl },
    });
    return response.data;
  },

  async testRealtimeAPIs(
    prompts: string[],
    brandName: string,
    maxBudget: number = 0.5
  ): Promise<any> {
    const response = await api.post('/realtime/test', prompts, {
      params: { brand_name: brandName, max_budget_usd: maxBudget },
    });
    return response.data;
  },

  async analyzeEEAT(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/eeat/analyze', brandInput);
    return response.data;
  },

  async auditKnowledgeBases(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/knowledge-base/audit', brandInput);
    return response.data;
  },

  async getDistributionStrategy(brandInput: BrandInput): Promise<any> {
    const response = await api.post('/distribution/strategy', brandInput);
    return response.data;
  },

  async getFeatures(): Promise<any> {
    const response = await api.get('/features');
    return response.data;
  },

  // Health check
  async healthCheck(): Promise<any> {
    const response = await api.get('/health');
    return response.data;
  },
};

export default api;
