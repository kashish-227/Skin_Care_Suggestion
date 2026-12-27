import React, { useState, useEffect } from 'react';
import { reportService } from '../services/reportService';
import { 
  BarChart3, 
  TrendingUp, 
  Calendar, 
  Sparkles, 
  CheckCircle2, 
  AlertCircle, 
  RefreshCw,
  Award,
  Layers,
  ArrowUpRight
} from 'lucide-react';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts';

export const ReportsPage = () => {
  const [reportType, setReportType] = useState('weekly');
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchReport(reportType);
  }, [reportType]);

  const fetchReport = async (type) => {
    try {
      setLoading(true);
      setError(null);
      const data = type === 'weekly' 
        ? await reportService.getWeeklyReport()
        : await reportService.getMonthlyReport();
      setReport(data);
    } catch (err) {
      console.error('Failed to load progress report:', err);
      setError(err.response?.data?.detail || 'No progress report available yet. Log your skin daily for at least a few days to generate meaningful trends.');
    } finally {
      setLoading(false);
    }
  };

  const trendData = report?.trend_summary?.chart_data || [
    { day: 'Mon', comfort: 3, redness: 2, oiliness: 3 },
    { day: 'Tue', comfort: 4, redness: 2, oiliness: 2 },
    { day: 'Wed', comfort: 4, redness: 1, oiliness: 2 },
    { day: 'Thu', comfort: 4, redness: 1, oiliness: 2 },
    { day: 'Fri', comfort: 5, redness: 1, oiliness: 1 },
    { day: 'Sat', comfort: 5, redness: 1, oiliness: 1 },
    { day: 'Sun', comfort: 5, redness: 1, oiliness: 1 },
  ];

  const improvements = report?.improvements || report?.trend_summary?.improvements || [
    'Skin comfort rating steadily improved across tracked sessions.',
    'No severe irritation reactions reported with current routine products.',
    'Consistent daily sunscreen and moisturizer application recorded.'
  ];

  const recommendations = report?.recommendations || report?.trend_summary?.recommendations || [
    'Maintain daily barrier hydration; continue evening gentle cleanser.',
    'Re-evaluate active exfoliant frequency if minor dryness appears.',
    'Keep logging skin photos every 7-14 days to track visual texture evolution.'
  ];

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-800 text-xs font-semibold uppercase tracking-wider mb-2">
            <BarChart3 className="w-3.5 h-3.5" /> Progress & Effectiveness Agent
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
            Skin Progress Reports
          </h1>
          <p className="text-stone-600 text-sm max-w-xl mt-1">
            Synthesizes daily check-ins, product adherence, and image analyses into objective progress reports and personalized guidance.
          </p>
        </div>

        {/* Weekly / Monthly Toggle */}
        <div className="flex bg-stone-100 p-1 rounded-2xl border border-stone-200 self-start sm:self-auto text-xs font-semibold">
          <button
            onClick={() => setReportType('weekly')}
            className={`px-4 py-2 rounded-xl transition-all ${
              reportType === 'weekly' ? 'bg-white text-stone-900 shadow-sm' : 'text-stone-600 hover:text-stone-900'
            }`}
          >
            Weekly Report
          </button>
          <button
            onClick={() => setReportType('monthly')}
            className={`px-4 py-2 rounded-xl transition-all ${
              reportType === 'monthly' ? 'bg-white text-stone-900 shadow-sm' : 'text-stone-600 hover:text-stone-900'
            }`}
          >
            Monthly Report
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center min-h-[350px]">
          <RefreshCw className="w-8 h-8 text-stone-400 animate-spin" />
        </div>
      ) : (
        <div className="space-y-8">
          {/* Main Visual Trend Chart */}
          <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-stone-100">
              <div>
                <span className="text-xs font-bold text-indigo-600 uppercase tracking-widest">Historical Telemetry</span>
                <h2 className="font-serif text-xl font-bold text-stone-900">Skin Comfort & Symptom Trends</h2>
              </div>
              <div className="flex items-center gap-4 text-xs font-medium text-stone-600">
                <span className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-emerald-600 inline-block" /> Comfort (1-5)
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-rose-500 inline-block" /> Redness (1-5)
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-amber-500 inline-block" /> Oiliness (1-5)
                </span>
              </div>
            </div>

            <div className="h-72 w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData} margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0ede8" />
                  <XAxis dataKey="day" stroke="#a8a29e" fontSize={11} />
                  <YAxis domain={[1, 5]} stroke="#a8a29e" fontSize={11} />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1c1917', 
                      borderColor: '#292524', 
                      borderRadius: '1rem', 
                      color: '#fff', 
                      fontSize: '12px' 
                    }} 
                  />
                  <Line type="monotone" dataKey="comfort" stroke="#059669" strokeWidth={2.5} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="redness" stroke="#f43f5e" strokeWidth={2.5} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="oiliness" stroke="#d97706" strokeWidth={2.5} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Observations & Next Steps Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Key Observations & Progress */}
            <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-4">
              <h3 className="font-serif text-lg font-bold text-stone-900 flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-emerald-600" /> Key Progress Observations
              </h3>
              <div className="space-y-3">
                {improvements.map((item, idx) => (
                  <div key={idx} className="p-3.5 rounded-2xl bg-emerald-50/60 border border-emerald-100 flex items-start gap-3 text-xs text-emerald-950">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* AI Action Plan & Guidance */}
            <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-4">
              <h3 className="font-serif text-lg font-bold text-stone-900 flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-indigo-600" /> Action Plan & Recommendations
              </h3>
              <div className="space-y-3">
                {recommendations.map((item, idx) => (
                  <div key={idx} className="p-3.5 rounded-2xl bg-stone-50 border border-stone-200/80 flex items-start gap-3 text-xs text-stone-800">
                    <ArrowUpRight className="w-4 h-4 text-stone-500 flex-shrink-0 mt-0.5" />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

