import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { setCredentials } from '../features/auth/authSlice';
import { authService } from '../services/authService';
import { Sparkles, Lock, Mail, AlertCircle, ShieldCheck } from 'lucide-react';

export const RegisterPage = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [consent, setConsent] = useState(true);
  const [error, setLocalError] = useState('');
  const [loading, setLoading] = useState(false);

  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLocalError('');

    if (!consent) {
      setLocalError('Please agree to the cosmetic analysis and privacy terms to proceed.');
      return;
    }

    setLoading(true);
    try {
      const data = await authService.register(email, password);
      dispatch(setCredentials({
        token: data.access_token,
        user: { id: data.user_id, email: data.email }
      }));
      navigate('/profile');
    } catch (err) {
      setLocalError(err.response?.data?.detail || 'Failed to create account. Please check your information.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-12 p-8 bg-white rounded-3xl border border-stone-200 shadow-sm space-y-6">
      <div className="text-center space-y-2">
        <div className="w-12 h-12 mx-auto rounded-2xl bg-gradient-to-tr from-amber-700 to-rose-400 flex items-center justify-center text-white shadow-sm">
          <Sparkles className="w-6 h-6" />
        </div>
        <h1 className="font-serif text-2xl font-bold text-stone-900">Create SkinMatch Profile</h1>
        <p className="text-stone-500 text-xs">Begin your personalized cosmetic skincare consultation</p>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-stone-700 mb-1">
            Email Address
          </label>
          <div className="relative">
            <Mail className="w-4 h-4 text-stone-400 absolute left-3.5 top-3.5" />
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-stone-200 focus:outline-none focus:ring-2 focus:ring-stone-900 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-stone-700 mb-1">
            Create Password
          </label>
          <div className="relative">
            <Lock className="w-4 h-4 text-stone-400 absolute left-3.5 top-3.5" />
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="At least 6 characters"
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-stone-200 focus:outline-none focus:ring-2 focus:ring-stone-900 text-sm"
            />
          </div>
        </div>

        <div className="p-3 bg-stone-50 rounded-xl border border-stone-200 text-xs text-stone-600 flex items-start gap-2.5">
          <input
            type="checkbox"
            id="consent"
            checked={consent}
            onChange={(e) => setConsent(e.target.checked)}
            className="mt-0.5 rounded border-stone-300 text-stone-900 focus:ring-stone-900"
          />
          <label htmlFor="consent" className="cursor-pointer">
            I understand that SkinMatch AI provides cosmetic skincare observations and ingredient analysis, 
            not medical diagnosis. I consent to secure image processing for skincare tracking.
          </label>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 bg-stone-900 hover:bg-stone-800 text-white font-medium rounded-xl shadow transition-colors text-sm disabled:opacity-60"
        >
          {loading ? 'Setting up Profile...' : 'Create Account'}
        </button>
      </form>

      <div className="text-center text-xs text-stone-500 pt-2 border-t border-stone-100">
        Already have an account?{' '}
        <Link to="/login" className="font-semibold text-stone-900 hover:underline">
          Sign In
        </Link>
      </div>
    </div>
  );
};

