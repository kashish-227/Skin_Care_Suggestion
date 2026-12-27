import React, { useState } from 'react';
import { productService } from '../services/productService';
import { 
  Compass, 
  Search, 
  Sparkles, 
  CheckCircle2, 
  AlertTriangle, 
  ShieldCheck, 
  ExternalLink, 
  Plus, 
  RefreshCw,
  Star,
  Layers,
  ChevronDown,
  Info
} from 'lucide-react';

export const ProductsPage = () => {
  const [category, setCategory] = useState('cleanser');
  const [skincareGoal, setSkincareGoal] = useState('');
  const [loading, setLoading] = useState(false);
  const [researchResult, setResearchResult] = useState(null);
  const [addingId, setAddingId] = useState(null);
  const [addedIds, setAddedIds] = useState(new Set());
  const [error, setError] = useState(null);

  const categories = [
    { id: 'cleanser', label: 'Cleanser' },
    { id: 'moisturizer', label: 'Moisturizer' },
    { id: 'serum', label: 'Serum / Treatment' },
    { id: 'sunscreen', label: 'Sunscreen / SPF' },
    { id: 'toner', label: 'Toner / Essence' },
    { id: 'exfoliant', label: 'Exfoliant / Peel' },
  ];

  const handleSearch = async (e) => {
    if (e) e.preventDefault();
    try {
      setLoading(true);
      setError(null);
      const res = await productService.researchProducts(category, skincareGoal, 5);
      setResearchResult(res);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to research skincare products. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleAddToMyProducts = async (product) => {
    try {
      setAddingId(product.id || product.product_name);
      await productService.addUserProduct({
        product_name: product.product_name,
        brand: product.brand,
        category: product.category || category,
        ingredients: product.ingredients || product.ingredient_data || [],
        usage_frequency: 'daily'
      });
      setAddedIds((prev) => new Set(prev).add(product.id || product.product_name));
    } catch (err) {
      console.error('Failed to add product to shelf:', err);
    } finally {
      setAddingId(null);
    }
  };

  const recs = researchResult?.recommendations || [];
  const discovered = recs.length > 0
    ? recs.map((r) => ({
        ...(r.product || {}),
        recommendation_reason: r.recommendation_reason,
        pros: r.pros || [],
        cautions: r.cautions || [],
        suitability_match: r.suitability_match || 'high'
      }))
    : (researchResult?.discovered_products || []);
  const comparisons = researchResult?.comparison_results || recs;
  const safetyReviews = researchResult?.safety_results || [];

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div>
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-800 text-xs font-semibold uppercase tracking-wider mb-2">
          <Compass className="w-3.5 h-3.5" /> Autonomous Product Research
        </div>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
          Discover & Compare Skincare
        </h1>
        <p className="text-stone-600 text-sm max-w-2xl mt-1">
          Search products dynamically researched by AI agents from online sources. Products are evaluated against your skin type, sensitivities, and scientific ingredient knowledge.
        </p>
      </div>

      {/* Research Query Box */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-6">
        <form onSubmit={handleSearch} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-12 gap-4 items-end">
            {/* Category Select */}
            <div className="md:col-span-4 space-y-1.5">
              <label className="text-xs font-bold text-stone-700 uppercase tracking-wider">
                Product Category
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-4 py-3 rounded-xl border border-stone-300 bg-white text-stone-800 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>{c.label}</option>
                ))}
              </select>
            </div>

            {/* Skincare Goal Input */}
            <div className="md:col-span-5 space-y-1.5">
              <label className="text-xs font-bold text-stone-700 uppercase tracking-wider">
                Specific Target / Concern (Optional)
              </label>
              <input
                type="text"
                placeholder="e.g. barrier repair, redness, hormonal breakouts, hydration"
                value={skincareGoal}
                onChange={(e) => setSkincareGoal(e.target.value)}
                className="w-full px-4 py-3 rounded-xl border border-stone-300 text-stone-800 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900"
              />
            </div>

            {/* Search Button */}
            <div className="md:col-span-3">
              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 px-6 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all shadow-md disabled:bg-stone-300 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    Agent Researching...
                  </>
                ) : (
                  <>
                    <Search className="w-4 h-4 text-amber-400" />
                    Research Products
                  </>
                )}
              </button>
            </div>
          </div>
        </form>

        {error && (
          <div className="p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Results Section */}
      {discovered.length > 0 ? (
        <div className="space-y-8">
          {/* Comparison & Recommendations Banner */}
          {comparisons.length > 0 && (
            <div className="bg-gradient-to-r from-stone-900 via-stone-800 to-stone-900 rounded-3xl p-6 sm:p-8 text-white space-y-4">
              <div className="flex items-center gap-2 text-rose-300 text-xs font-bold uppercase tracking-wider">
                <Sparkles className="w-4 h-4" /> AI Comparative Synthesis
              </div>
              <h2 className="text-xl font-serif font-bold">Top Recommendations for Your Skin Profile</h2>
              <p className="text-stone-300 text-xs leading-relaxed max-w-3xl">
                The Product Comparison Agent ranked these products considering your skin type, budget, and active ingredient formulation.
              </p>
            </div>
          )}

          {/* Product Cards Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {discovered.map((prod, idx) => {
              const prodId = prod.id || prod.product_name;
              const isAdded = addedIds.has(prodId);
              const safety = safetyReviews.find(s => s.product_name === prod.product_name) || {};
              const comparison = comparisons.find(c => c.product_name === prod.product_name) || {};

              return (
                <div 
                  key={idx} 
                  className="bg-white rounded-3xl border border-stone-200 p-6 flex flex-col justify-between shadow-sm hover:shadow-md transition-shadow space-y-5"
                >
                  <div className="space-y-4">
                    {/* Header info */}
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <span className="text-[11px] font-bold text-rose-600 uppercase tracking-widest">{prod.brand}</span>
                        <h3 className="font-serif text-lg font-bold text-stone-900 leading-snug">{prod.product_name}</h3>
                      </div>
                      {comparison.suitability_score && (
                        <div className="px-2.5 py-1 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-bold flex items-center gap-1 flex-shrink-0">
                          <Star className="w-3 h-3 fill-emerald-600" />
                          <span>{comparison.suitability_score}%</span>
                        </div>
                      )}
                    </div>

                    {/* Price & Category */}
                    <div className="flex items-center gap-3 text-xs text-stone-600">
                      {prod.price != null && (
                        <span className="font-semibold text-stone-900">
                          ${typeof prod.price === 'number' ? prod.price.toFixed(2) : prod.price}
                        </span>
                      )}
                      <span className="px-2 py-0.5 rounded-md bg-stone-100 text-stone-600 capitalize">
                        {prod.category || category}
                      </span>
                      {prod.suitability_match && (
                        <span className="px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-800 font-semibold uppercase text-[10px]">
                          Match: {prod.suitability_match}
                        </span>
                      )}
                    </div>

                    {/* AI Recommendation Reason */}
                    {prod.recommendation_reason && (
                      <div className="p-3 rounded-2xl bg-amber-50/70 border border-amber-200/80 text-xs text-amber-950 space-y-1">
                        <div className="font-bold flex items-center gap-1.5 text-amber-800">
                          <Sparkles className="w-3.5 h-3.5" /> Skincare AI Match
                        </div>
                        <p className="text-[11px] leading-relaxed opacity-90">{prod.recommendation_reason}</p>
                      </div>
                    )}

                    {/* Description */}
                    {prod.description && (
                      <p className="text-xs text-stone-600 line-clamp-3 leading-relaxed">
                        {prod.description}
                      </p>
                    )}

                    {/* Safety Assessment */}
                    {safety.safety_rating && (
                      <div className={`p-3 rounded-xl text-xs flex items-start gap-2 ${
                        safety.safety_rating === 'safe' 
                          ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' 
                          : 'bg-amber-50 text-amber-900 border border-amber-200'
                      }`}>
                        <ShieldCheck className="w-4 h-4 flex-shrink-0 mt-0.5" />
                        <div>
                          <div className="font-bold capitalize">Safety: {safety.safety_rating}</div>
                          <div className="text-[11px] opacity-90">{safety.safety_notes || 'No conflicting ingredients for your profile.'}</div>
                        </div>
                      </div>
                    )}

                    {/* Highlighted Key Ingredients */}
                    {prod.ingredient_data && (
                      <div className="space-y-1.5">
                        <span className="text-[10px] font-bold text-stone-500 uppercase tracking-wider">Key Ingredients</span>
                        <div className="flex flex-wrap gap-1.5">
                          {Array.isArray(prod.ingredient_data) ? (
                            prod.ingredient_data.slice(0, 4).map((ing, i) => (
                              <span key={i} className="px-2 py-0.5 rounded-md bg-stone-100 text-stone-700 text-[11px]">
                                {typeof ing === 'string' ? ing : ing.name}
                              </span>
                            ))
                          ) : (
                            <span className="text-xs text-stone-500">Verified ingredient formulation</span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="pt-4 border-t border-stone-100 flex items-center justify-between gap-3">
                    {prod.source_url ? (
                      <a
                        href={prod.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs font-medium text-stone-600 hover:text-stone-900 flex items-center gap-1"
                      >
                        Source <ExternalLink className="w-3 h-3" />
                      </a>
                    ) : <div />}

                    <button
                      onClick={() => handleAddToMyProducts(prod)}
                      disabled={isAdded || addingId === prodId}
                      className={`px-4 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-all ${
                        isAdded
                          ? 'bg-emerald-100 text-emerald-800 cursor-default'
                          : 'bg-stone-900 hover:bg-stone-800 text-white shadow-sm'
                      }`}
                    >
                      {isAdded ? (
                        <>
                          <CheckCircle2 className="w-3.5 h-3.5" /> On My Shelf
                        </>
                      ) : addingId === prodId ? (
                        <>
                          <RefreshCw className="w-3.5 h-3.5 animate-spin" /> Adding...
                        </>
                      ) : (
                        <>
                          <Plus className="w-3.5 h-3.5" /> Add to Shelf
                        </>
                      )}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : !loading && (
        <div className="bg-white rounded-3xl p-12 border border-stone-200 shadow-sm text-center space-y-4">
          <div className="w-16 h-16 rounded-full bg-stone-100 text-stone-400 flex items-center justify-center mx-auto">
            <Compass className="w-8 h-8" />
          </div>
          <div className="space-y-1">
            <h3 className="font-serif text-xl font-bold text-stone-800">Ready to Discover Skincare</h3>
            <p className="text-xs text-stone-500 max-w-sm mx-auto">
              Select a category and goal above. Our AI agents search verified product databases and live skincare sources in real-time.
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

