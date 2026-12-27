import React, { useEffect, useState } from 'react';
import { profileService } from '../services/profileService';
import { Sparkles, Save, CheckCircle2, AlertCircle } from 'lucide-react';

const CONCERN_OPTIONS = [
  'dryness',
  'visible shine',
  'uneven texture',
  'redness',
  'sensitivity',
  'dark spots',
  'blemish-like area',
  'general maintenance'
];

export const ProfilePage = () => {
  const [profile, setProfile] = useState({
    age_range: '25-34',
    country: 'United States',
    currency: 'USD',
    budget: '$$',
    skin_type: 'combination',
    concerns: ['dryness', 'visible shine'],
    undertone_estimate: 'neutral',
    sensitivities: ['fragrance']
  });
  const [newSensitivity, setNewSensitivity] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const data = await profileService.getProfile();
        if (data) {
          setProfile({
            age_range: data.age_range || '25-34',
            country: data.country || 'United States',
            currency: data.currency || 'USD',
            budget: data.budget || '$$',
            skin_type: data.skin_type || 'combination',
            concerns: data.concerns || [],
            undertone_estimate: data.undertone_estimate || 'neutral',
            sensitivities: data.sensitivities || []
          });
        }
      } catch (err) {
        console.error("Profile fetch error:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const handleConcernToggle = (c) => {
    setProfile(prev => {
      const exists = prev.concerns.includes(c);
      return {
        ...prev,
        concerns: exists ? prev.concerns.filter(item => item !== c) : [...prev.concerns, c]
      };
    });
  };

  const handleAddSensitivity = (e) => {
    e.preventDefault();
    if (!newSensitivity.trim()) return;
    setProfile(prev => ({
      ...prev,
      sensitivities: [...new Set([...prev.sensitivities, newSensitivity.trim().toLowerCase()])]
    }));
    setNewSensitivity('');
  };

  const handleRemoveSensitivity = (sens) => {
    setProfile(prev => ({
      ...prev,
      sensitivities: prev.sensitivities.filter(s => s !== sens)
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      await profileService.updateProfile(profile);
      setMessage('Profile updated successfully! AI agents will now use your latest parameters.');
    } catch (err) {
      setMessage('Failed to update profile.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="text-center py-20 text-xs text-stone-500 uppercase tracking-widest">Loading Skin Profile...</div>;
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div>
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-stone-100 text-stone-700 text-xs font-semibold uppercase tracking-wider mb-2">
          <Sparkles className="w-3.5 h-3.5 text-amber-700" /> Persistent User Context
        </div>
        <h1 className="font-serif text-3xl font-bold text-stone-900">Personalized Skin Profile</h1>
        <p className="text-sm text-stone-500">
          Your saved answers configure our Product Research, Routine, and Safety Agents.
        </p>
      </div>

      {message && (
        <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-white rounded-3xl p-8 border border-stone-200 shadow-sm space-y-8">
        
        {/* Basic Information */}
        <div className="space-y-4">
          <h2 className="font-serif text-lg font-bold text-stone-900 border-b border-stone-100 pb-2">
            1. Basic Information & Budget
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-1">
                Age Range
              </label>
              <select
                value={profile.age_range}
                onChange={(e) => setProfile({ ...profile, age_range: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900"
              >
                <option value="under-18">Under 18</option>
                <option value="18-24">18–24</option>
                <option value="25-34">25–34</option>
                <option value="35-44">35–44</option>
                <option value="45-54">45–54</option>
                <option value="55+">55+</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-1">
                Country
              </label>
              <input
                type="text"
                value={profile.country}
                onChange={(e) => setProfile({ ...profile, country: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-1">
                Budget Tier
              </label>
              <div className="grid grid-cols-3 gap-2">
                {['$', '$$', '$$$'].map((tier) => (
                  <button
                    type="button"
                    key={tier}
                    onClick={() => setProfile({ ...profile, budget: tier })}
                    className={`py-2 rounded-xl text-xs font-bold border transition-colors ${
                      profile.budget === tier 
                        ? 'bg-stone-900 text-white border-stone-900' 
                        : 'bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100'
                    }`}
                  >
                    {tier} {tier === '$' ? '(Budget)' : tier === '$$' ? '(Standard)' : '(Premium)'}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-1">
                Preferred Currency
              </label>
              <select
                value={profile.currency}
                onChange={(e) => setProfile({ ...profile, currency: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900"
              >
                <option value="USD">USD ($)</option>
                <option value="EUR">EUR (€)</option>
                <option value="GBP">GBP (£)</option>
                <option value="CAD">CAD ($)</option>
              </select>
            </div>
          </div>
        </div>

        {/* Skin Type & Characteristics */}
        <div className="space-y-4">
          <h2 className="font-serif text-lg font-bold text-stone-900 border-b border-stone-100 pb-2">
            2. Skin Characteristics
          </h2>

          <div>
            <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-2">
              Primary Skin Type
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
              {['oily', 'dry', 'combination', 'normal', 'not sure'].map((type) => (
                <button
                  type="button"
                  key={type}
                  onClick={() => setProfile({ ...profile, skin_type: type })}
                  className={`py-2.5 px-3 rounded-xl text-xs font-semibold capitalize border transition-all ${
                    profile.skin_type === type
                      ? 'bg-stone-900 text-white border-stone-900 shadow-sm'
                      : 'bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100'
                  }`}
                >
                  {type}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-stone-700 uppercase tracking-wider mb-2">
              Approximate Undertone
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              {['warm', 'cool', 'neutral', 'uncertain'].map((tone) => (
                <button
                  type="button"
                  key={tone}
                  onClick={() => setProfile({ ...profile, undertone_estimate: tone })}
                  className={`py-2 px-3 rounded-xl text-xs font-semibold capitalize border transition-all ${
                    profile.undertone_estimate === tone
                      ? 'bg-stone-900 text-white border-stone-900 shadow-sm'
                      : 'bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100'
                  }`}
                >
                  {tone}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Primary Concerns Multi-select */}
        <div className="space-y-4">
          <h2 className="font-serif text-lg font-bold text-stone-900 border-b border-stone-100 pb-2">
            3. Visible Skin Concerns
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {CONCERN_OPTIONS.map((c) => {
              const isSelected = profile.concerns.includes(c);
              return (
                <button
                  type="button"
                  key={c}
                  onClick={() => handleConcernToggle(c)}
                  className={`py-2.5 px-3 rounded-xl text-xs font-semibold capitalize border text-left transition-all ${
                    isSelected
                      ? 'bg-rose-50 text-rose-900 border-rose-300 ring-1 ring-rose-400'
                      : 'bg-stone-50 text-stone-600 border-stone-200 hover:bg-stone-100'
                  }`}
                >
                  {isSelected ? '✓ ' : '+ '}{c}
                </button>
              );
            })}
          </div>
        </div>

        {/* Sensitivities & Allergies */}
        <div className="space-y-4">
          <h2 className="font-serif text-lg font-bold text-stone-900 border-b border-stone-100 pb-2">
            4. Sensitivities & Allergies (Safety Agent Guardrail)
          </h2>
          <p className="text-xs text-stone-500">
            Products containing ingredients matching these sensitivities will trigger automatic caution warnings.
          </p>

          <div className="flex flex-wrap gap-2">
            {profile.sensitivities.map((s) => (
              <span key={s} className="px-3 py-1 bg-rose-50 border border-rose-200 text-rose-700 rounded-full text-xs font-medium flex items-center gap-1.5">
                {s}
                <button
                  type="button"
                  onClick={() => handleRemoveSensitivity(s)}
                  className="hover:text-rose-900 font-bold"
                >
                  ×
                </button>
              </span>
            ))}
          </div>

          <div className="flex gap-2">
            <input
              type="text"
              placeholder="e.g. fragrance, essential oils, niacinamide"
              value={newSensitivity}
              onChange={(e) => setNewSensitivity(e.target.value)}
              className="flex-1 px-3.5 py-2 rounded-xl border border-stone-200 text-xs focus:outline-none focus:ring-2 focus:ring-stone-900"
            />
            <button
              type="button"
              onClick={handleAddSensitivity}
              className="px-4 py-2 bg-stone-100 hover:bg-stone-200 text-stone-800 text-xs font-semibold rounded-xl"
            >
              Add Sensitivity
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="w-full py-3.5 bg-stone-900 hover:bg-stone-800 text-white font-medium rounded-xl shadow transition-colors text-sm flex items-center justify-center gap-2"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving Profile...' : 'Save Skincare Profile'}
        </button>
      </form>
    </div>
  );
};

