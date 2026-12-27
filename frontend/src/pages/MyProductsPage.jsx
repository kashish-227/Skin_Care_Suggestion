import React, { useState, useEffect } from 'react';
import { productService } from '../services/productService';
import { 
  Package, 
  Plus, 
  Trash2, 
  Calendar, 
  CheckCircle2, 
  AlertCircle, 
  Sparkles,
  RefreshCw,
  Tag
} from 'lucide-react';

export const MyProductsPage = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [formData, setFormData] = useState({
    product_name: '',
    brand: '',
    category: 'cleanser',
    usage_frequency: 'daily',
    ingredients: ''
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      const data = await productService.getUserProducts();
      setProducts(data || []);
    } catch (err) {
      console.error('Failed to load user products:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddProduct = async (e) => {
    e.preventDefault();
    if (!formData.product_name || !formData.brand) return;
    try {
      setSubmitting(true);
      setError(null);
      const ingList = formData.ingredients
        ? formData.ingredients.split(',').map((s) => s.trim()).filter(Boolean)
        : [];
      
      await productService.addUserProduct({
        product_name: formData.product_name,
        brand: formData.brand,
        category: formData.category,
        usage_frequency: formData.usage_frequency,
        ingredients: ingList
      });

      setShowAddModal(false);
      setFormData({
        product_name: '',
        brand: '',
        category: 'cleanser',
        usage_frequency: 'daily',
        ingredients: ''
      });
      fetchProducts();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add product.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Remove this product from your shelf?')) return;
    try {
      await productService.deleteUserProduct(id);
      setProducts((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      console.error('Failed to remove product:', err);
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold uppercase tracking-wider mb-2">
            <Package className="w-3.5 h-3.5" /> Skincare Cabinet
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
            My Product Shelf
          </h1>
          <p className="text-stone-600 text-sm max-w-xl mt-1">
            Store products you actually own and use. All AI routine and daily tracking workflows incorporate these items into your schedule.
          </p>
        </div>

        <button
          onClick={() => setShowAddModal(true)}
          className="flex items-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-5 py-3 rounded-xl shadow-md transition-all self-start sm:self-auto text-sm"
        >
          <Plus className="w-4 h-4" /> Add Product
        </button>
      </div>

      {/* Products Grid */}
      {loading ? (
        <div className="flex items-center justify-center min-h-[300px]">
          <RefreshCw className="w-8 h-8 text-stone-400 animate-spin" />
        </div>
      ) : products.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {products.map((item) => (
            <div
              key={item.id}
              className="bg-white rounded-3xl border border-stone-200 p-6 flex flex-col justify-between shadow-sm space-y-4"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-bold text-emerald-600 uppercase tracking-widest">{item.brand}</span>
                    <h3 className="font-serif text-lg font-bold text-stone-900">{item.product_name}</h3>
                  </div>
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="text-stone-400 hover:text-red-500 p-1.5 rounded-lg transition-colors"
                    title="Remove from shelf"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                <div className="flex items-center gap-2 text-xs">
                  <span className="px-2.5 py-1 rounded-lg bg-stone-100 text-stone-700 font-medium capitalize">
                    {item.category}
                  </span>
                  <span className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-800 font-medium capitalize">
                    {item.usage_frequency || 'Daily'}
                  </span>
                </div>

                {item.ingredients && item.ingredients.length > 0 && (
                  <div className="space-y-1">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider">Ingredients</span>
                    <p className="text-xs text-stone-600 line-clamp-2">
                      {Array.isArray(item.ingredients) ? item.ingredients.join(', ') : item.ingredients}
                    </p>
                  </div>
                )}
              </div>

              <div className="pt-3 border-t border-stone-100 text-[11px] text-stone-400">
                Added {new Date(item.created_at || Date.now()).toLocaleDateString()}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-3xl p-12 border border-stone-200 shadow-sm text-center space-y-4">
          <div className="w-16 h-16 rounded-full bg-stone-100 text-stone-400 flex items-center justify-center mx-auto">
            <Package className="w-8 h-8" />
          </div>
          <div className="space-y-1">
            <h3 className="font-serif text-xl font-bold text-stone-800">Your Shelf is Empty</h3>
            <p className="text-xs text-stone-500 max-w-sm mx-auto">
              Add your current cleansers, moisturizers, serums, or sunscreens. The AI routine generator will automatically incorporate them.
            </p>
          </div>
          <button
            onClick={() => setShowAddModal(true)}
            className="inline-flex items-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-5 py-2.5 rounded-xl text-xs shadow-sm transition-all"
          >
            <Plus className="w-4 h-4" /> Add Your First Product
          </button>
        </div>
      )}

      {/* Add Product Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl p-6 sm:p-8 max-w-lg w-full shadow-2xl border border-stone-200 space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="font-serif text-xl font-bold text-stone-900">Add Product to Shelf</h2>
              <button 
                onClick={() => setShowAddModal(false)}
                className="text-stone-400 hover:text-stone-700 text-sm font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleAddProduct} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-stone-700 uppercase">Product Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. CeraVe Hydrating Cleanser"
                  value={formData.product_name}
                  onChange={(e) => setFormData({ ...formData, product_name: e.target.value })}
                  className="w-full px-4 py-2.5 rounded-xl border border-stone-300 text-sm focus:ring-2 focus:ring-stone-900 outline-none"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-stone-700 uppercase">Brand *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. CeraVe, The Ordinary, La Roche-Posay"
                  value={formData.brand}
                  onChange={(e) => setFormData({ ...formData, brand: e.target.value })}
                  className="w-full px-4 py-2.5 rounded-xl border border-stone-300 text-sm focus:ring-2 focus:ring-stone-900 outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <label className="text-xs font-bold text-stone-700 uppercase">Category</label>
                  <select
                    value={formData.category}
                    onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                    className="w-full px-4 py-2.5 rounded-xl border border-stone-300 text-sm bg-white focus:ring-2 focus:ring-stone-900 outline-none"
                  >
                    <option value="cleanser">Cleanser</option>
                    <option value="moisturizer">Moisturizer</option>
                    <option value="serum">Serum / Treatment</option>
                    <option value="sunscreen">Sunscreen / SPF</option>
                    <option value="toner">Toner / Essence</option>
                    <option value="exfoliant">Exfoliant</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-bold text-stone-700 uppercase">Frequency</label>
                  <select
                    value={formData.usage_frequency}
                    onChange={(e) => setFormData({ ...formData, usage_frequency: e.target.value })}
                    className="w-full px-4 py-2.5 rounded-xl border border-stone-300 text-sm bg-white focus:ring-2 focus:ring-stone-900 outline-none"
                  >
                    <option value="daily">Daily</option>
                    <option value="morning_only">Morning Only</option>
                    <option value="evening_only">Evening Only</option>
                    <option value="2-3_times_week">2-3 Times / Week</option>
                    <option value="as_needed">As Needed</option>
                  </select>
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-stone-700 uppercase">Ingredients (Optional, comma-separated)</label>
                <textarea
                  rows="2"
                  placeholder="e.g. Niacinamide, Hyaluronic Acid, Ceramides"
                  value={formData.ingredients}
                  onChange={(e) => setFormData({ ...formData, ingredients: e.target.value })}
                  className="w-full px-4 py-2 rounded-xl border border-stone-300 text-sm focus:ring-2 focus:ring-stone-900 outline-none"
                />
              </div>

              {error && (
                <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs">
                  {error}
                </div>
              )}

              <div className="flex justify-end gap-3 pt-3">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2.5 rounded-xl text-xs font-medium text-stone-600 hover:bg-stone-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="px-6 py-2.5 rounded-xl text-xs font-medium bg-stone-900 hover:bg-stone-800 text-white shadow-md disabled:bg-stone-300"
                >
                  {submitting ? 'Saving...' : 'Save to Shelf'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

