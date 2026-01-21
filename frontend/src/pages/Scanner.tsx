import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Scan, Loader2, AlertCircle, Plus, X } from 'lucide-react';
import { aeoAPI, BrandInput } from '../services/api';

const Scanner = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [scanType, setScanType] = useState<'quick' | 'full'>('full');

  const [formData, setFormData] = useState({
    brand_name: '',
    website_url: '',
    categories: [''],
    competitor_urls: [''],
    scan_depth: 'standard' as 'quick' | 'standard' | 'deep',
  });

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleCategoryChange = (index: number, value: string) => {
    const newCategories = [...formData.categories];
    newCategories[index] = value;
    setFormData({ ...formData, categories: newCategories });
  };

  const addCategory = () => {
    setFormData({ ...formData, categories: [...formData.categories, ''] });
  };

  const removeCategory = (index: number) => {
    const newCategories = formData.categories.filter((_, i) => i !== index);
    setFormData({ ...formData, categories: newCategories });
  };

  const handleCompetitorChange = (index: number, value: string) => {
    const newCompetitors = [...formData.competitor_urls];
    newCompetitors[index] = value;
    setFormData({ ...formData, competitor_urls: newCompetitors });
  };

  const addCompetitor = () => {
    setFormData({ ...formData, competitor_urls: [...formData.competitor_urls, ''] });
  };

  const removeCompetitor = (index: number) => {
    const newCompetitors = formData.competitor_urls.filter((_, i) => i !== index);
    setFormData({ ...formData, competitor_urls: newCompetitors });
  };

  const handleQuickScan = async () => {
    if (!formData.brand_name || !formData.categories[0]) {
      setError('Brand name and at least one category are required for quick scan');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await aeoAPI.quickScan(formData.brand_name, formData.categories[0]);
      navigate(`/results/${encodeURIComponent(formData.brand_name)}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to run quick scan');
      setLoading(false);
    }
  };

  const handleFullScan = async () => {
    if (!formData.brand_name || !formData.website_url || !formData.categories[0]) {
      setError('Brand name, website URL, and at least one category are required');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const brandInput: BrandInput = {
        brand_name: formData.brand_name,
        website_url: formData.website_url,
        categories: formData.categories.filter((c) => c.trim() !== ''),
        competitor_urls: formData.competitor_urls.filter((c) => c.trim() !== ''),
      };

      await aeoAPI.scanBrand({
        brand_input: brandInput,
        scan_depth: formData.scan_depth,
      });

      navigate(`/results/${encodeURIComponent(formData.brand_name)}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to run full scan');
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (scanType === 'quick') {
      await handleQuickScan();
    } else {
      await handleFullScan();
    }
  };

  return (
    <div className="p-6 lg:p-8 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">AEO Scanner</h1>
        <p className="text-gray-600">
          Analyze your brand's visibility across AI search engines
        </p>
      </div>

      {/* Scan Type Selector */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <h3 className="font-semibold text-gray-900 mb-4">Scan Type</h3>
        <div className="grid md:grid-cols-2 gap-4">
          <button
            type="button"
            onClick={() => setScanType('quick')}
            className={`p-4 rounded-lg border-2 text-left transition-colors ${
              scanType === 'quick'
                ? 'border-primary-600 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <h4 className="font-semibold text-gray-900 mb-2">Quick Scan</h4>
            <p className="text-sm text-gray-600">
              Basic visibility check (3 prompts, 1 engine, ~30 seconds)
            </p>
          </button>
          <button
            type="button"
            onClick={() => setScanType('full')}
            className={`p-4 rounded-lg border-2 text-left transition-colors ${
              scanType === 'full'
                ? 'border-primary-600 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <h4 className="font-semibold text-gray-900 mb-2">Full Scan</h4>
            <p className="text-sm text-gray-600">
              Complete AEO analysis (20+ prompts, 4 engines, 2-3 minutes)
            </p>
          </button>
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="space-y-6">
          {/* Brand Name */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Brand Name *
            </label>
            <input
              type="text"
              name="brand_name"
              value={formData.brand_name}
              onChange={handleInputChange}
              placeholder="e.g., Acme Supplements"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              required
            />
          </div>

          {/* Website URL (Full scan only) */}
          {scanType === 'full' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Website URL *
              </label>
              <input
                type="url"
                name="website_url"
                value={formData.website_url}
                onChange={handleInputChange}
                placeholder="https://yourbrand.com"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                required={scanType === 'full'}
              />
            </div>
          )}

          {/* Categories */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Product Categories *
            </label>
            {formData.categories.map((category, index) => (
              <div key={index} className="flex space-x-2 mb-2">
                <input
                  type="text"
                  value={category}
                  onChange={(e) => handleCategoryChange(index, e.target.value)}
                  placeholder="e.g., protein powder, supplements"
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  required={index === 0}
                />
                {formData.categories.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeCategory(index)}
                    className="p-2 text-gray-500 hover:text-red-600"
                  >
                    <X size={20} />
                  </button>
                )}
              </div>
            ))}
            <button
              type="button"
              onClick={addCategory}
              className="flex items-center space-x-2 text-primary-600 hover:text-primary-700 font-medium mt-2"
            >
              <Plus size={16} />
              <span>Add Category</span>
            </button>
          </div>

          {/* Competitor URLs (Full scan only) */}
          {scanType === 'full' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Competitor URLs (Optional)
              </label>
              {formData.competitor_urls.map((url, index) => (
                <div key={index} className="flex space-x-2 mb-2">
                  <input
                    type="url"
                    value={url}
                    onChange={(e) => handleCompetitorChange(index, e.target.value)}
                    placeholder="https://competitor.com"
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  />
                  {formData.competitor_urls.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeCompetitor(index)}
                      className="p-2 text-gray-500 hover:text-red-600"
                    >
                      <X size={20} />
                    </button>
                  )}
                </div>
              ))}
              <button
                type="button"
                onClick={addCompetitor}
                className="flex items-center space-x-2 text-primary-600 hover:text-primary-700 font-medium mt-2"
              >
                <Plus size={16} />
                <span>Add Competitor</span>
              </button>
            </div>
          )}

          {/* Scan Depth (Full scan only) */}
          {scanType === 'full' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Scan Depth
              </label>
              <select
                name="scan_depth"
                value={formData.scan_depth}
                onChange={handleInputChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              >
                <option value="quick">Quick (10 prompts)</option>
                <option value="standard">Standard (20 prompts)</option>
                <option value="deep">Deep (50 prompts)</option>
              </select>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="flex items-start space-x-2 p-4 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={20} />
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="w-full flex items-center justify-center space-x-2 bg-primary-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-primary-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 className="animate-spin" size={20} />
                <span>Scanning...</span>
              </>
            ) : (
              <>
                <Scan size={20} />
                <span>Run {scanType === 'quick' ? 'Quick' : 'Full'} Scan</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default Scanner;
