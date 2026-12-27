import React from 'react';
import { ShieldCheck, HeartPulse, Lock } from 'lucide-react';

export const Footer = () => {
  return (
    <footer className="bg-stone-900 text-stone-300 py-12 border-t border-stone-800 text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pb-8 border-b border-stone-800">
          <div>
            <div className="flex items-center gap-2 text-white font-serif text-lg font-bold mb-3">
              <HeartPulse className="w-5 h-5 text-rose-400" />
              Cosmetic Skincare Notice
            </div>
            <p className="text-stone-400 text-xs leading-relaxed">
              SkinMatch AI provides cosmetic visual observations, ingredient suitability guidance, and routine tracking. 
              The system does not claim to diagnose, treat, or cure any dermatological or medical condition. Always consult 
              a board-certified dermatologist for persistent, painful, or concerning skin conditions.
            </p>
          </div>

          <div>
            <div className="flex items-center gap-2 text-white font-serif text-lg font-bold mb-3">
              <Lock className="w-5 h-5 text-emerald-400" />
              Privacy & Security
            </div>
            <p className="text-stone-400 text-xs leading-relaxed">
              Your uploaded face images are stored in secure, private object storage and accessed only via short-lived 
              authorized tokens. We enforce strict tenant isolation, user-scoped database transactions, and explicit 
              retention controls.
            </p>
          </div>

          <div>
            <div className="flex items-center gap-2 text-white font-serif text-lg font-bold mb-3">
              <ShieldCheck className="w-5 h-5 text-amber-400" />
              Responsible AI Commitment
            </div>
            <p className="text-stone-400 text-xs leading-relaxed">
              All product recommendations are researched dynamically with authentic retailer links, verified prices, 
              and explicit uncertainty indicators. We never fabricate purchase URLs or clinical claims.
            </p>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row justify-between items-center text-xs text-stone-500">
          <p>© {new Date().getFullYear()} SkinMatch AI. Built with Central LangGraph Orchestration.</p>
          <div className="flex gap-4 mt-3 sm:mt-0">
            <span className="hover:text-stone-300 transition-colors">Privacy Policy</span>
            <span className="hover:text-stone-300 transition-colors">Terms of Service</span>
            <span className="hover:text-stone-300 transition-colors">Responsible AI</span>
          </div>
        </div>
      </div>
    </footer>
  );
};

