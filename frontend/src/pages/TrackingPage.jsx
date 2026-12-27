import React, { useState, useEffect } from 'react';
import { trackingService } from '../services/trackingService';
import { productService } from '../services/productService';
import { 
  Activity, 
  Calendar, 
  Camera, 
  CheckCircle2, 
  AlertTriangle, 
  Plus, 
  Clock, 
  Sparkles,
  RefreshCw,
  Sliders,
  Check
} from 'lucide-react';

export const TrackingPage = () => {
  const [history, setHistory] = useState([]);
  const [userProducts, setUserProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  // Form State
  const [logDate, setLogDate] = useState(new Date().toISOString().split('T')[0]);
  const [dryness, setDryness] = useState(2);
  const [oiliness, setOiliness] = useState(2);
  const [redness, setRedness] = useState(1);
  const [breakouts, setBreakouts] = useState(1);
  const [overallComfort, setOverallComfort] = useState(4);
  const [usedProductIds, setUsedProductIds] = useState(new Set());
  const [irritationReport, setIrritationReport] = useState('');
  const [photoFile, setPhotoFile] = useState(null);

  useEffect(() => {
    fetchInitialData();
  }, []);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      const [histData, prodsData] = await Promise.all([
        trackingService.getTrackingHistory().catch(() => []),
        productService.getUserProducts().catch(() => [])
      ]);
      setHistory(histData || []);
      setUserProducts(prodsData || []);
      // default check all active products
      if (prodsData && prodsData.length > 0) {
        setUsedProductIds(new Set(prodsData.map((p) => p.id)));
      }
    } catch (err) {
      console.error('Failed to load tracking data:', err);
    } finally {
      setLoading(false);
    }
  };

  const toggleProductUsed = (id) => {
    setUsedProductIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      setSubmitting(true);
      setErrorMsg(null);
      setSuccessMsg(null);

      const observations = {
        dryness_level: dryness,
        oiliness_level: oiliness,
        redness_level: redness,
        breakouts_level: breakouts,
        comfort_rating: overallComfort
      };

      const usedList = Array.from(usedProductIds);
      const skippedList = userProducts
        .filter((p) => !usedProductIds.has(p.id))
        .map((p) => p.id);

      const formData = new FormData();
      formData.append('log_date_str', logDate);
      formData.append('observations_json', JSON.stringify(observations));
      formData.append('products_used_json', JSON.stringify(usedList));
      formData.append('products_skipped_json', JSON.stringify(skippedList));
      if (irritationReport) {
        formData.append('irritation_report', irritationReport);
      }
      if (photoFile) {
        formData.append('image', photoFile);
      }

      await trackingService.submitDailyLog(formData);
      setSuccessMsg('Daily skin observation recorded successfully!');
      setPhotoFile(null);
      setIrritationReport('');
      fetchInitialData();
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Failed to submit daily tracking log.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div>
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold uppercase tracking-wider mb-2">
          <Activity className="w-3.5 h-3.5" /> Skin Journey Tracking
        </div>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
          Daily Skin Tracking
        </h1>
        <p className="text-stone-600 text-sm max-w-2xl mt-1">
          Record daily observations and products used. The Tracking and Effectiveness Agents evaluate your trends over time without making unsupported medical claims.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Form Column */}
        <div className="lg:col-span-7 space-y-6">
          <form onSubmit={handleSubmit} className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-stone-100">
              <h2 className="font-serif text-xl font-bold text-stone-900">Today’s Check-In</h2>
              <input
                type="date"
                value={logDate}
                onChange={(e) => setLogDate(e.target.value)}
                className="px-3 py-1.5 rounded-xl border border-stone-300 text-xs text-stone-800 focus:ring-2 focus:ring-stone-900 outline-none"
              />
            </div>

            {/* Observation Sliders (1 to 5) */}
            <div className="space-y-4">
              <span className="text-xs font-bold text-stone-700 uppercase tracking-wider">
                Skin Sensations & Visible Attributes (1 = Minimal, 5 = High)
              </span>

              {[
                { label: 'Dryness / Tightness', val: dryness, set: setDryness },
                { label: 'Oiliness / Visible Shine', val: oiliness, set: setOiliness },
                { label: 'Redness / Sensitivity', val: redness, set: setRedness },
                { label: 'Blemish / Breakout Activity', val: breakouts, set: setBreakouts },
                { label: 'Overall Skin Comfort', val: overallComfort, set: setOverallComfort },
              ].map((item, idx) => (
                <div key={idx} className="p-3.5 rounded-2xl bg-stone-50 border border-stone-200/80 space-y-2">
                  <div className="flex justify-between items-center text-xs font-medium text-stone-800">
                    <span>{item.label}</span>
                    <span className="font-bold text-rose-700 px-2 py-0.5 rounded bg-rose-50 border border-rose-200">
                      Level {item.val}
                    </span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="5"
                    value={item.val}
                    onChange={(e) => item.set(Number(e.target.value))}
                    className="w-full accent-stone-900 cursor-pointer"
                  />
                </div>
              ))}
            </div>

            {/* Products Used Checklist */}
            {userProducts.length > 0 && (
              <div className="space-y-3 pt-2">
                <span className="text-xs font-bold text-stone-700 uppercase tracking-wider">
                  Products Used Today
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {userProducts.map((p) => {
                    const checked = usedProductIds.has(p.id);
                    return (
                      <button
                        type="button"
                        key={p.id}
                        onClick={() => toggleProductUsed(p.id)}
                        className={`p-3 rounded-2xl border text-left flex items-center justify-between transition-colors ${
                          checked
                            ? 'border-emerald-300 bg-emerald-50/70 text-emerald-900'
                            : 'border-stone-200 bg-stone-50 text-stone-500'
                        }`}
                      >
                        <div className="text-xs truncate pr-2">
                          <div className="font-bold truncate">{p.product_name}</div>
                          <div className="text-[10px] capitalize opacity-80">{p.brand} • {p.category}</div>
                        </div>
                        <div className={`w-5 h-5 rounded-lg flex items-center justify-center flex-shrink-0 ${
                          checked ? 'bg-emerald-600 text-white' : 'border border-stone-300'
                        }`}>
                          {checked && <Check className="w-3.5 h-3.5" />}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Irritation / Symptom Report */}
            <div className="space-y-1.5 pt-2">
              <label className="text-xs font-bold text-stone-700 uppercase tracking-wider">
                Any Unusual Irritation or Notes? (Optional)
              </label>
              <textarea
                rows="2"
                placeholder="e.g. slight stinging after applying vitamin C serum, or feeling well hydrated"
                value={irritationReport}
                onChange={(e) => setIrritationReport(e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-stone-300 text-xs focus:ring-2 focus:ring-stone-900 outline-none"
              />
            </div>

            {/* Optional Daily Photo */}
            <div className="space-y-1.5">
              <label className="text-xs font-bold text-stone-700 uppercase tracking-wider flex items-center gap-1.5">
                <Camera className="w-3.5 h-3.5" /> Optional Progress Photo
              </label>
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setPhotoFile(e.target.files?.[0] || null)}
                className="text-xs text-stone-600 file:mr-3 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-stone-100 file:text-stone-800 hover:file:bg-stone-200 cursor-pointer"
              />
            </div>

            {successMsg && (
              <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
                <span>{successMsg}</span>
              </div>
            )}

            {errorMsg && (
              <div className="p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                <span>{errorMsg}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-3.5 px-6 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all shadow-md disabled:bg-stone-400"
            >
              {submitting ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  Saving Daily Log...
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  Save Daily Check-In
                </>
              )}
            </button>
          </form>
        </div>

        {/* History Column */}
        <div className="lg:col-span-5 space-y-6">
          <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-4">
            <h3 className="font-serif text-lg font-bold text-stone-900 flex items-center gap-2">
              <Clock className="w-4 h-4 text-rose-600" /> Tracking History ({history.length})
            </h3>

            {loading ? (
              <div className="flex items-center justify-center py-12">
                <RefreshCw className="w-6 h-6 text-stone-400 animate-spin" />
              </div>
            ) : history.length > 0 ? (
              <div className="space-y-3 max-h-[600px] overflow-y-auto pr-1">
                {history.map((log) => {
                  const obs = log.observations || {};
                  return (
                    <div key={log.id} className="p-4 rounded-2xl bg-stone-50 border border-stone-200 space-y-2">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-bold text-stone-900">
                          {log.log_date || new Date(log.created_at).toLocaleDateString()}
                        </span>
                        {obs.comfort_rating && (
                          <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200">
                            Comfort: {obs.comfort_rating}/5
                          </span>
                        )}
                      </div>

                      <div className="grid grid-cols-2 gap-2 text-[11px] text-stone-600">
                        <div>Dryness: <span className="font-semibold text-stone-800">{obs.dryness_level || 'N/A'}</span></div>
                        <div>Oiliness: <span className="font-semibold text-stone-800">{obs.oiliness_level || 'N/A'}</span></div>
                        <div>Redness: <span className="font-semibold text-stone-800">{obs.redness_level || 'N/A'}</span></div>
                        <div>Breakouts: <span className="font-semibold text-stone-800">{obs.breakouts_level || 'N/A'}</span></div>
                      </div>

                      {log.irritation_report && (
                        <p className="text-xs text-amber-900 bg-amber-50 p-2 rounded-xl border border-amber-200/70">
                          <strong>Note:</strong> {log.irritation_report}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="p-8 text-center text-xs text-stone-400 space-y-1">
                <p>No tracking logs recorded yet.</p>
                <p>Submit your first daily check-in on the left.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

