import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { profileService } from '../services/profileService';
import { analysisService } from '../services/analysisService';
import { routineService } from '../services/routineService';
import { trackingService } from '../services/trackingService';
import { 
  Sparkles, 
  Camera, 
  Compass, 
  Calendar, 
  Activity, 
  MessageSquare, 
  ArrowRight, 
  CheckCircle2,
  Clock,
  ShieldCheck,
  Package
} from 'lucide-react';

export const DashboardPage = () => {
  const [profile, setProfile] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [routine, setRoutine] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchDashboardData() {
      try {
        const [profData, analysesData, routineData, historyData] = await Promise.all([
          profileService.getProfile().catch(() => null),
          analysisService.listAnalyses().catch(() => []),
          routineService.getActiveRoutine().catch(() => null),
          trackingService.getTrackingHistory().catch(() => [])
        ]);
        setProfile(profData);
        if (analysesData && analysesData.length > 0) {
          setAnalysis(analysesData[0]);
        }
        setRoutine(routineData);
        setHistory(historyData);
      } catch (err) {
        console.error("Dashboard data load error:", err);
      } finally {
        setLoading(false);
      }
    }
    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-stone-200 border-t-stone-900 rounded-full animate-spin" />
          <span className="text-xs text-stone-500 font-medium tracking-wider uppercase">Loading your skincare ecosystem...</span>
        </div>
      </div>
    );
  }

  const skinType = profile?.skin_type || 'Unspecified';
  const concerns = profile?.concerns || [];

  return (
    <div className="space-y-8">
      {/* Top Welcome Card */}
      <div className="bg-gradient-to-r from-stone-900 via-stone-800 to-stone-900 rounded-3xl p-8 text-white relative overflow-hidden shadow-sm">
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 border border-white/20 text-xs font-medium text-rose-300">
            <Sparkles className="w-3.5 h-3.5" /> LangGraph Connected Context Active
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold tracking-tight">
            Personalized Skincare Dashboard
          </h1>
          <p className="text-stone-300 text-sm leading-relaxed max-w-2xl">
            SkinMatch AI monitors your skin changes, tracks your product routine, and researches suitable cosmetic formulas 
            tailored to your <span className="text-white font-semibold capitalize">{skinType}</span> skin.
          </p>

          <div className="flex flex-wrap gap-2 pt-2">
            <span className="px-3 py-1 bg-white/10 rounded-lg text-xs font-medium text-stone-200 border border-white/10">
              Skin Type: <strong className="text-white capitalize">{skinType}</strong>
            </span>
            <span className="px-3 py-1 bg-white/10 rounded-lg text-xs font-medium text-stone-200 border border-white/10">
              Concerns: <strong className="text-white">{concerns.join(', ') || 'General Maintenance'}</strong>
            </span>
            {profile?.sensitivities?.length > 0 && (
              <span className="px-3 py-1 bg-rose-500/20 text-rose-200 rounded-lg text-xs font-medium border border-rose-500/30">
                Sensitivities: <strong>{profile.sensitivities.join(', ')}</strong>
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Main Grid: Analysis, Routine, Tracking */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Column 1: Baseline Skin Analysis */}
        <div className="bg-white rounded-3xl p-6 border border-stone-200 space-y-5 shadow-sm">
          <div className="flex justify-between items-center pb-3 border-b border-stone-100">
            <div className="flex items-center gap-2 text-stone-900 font-serif font-bold text-lg">
              <Camera className="w-5 h-5 text-amber-700" />
              Skin Analysis
            </div>
            <Link to="/analysis" className="text-xs text-rose-600 font-semibold hover:underline flex items-center gap-1">
              {analysis ? 'New Scan' : 'Start Scan'} <ArrowRight className="w-3 h-3" />
            </Link>
          </div>

          {analysis ? (
            <div className="space-y-4">
              {analysis.image_url && (
                <div className="relative h-44 rounded-2xl overflow-hidden bg-stone-100 border border-stone-200">
                  <img
                    src={analysis.image_url}
                    alt="Latest Skin Scan"
                    className="w-full h-full object-cover"
                  />
                  <div className="absolute top-2 right-2 bg-stone-900/80 backdrop-blur-md px-2.5 py-1 rounded-md text-[10px] text-white font-medium uppercase tracking-wider">
                    Quality: {analysis.image_quality}
                  </div>
                </div>
              )}

              <div className="space-y-2">
                <div className="text-xs text-stone-500 uppercase tracking-wider font-semibold">
                  Visible Cosmetic Observations
                </div>
                <div className="space-y-1.5">
                  {(analysis.analysis?.observations || []).slice(0, 3).map((obs, idx) => (
                    <div key={idx} className="p-2.5 rounded-xl bg-stone-50 border border-stone-200/60 text-xs text-stone-700 flex items-start gap-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                      <div>
                        <strong className="capitalize text-stone-900 block">{obs.type.replace('_', ' ')}</strong>
                        <span className="text-stone-500">{obs.description}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8 space-y-3">
              <div className="w-12 h-12 mx-auto rounded-full bg-stone-50 flex items-center justify-center text-stone-400 border border-dashed border-stone-300">
                <Camera className="w-6 h-6" />
              </div>
              <p className="text-xs text-stone-500 max-w-xs mx-auto">
                No baseline skin analysis uploaded yet. Take a quick photo to receive structured cosmetic observations.
              </p>
              <Link
                to="/analysis"
                className="inline-flex items-center gap-1.5 bg-stone-900 text-white text-xs font-medium px-4 py-2 rounded-xl"
              >
                Upload Photo <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          )}
        </div>

        {/* Column 2: Active Skincare Routine */}
        <div className="bg-white rounded-3xl p-6 border border-stone-200 space-y-5 shadow-sm">
          <div className="flex justify-between items-center pb-3 border-b border-stone-100">
            <div className="flex items-center gap-2 text-stone-900 font-serif font-bold text-lg">
              <Calendar className="w-5 h-5 text-rose-600" />
              Current Routine
            </div>
            <Link to="/routine" className="text-xs text-rose-600 font-semibold hover:underline flex items-center gap-1">
              Full View <ArrowRight className="w-3 h-3" />
            </Link>
          </div>

          {routine ? (
            <div className="space-y-4">
              <div>
                <span className="text-xs uppercase tracking-wider font-semibold text-stone-500 block mb-2">
                  Morning Steps (AM)
                </span>
                <div className="space-y-1.5">
                  {(routine.morning_steps || []).slice(0, 3).map((step, idx) => (
                    <div key={idx} className="p-2.5 rounded-xl bg-amber-50/60 border border-amber-200/50 flex justify-between items-center text-xs">
                      <span className="font-medium text-stone-800">{step.step_name}</span>
                      <span className="text-[10px] text-amber-800 bg-amber-100 px-2 py-0.5 rounded font-mono">
                        {step.product_type}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <span className="text-xs uppercase tracking-wider font-semibold text-stone-500 block mb-2">
                  Evening Steps (PM)
                </span>
                <div className="space-y-1.5">
                  {(routine.evening_steps || []).slice(0, 2).map((step, idx) => (
                    <div key={idx} className="p-2.5 rounded-xl bg-indigo-50/60 border border-indigo-200/50 flex justify-between items-center text-xs">
                      <span className="font-medium text-stone-800">{step.step_name}</span>
                      <span className="text-[10px] text-indigo-800 bg-indigo-100 px-2 py-0.5 rounded font-mono">
                        {step.product_type}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8 space-y-3">
              <div className="w-12 h-12 mx-auto rounded-full bg-stone-50 flex items-center justify-center text-stone-400 border border-dashed border-stone-300">
                <Calendar className="w-6 h-6" />
              </div>
              <p className="text-xs text-stone-500 max-w-xs mx-auto">
                No active routine configured yet. Let our Routine Agent build your AM & PM steps.
              </p>
              <Link
                to="/routine"
                className="inline-flex items-center gap-1.5 bg-stone-900 text-white text-xs font-medium px-4 py-2 rounded-xl"
              >
                Generate Routine <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          )}
        </div>

        {/* Column 3: Daily Tracking & Progress */}
        <div className="bg-white rounded-3xl p-6 border border-stone-200 space-y-5 shadow-sm">
          <div className="flex justify-between items-center pb-3 border-b border-stone-100">
            <div className="flex items-center gap-2 text-stone-900 font-serif font-bold text-lg">
              <Activity className="w-5 h-5 text-emerald-600" />
              Daily Tracking
            </div>
            <Link to="/tracking" className="text-xs text-rose-600 font-semibold hover:underline flex items-center gap-1">
              Log Today <ArrowRight className="w-3 h-3" />
            </Link>
          </div>

          <div className="space-y-4">
            <div className="p-4 rounded-2xl bg-stone-50 border border-stone-200/80 flex items-center justify-between">
              <div>
                <span className="text-2xl font-bold font-serif text-stone-900">{history.length}</span>
                <span className="text-xs text-stone-500 block">Total Days Logged</span>
              </div>
              <Link
                to="/tracking"
                className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold px-3 py-2 rounded-xl transition-colors shadow-sm"
              >
                + Check In
              </Link>
            </div>

            <div className="space-y-2">
              <span className="text-xs uppercase tracking-wider font-semibold text-stone-500 block">
                Recent Tracking Logs
              </span>
              {history.length > 0 ? (
                <div className="space-y-2">
                  {history.slice(0, 3).map((item) => (
                    <div key={item.id} className="p-3 rounded-xl bg-stone-50 border border-stone-200/60 text-xs flex justify-between items-center">
                      <div>
                        <strong className="text-stone-900 block font-medium">{item.log_date}</strong>
                        <span className="text-stone-500 text-[11px]">
                          Dryness: {item.user_observations?.dryness || 2}/5 · Oiliness: {item.user_observations?.oiliness || 2}/5
                        </span>
                      </div>
                      <Clock className="w-3.5 h-3.5 text-stone-400" />
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-stone-400 italic">No daily logs recorded yet. Start tracking today!</p>
              )}
            </div>

            <div className="pt-2">
              <Link
                to="/reports"
                className="w-full py-2.5 bg-stone-100 hover:bg-stone-200 text-stone-700 text-xs font-semibold rounded-xl flex items-center justify-center gap-2 transition-colors"
              >
                View Weekly & Monthly Progress Reports
              </Link>
            </div>
          </div>
        </div>

      </div>

      {/* Connected AI Quick Action Bar */}
      <div className="bg-stone-100 rounded-3xl p-6 border border-stone-200 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-white shadow-sm flex items-center justify-center text-rose-600">
            <MessageSquare className="w-6 h-6" />
          </div>
          <div>
            <h3 className="font-serif font-bold text-stone-900 text-base">Have questions about your skincare routine?</h3>
            <p className="text-xs text-stone-600">
              Your AI assistant has access to your saved profile, analysis, and routine. Ask anything without repeating yourself!
            </p>
          </div>
        </div>
        <Link
          to="/chat"
          className="shrink-0 bg-stone-900 hover:bg-stone-800 text-white text-xs font-medium px-5 py-3 rounded-xl shadow transition-colors flex items-center gap-1.5"
        >
          Chat with Assistant <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </div>
  );
};

