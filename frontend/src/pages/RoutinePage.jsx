import React, { useState, useEffect } from 'react';
import { routineService } from '../services/routineService';
import { 
  Calendar, 
  Sun, 
  Moon, 
  Sparkles, 
  CheckCircle2, 
  Clock, 
  RefreshCw, 
  AlertCircle,
  Layers,
  ArrowRight
} from 'lucide-react';

export const RoutinePage = () => {
  const [routine, setRoutine] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchRoutine();
  }, []);

  const fetchRoutine = async () => {
    try {
      setLoading(true);
      const data = await routineService.getActiveRoutine();
      setRoutine(data);
    } catch (err) {
      console.error('Failed to load active routine:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    try {
      setGenerating(true);
      setError(null);
      const res = await routineService.generateRoutine('Personalized Morning & Night Routine');
      setRoutine(res);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate personalized routine.');
    } finally {
      setGenerating(false);
    }
  };

  const morningSteps = routine?.morning_steps || [];
  const eveningSteps = routine?.evening_steps || [];

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-800 text-xs font-semibold uppercase tracking-wider mb-2">
            <Calendar className="w-3.5 h-3.5" /> Routine Agent
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
            Personalized Daily Routine
          </h1>
          <p className="text-stone-600 text-sm max-w-xl mt-1">
            Carefully sequenced morning and evening skincare regimens adapted to your skin type, sensitivity levels, and existing products.
          </p>
        </div>

        <button
          onClick={handleGenerate}
          disabled={generating}
          className="flex items-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-5 py-3 rounded-xl shadow-md transition-all self-start sm:self-auto text-sm disabled:bg-stone-400"
        >
          {generating ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin" />
              Agent Generating...
            </>
          ) : (
            <>
              <Sparkles className="w-4 h-4 text-amber-400" />
              {routine ? 'Re-Generate Routine' : 'Generate My Routine'}
            </>
          )}
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-2xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center min-h-[300px]">
          <RefreshCw className="w-8 h-8 text-stone-400 animate-spin" />
        </div>
      ) : routine ? (
        <div className="space-y-8">
          {/* Target Concerns & Metadata */}
          {routine.target_concerns && routine.target_concerns.length > 0 && (
            <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm flex flex-wrap items-center gap-3">
              <span className="text-xs font-bold text-stone-500 uppercase tracking-wider">
                Targeting Concerns:
              </span>
              {routine.target_concerns.map((tc, idx) => (
                <span key={idx} className="px-3 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold capitalize">
                  {tc}
                </span>
              ))}
            </div>
          )}

          {/* AM / PM Columns */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Morning Routine Card */}
            <div className="bg-white rounded-3xl border border-stone-200 p-6 sm:p-8 shadow-sm space-y-6">
              <div className="flex items-center justify-between pb-4 border-b border-stone-100">
                <div className="flex items-center gap-2.5">
                  <div className="w-10 h-10 rounded-2xl bg-amber-100 text-amber-700 flex items-center justify-center">
                    <Sun className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="font-serif text-xl font-bold text-stone-900">Morning Routine</h2>
                    <span className="text-xs text-stone-500">Protect & Hydrate</span>
                  </div>
                </div>
                <span className="text-xs font-bold px-3 py-1 rounded-full bg-stone-100 text-stone-700">
                  {morningSteps.length} Steps
                </span>
              </div>

              <div className="space-y-4">
                {morningSteps.map((step, idx) => (
                  <div key={idx} className="p-4 rounded-2xl bg-stone-50/70 border border-stone-200/80 space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="w-6 h-6 rounded-full bg-stone-900 text-white text-xs font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <span className="font-bold text-sm text-stone-900 capitalize">{step.step_name}</span>
                      </div>
                      {step.step_type && (
                        <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-stone-200 text-stone-700">
                          {step.step_type}
                        </span>
                      )}
                    </div>

                    <div className="text-xs font-medium text-rose-800 pl-8">
                      {step.product_name}
                    </div>

                    {step.instructions && (
                      <p className="text-xs text-stone-600 pl-8 leading-relaxed">
                        {step.instructions}
                      </p>
                    )}

                    {step.wait_time_minutes > 0 && (
                      <div className="text-[11px] text-stone-500 pl-8 flex items-center gap-1">
                        <Clock className="w-3 h-3" /> Wait {step.wait_time_minutes} min before next step
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Evening Routine Card */}
            <div className="bg-white rounded-3xl border border-stone-200 p-6 sm:p-8 shadow-sm space-y-6">
              <div className="flex items-center justify-between pb-4 border-b border-stone-100">
                <div className="flex items-center gap-2.5">
                  <div className="w-10 h-10 rounded-2xl bg-indigo-100 text-indigo-700 flex items-center justify-center">
                    <Moon className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="font-serif text-xl font-bold text-stone-900">Evening Routine</h2>
                    <span className="text-xs text-stone-500">Repair & Nourish</span>
                  </div>
                </div>
                <span className="text-xs font-bold px-3 py-1 rounded-full bg-stone-100 text-stone-700">
                  {eveningSteps.length} Steps
                </span>
              </div>

              <div className="space-y-4">
                {eveningSteps.map((step, idx) => (
                  <div key={idx} className="p-4 rounded-2xl bg-stone-50/70 border border-stone-200/80 space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="w-6 h-6 rounded-full bg-stone-900 text-white text-xs font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <span className="font-bold text-sm text-stone-900 capitalize">{step.step_name}</span>
                      </div>
                      {step.step_type && (
                        <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-stone-200 text-stone-700">
                          {step.step_type}
                        </span>
                      )}
                    </div>

                    <div className="text-xs font-medium text-indigo-900 pl-8">
                      {step.product_name}
                    </div>

                    {step.instructions && (
                      <p className="text-xs text-stone-600 pl-8 leading-relaxed">
                        {step.instructions}
                      </p>
                    )}

                    {step.wait_time_minutes > 0 && (
                      <div className="text-[11px] text-stone-500 pl-8 flex items-center gap-1">
                        <Clock className="w-3 h-3" /> Wait {step.wait_time_minutes} min before next step
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-3xl p-12 border border-stone-200 shadow-sm text-center space-y-4">
          <div className="w-16 h-16 rounded-full bg-stone-100 text-stone-400 flex items-center justify-center mx-auto">
            <Calendar className="w-8 h-8" />
          </div>
          <div className="space-y-1">
            <h3 className="font-serif text-xl font-bold text-stone-800">No Routine Generated Yet</h3>
            <p className="text-xs text-stone-500 max-w-sm mx-auto">
              Click the button above to let the Routine Agent craft a morning and night schedule based on your skin profile and shelf products.
            </p>
          </div>
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="inline-flex items-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-5 py-2.5 rounded-xl text-xs shadow-sm transition-all"
          >
            <Sparkles className="w-4 h-4 text-amber-400" /> Generate Personalized Routine
          </button>
        </div>
      )}
    </div>
  );
};

