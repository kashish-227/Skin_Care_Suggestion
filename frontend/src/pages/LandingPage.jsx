import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Sparkles, 
  Camera, 
  Compass, 
  Calendar, 
  Activity, 
  ShieldCheck, 
  CheckCircle2, 
  ArrowRight,
  Database,
  Layers,
  Heart
} from 'lucide-react';

export const LandingPage = () => {
  return (
    <div className="space-y-24 py-8">
      {/* Hero Section */}
      <section className="text-center max-w-4xl mx-auto space-y-6 pt-10">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold tracking-wide uppercase">
          <Sparkles className="w-3.5 h-3.5" /> Next-Generation Personalised Skincare
        </div>

        <h1 className="font-serif text-5xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-stone-900 leading-[1.1]">
          Understand Your Skin. <br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-amber-700 via-rose-600 to-amber-900">
            Discover Your Routine.
          </span> <br />
          Track Your Progress.
        </h1>

        <p className="text-lg sm:text-xl text-stone-600 max-w-2xl mx-auto leading-relaxed font-light">
          Unlike generic skincare catalogues that recommend the same products to everyone, 
          SkinMatch AI orchestrates specialized AI agents to analyze your skin, research authentic products, 
          and continuously adapt to your skin’s evolving journey.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <Link
            to="/register"
            className="w-full sm:w-auto flex items-center justify-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-8 py-3.5 rounded-xl shadow-lg hover:shadow-xl transition-all"
          >
            Analyze My Skin <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/login"
            className="w-full sm:w-auto flex items-center justify-center bg-white hover:bg-stone-50 text-stone-700 border border-stone-300 font-medium px-8 py-3.5 rounded-xl transition-colors"
          >
            Sign In to Dashboard
          </Link>
        </div>
      </section>

      {/* How SkinMatch AI Works */}
      <section id="how-it-works" className="bg-white rounded-3xl p-8 sm:p-12 border border-stone-200 shadow-sm space-y-12">
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <span className="text-xs uppercase tracking-widest text-rose-600 font-semibold">One Connected AI Ecosystem</span>
          <h2 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">How SkinMatch AI Works</h2>
          <p className="text-stone-600 text-sm">
            You never have to re-explain your skin condition. All agents share a persistent, secure memory graph.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            {
              step: "01",
              title: "Build Your Skin Profile",
              desc: "Record your skin type, sensitivities, concerns, and current products once.",
              icon: Layers
            },
            {
              step: "02",
              title: "AI Image Analysis",
              desc: "Visual analysis provides approximate cosmetic observations and undertone estimation.",
              icon: Camera
            },
            {
              step: "03",
              title: "Dynamic Product Research",
              desc: "Discovers genuine skincare products online with verified prices and retailer links.",
              icon: Compass
            },
            {
              step: "04",
              title: "Daily Skin Tracking",
              desc: "Track daily product usage, record observations, and view weekly progress reports.",
              icon: Activity
            }
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.step} className="p-6 rounded-2xl bg-stone-50 border border-stone-200/60 relative group hover:bg-white hover:shadow-md transition-all">
                <span className="text-xs font-mono font-bold text-rose-500 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
                  Step {item.step}
                </span>
                <div className="my-4 w-12 h-12 rounded-xl bg-white border border-stone-200 flex items-center justify-center text-stone-800 shadow-sm">
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="font-serif text-lg font-bold text-stone-900 mb-2">{item.title}</h3>
                <p className="text-stone-600 text-xs leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Core Features */}
      <section id="features" className="space-y-12">
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <span className="text-xs uppercase tracking-widest text-rose-600 font-semibold">Specialized Capabilities</span>
          <h2 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">Engineered for Transparency & Care</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="bg-white p-8 rounded-3xl border border-stone-200 space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-amber-50 text-amber-700 flex items-center justify-center border border-amber-200">
              <Compass className="w-6 h-6" />
            </div>
            <h3 className="font-serif text-xl font-bold text-stone-900">Dynamic Web Discovery</h3>
            <p className="text-stone-600 text-sm leading-relaxed">
              We do not use a stale, static product catalog. Our Product Research Agent searches live online sources, 
              verifies ingredient lists, and links directly to official retailers with actual prices.
            </p>
          </div>

          <div className="bg-white p-8 rounded-3xl border border-stone-200 space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-700 flex items-center justify-center border border-emerald-200">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <h3 className="font-serif text-xl font-bold text-stone-900">Deterministic Safety First</h3>
            <p className="text-stone-600 text-sm leading-relaxed">
              Before displaying any recommendation, our dual-layer Safety Agent cross-references your reported allergies 
              and checks for contraindicated active combinations (e.g. retinoids + BHA).
            </p>
          </div>

          <div className="bg-white p-8 rounded-3xl border border-stone-200 space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-rose-50 text-rose-700 flex items-center justify-center border border-rose-200">
              <Database className="w-6 h-6" />
            </div>
            <h3 className="font-serif text-xl font-bold text-stone-900">Context-Aware AI Assistant</h3>
            <p className="text-stone-600 text-sm leading-relaxed">
              The AI Chatbot understands your profile, skin tone, routine steps, and products. 
              Ask it if your moisturizer fits your evening routine, and it knows exactly what you use.
            </p>
          </div>
        </div>
      </section>

      {/* Responsible AI Principles */}
      <section id="responsible-ai" className="bg-stone-900 text-white rounded-3xl p-8 sm:p-12 space-y-8">
        <div className="max-w-3xl space-y-3">
          <span className="text-xs uppercase tracking-widest text-rose-400 font-semibold">Ethics & Responsibility</span>
          <h2 className="font-serif text-3xl sm:text-4xl font-bold">Our Responsible AI Principles</h2>
          <p className="text-stone-400 text-sm">
            How SkinMatch AI ensures cosmetic safety, user privacy, and clinical boundaries.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
          <div className="flex gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <strong className="text-white block font-medium">Cosmetic Observation, Not Medical Diagnosis</strong>
              <span className="text-stone-400 text-xs">
                We clearly label our vision outputs as cosmetic estimates. We never claim to diagnose acne, eczema, or skin infections.
              </span>
            </div>
          </div>

          <div className="flex gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <strong className="text-white block font-medium">No Unsupported Causation Claims</strong>
              <span className="text-stone-400 text-xs">
                If visible redness decreases after starting a product, our Effectiveness Agent states correlation carefully without 
                unsupported claims of medical causality.
              </span>
            </div>
          </div>

          <div className="flex gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <strong className="text-white block font-medium">Strict Tenant & Image Isolation</strong>
              <span className="text-stone-400 text-xs">
                Private MinIO buckets and tenant-scoped database queries ensure no user ever sees another user's photos or logs.
              </span>
            </div>
          </div>

          <div className="flex gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <strong className="text-white block font-medium">Transparent Sourcing</strong>
              <span className="text-stone-400 text-xs">
                Every recommended product includes verified source and retailer URLs, timestamps, and ingredient rationales.
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* Final Call to Action */}
      <section className="text-center py-12 space-y-6">
        <h2 className="font-serif text-4xl sm:text-5xl font-bold text-stone-900">
          Ready to Understand Your Skin?
        </h2>
        <p className="text-stone-600 text-base max-w-xl mx-auto">
          Start your personalized skincare consultation today with SkinMatch AI.
        </p>
        <Link
          to="/register"
          className="inline-flex items-center gap-2 bg-stone-900 hover:bg-stone-800 text-white font-medium px-8 py-4 rounded-xl shadow-lg transition-all"
        >
          Begin Free Assessment <ArrowRight className="w-4 h-4" />
        </Link>
      </section>
    </div>
  );
};

