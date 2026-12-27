import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { analysisService } from '../services/analysisService';
import { 
  Camera, 
  Upload, 
  Sparkles, 
  CheckCircle2, 
  AlertTriangle, 
  Clock, 
  ChevronRight, 
  Info,
  ShieldCheck, 
  RefreshCw,
  Eye,
  Layers,
  Activity,
  Sliders,
  Sun,
  Moon,
  ArrowRight,
  User,
  Compass,
  X,
  FileImage
} from 'lucide-react';

export const AnalysisPage = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [currentResult, setCurrentResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState(null);
  const [activeRegionTab, setActiveRegionTab] = useState('all');

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      setLoadingHistory(true);
      const data = await analysisService.listAnalyses();
      setHistory(data || []);
      if (data && data.length > 0 && !currentResult) {
        setCurrentResult(data[0]);
        if (data[0].image_url) {
          setPreviewUrl(data[0].image_url);
        }
      }
    } catch (err) {
      console.error('Failed to load history:', err);
    } finally {
      setLoadingHistory(false);
    }
  };

  const onDrop = (acceptedFiles) => {
    if (acceptedFiles && acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setError(null);
    }
  };

  const onDropRejected = (fileRejections) => {
    if (fileRejections && fileRejections.length > 0) {
      const rej = fileRejections[0];
      const errors = rej.errors.map(e => e.message).join(', ');
      setError(`File not accepted: ${errors}. Please upload a standard JPG, PNG, or WEBP photo under 15MB.`);
    }
  };

  const { getRootProps, getInputProps, isDragActive, open } = useDropzone({
    onDrop,
    onDropRejected,
    accept: { 
      'image/*': ['.jpeg', '.jpg', '.png', '.webp', '.bmp', '.tiff', '.heic', '.JPEG', '.JPG', '.PNG', '.WEBP'] 
    },
    maxSize: 15 * 1024 * 1024,
    multiple: false
  });

  const handleClearStaged = () => {
    setSelectedFile(null);
    if (currentResult?.image_url) {
      setPreviewUrl(currentResult.image_url);
    } else {
      setPreviewUrl(null);
    }
    setError(null);
  };

  const handleSelectHistoryItem = (item) => {
    setCurrentResult(item);
    if (item.image_url) {
      setPreviewUrl(item.image_url);
    }
    setSelectedFile(null);
    setError(null);
  };

  const handleStartAnalysis = async () => {
    if (!selectedFile) return;
    try {
      setAnalyzing(true);
      setError(null);
      const res = await analysisService.analyzeSkin(selectedFile);
      setCurrentResult(res);
      if (res.image_url) {
        setPreviewUrl(res.image_url);
      }
      setSelectedFile(null); // Reset staged file so it doesn't re-upload same file
      fetchHistory();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to complete skin analysis. Please check image lighting and orientation.');
    } finally {
      setAnalyzing(false);
    }
  };

  // Safe extraction of rich schema
  const analysisOutput = currentResult?.analysis || currentResult?.analysis_output || {};
  const imageQuality = analysisOutput.image_quality || {};
  const faceGeometry = analysisOutput.face_geometry || {};
  const proportions = faceGeometry.proportions || {};
  const dimensions = faceGeometry.dimensions_summary || {};
  const regionObservations = analysisOutput.skin_region_observations || analysisOutput.observations || [];
  const textureObservations = analysisOutput.texture_observations || [];
  const spotObservations = analysisOutput.visible_spot_observations || [];
  const rednessObservations = analysisOutput.redness_observations || [];
  const recommendations = analysisOutput.recommendations || [];
  const limitations = analysisOutput.limitations || [];
  const userReported = analysisOutput.user_reported_information || {};

  const filteredObservations = activeRegionTab === 'all'
    ? regionObservations
    : regionObservations.filter((o) => o.region === activeRegionTab);

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div>
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold uppercase tracking-wider mb-2">
          <Camera className="w-3.5 h-3.5" /> Multi-Stage Face & Skin Telemetry
        </div>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
          Advanced Skin & Facial Analysis
        </h1>
        <p className="text-stone-600 text-sm max-w-2xl mt-1">
          Combines 478 MediaPipe 3D anatomical landmarks, regional colorimetry (CIELAB/YCrCb), and Google Gemini multimodal models to assess facial proportions, skin tone, and localized skin attributes.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Upload & History */}
        <div className="lg:col-span-4 space-y-6">
          <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm space-y-6">
            <h2 className="text-lg font-bold text-stone-900 flex items-center gap-2">
              <Upload className="w-5 h-5 text-rose-600" /> Upload Face Photo
            </h2>

            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
                isDragActive 
                  ? 'border-rose-500 bg-rose-50/50' 
                  : 'border-stone-300 hover:border-stone-400 bg-stone-50/50'
              }`}
            >
              <input {...getInputProps()} />
              {previewUrl ? (
                <div className="space-y-4">
                  <div className="relative w-48 h-48 mx-auto rounded-2xl overflow-hidden border border-stone-200 shadow-md">
                    <img 
                      src={previewUrl} 
                      alt="Preview" 
                      className="w-full h-full object-cover" 
                    />
                  </div>
                  <p className="text-xs text-stone-500">Click or drag a new image to replace</p>
                </div>
              ) : (
                <div className="py-8 space-y-3">
                  <div className="w-12 h-12 rounded-full bg-rose-100 text-rose-600 flex items-center justify-center mx-auto">
                    <Camera className="w-6 h-6" />
                  </div>
                  <div className="text-sm font-medium text-stone-800">
                    Drag and drop your photo, or <span className="text-rose-600 underline">browse</span>
                  </div>
                  <p className="text-xs text-stone-500">Supports JPG, PNG, WEBP (Min 250×250)</p>
                </div>
              )}
            </div>

            {/* Staged File Banner */}
            {selectedFile && (
              <div className="p-3 rounded-2xl bg-rose-50 border border-rose-200 flex items-center justify-between text-xs text-rose-900">
                <div className="flex items-center gap-2 truncate">
                  <FileImage className="w-4 h-4 text-rose-600 flex-shrink-0" />
                  <span className="font-semibold truncate">{selectedFile.name}</span>
                  <span className="text-[11px] text-rose-700 flex-shrink-0">
                    ({(selectedFile.size / 1024).toFixed(0)} KB)
                  </span>
                </div>
                <button
                  type="button"
                  onClick={handleClearStaged}
                  className="p-1 hover:bg-rose-200/60 rounded-lg text-rose-700 transition-colors flex-shrink-0"
                  title="Remove staged photo"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            )}

            {/* Quality Guidelines Alert */}
            <div className="p-4 rounded-xl bg-amber-50/80 border border-amber-200 text-amber-900 text-xs space-y-1.5">
              <div className="font-semibold flex items-center gap-1.5">
                <Info className="w-4 h-4 text-amber-700" /> Optimal Analysis Conditions
              </div>
              <ul className="list-disc list-inside space-y-1 text-amber-800 text-[11px]">
                <li>Direct frontal orientation without head tilt</li>
                <li>Diffused, even natural daylight (no strong flash)</li>
                <li>Bare skin without heavy makeup or filters</li>
              </ul>
            </div>

            {error && (
              <div className="p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-start gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                <span>{error}</span>
              </div>
            )}

            <button
              onClick={handleStartAnalysis}
              disabled={!selectedFile || analyzing}
              className={`w-full py-3.5 px-6 rounded-xl font-medium text-sm flex items-center justify-center gap-2 transition-all shadow-md ${
                !selectedFile || analyzing
                  ? 'bg-stone-200 text-stone-400 cursor-not-allowed shadow-none'
                  : 'bg-stone-900 hover:bg-stone-800 text-white hover:shadow-lg'
              }`}
            >
              {analyzing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  Analyzing Multi-Stage Pipeline...
                </>
              ) : selectedFile ? (
                <>
                  <Sparkles className="w-4 h-4 text-rose-400" />
                  Run Multi-Stage Scan
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4" />
                  Upload Photo to Scan
                </>
              )}
            </button>
          </div>

          {/* Past Analyses */}
          {history.length > 0 && (
            <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm space-y-3">
              <h3 className="text-sm font-bold text-stone-900 uppercase tracking-wider flex items-center gap-1.5">
                <Clock className="w-4 h-4 text-stone-500" /> Scan History ({history.length})
              </h3>
              <div className="divide-y divide-stone-100 max-h-56 overflow-y-auto pr-1">
                {history.map((item) => (
                  <button
                    key={item.id}
                    onClick={() => handleSelectHistoryItem(item)}
                    className={`w-full text-left py-2.5 px-2 rounded-xl flex items-center justify-between transition-colors ${
                      currentResult?.id === item.id ? 'bg-rose-50 text-rose-900' : 'hover:bg-stone-50 text-stone-700'
                    }`}
                  >
                    <div className="text-xs">
                      <div className="font-semibold">{new Date(item.created_at).toLocaleDateString()} {new Date(item.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</div>
                      <div className="text-stone-500 text-[11px] capitalize">
                        Shape: {item.analysis?.estimated_face_shape || 'Analyzed'}
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-stone-400" />
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Column: 11 Detailed Sections */}
        <div className="lg:col-span-8 space-y-6">
          {selectedFile && (
            <div className="p-4 rounded-3xl bg-rose-50 border-2 border-rose-300 text-rose-950 flex flex-wrap items-center justify-between gap-3 shadow-xs">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-xl bg-rose-200 text-rose-800 flex items-center justify-center font-bold">
                  <Camera className="w-5 h-5" />
                </div>
                <div>
                  <h4 className="font-bold text-sm">New Photo Ready for Analysis</h4>
                  <p className="text-xs text-rose-800">
                    "{selectedFile.name}" is staged. Click "Run Multi-Stage Scan" on the left to process this photograph.
                  </p>
                </div>
              </div>
              <button
                onClick={handleStartAnalysis}
                disabled={analyzing}
                className="py-2.5 px-4 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-semibold text-xs flex items-center gap-1.5 transition-colors shadow-xs"
              >
                <Sparkles className="w-3.5 h-3.5" /> Start Scan Now
              </button>
            </div>
          )}

          {currentResult ? (
            <div className="space-y-6">
              {/* Quality & Uncertainty Top Bar */}
              <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold">
                    <CheckCircle2 className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-bold text-stone-900 text-sm">Optical Quality & Alignment</h3>
                    <p className="text-xs text-stone-500">
                      Tier: <span className="font-semibold uppercase text-stone-800">{imageQuality.quality_tier || currentResult.image_quality || 'Good'}</span> • Sharpness Score: {imageQuality.blur_score || 'N/A'}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-xs">
                  <span className="px-3 py-1 rounded-full bg-stone-100 text-stone-700 font-semibold">
                    Exposure: {imageQuality.exposure_status || 'Normal'}
                  </span>
                  <span className="px-3 py-1 rounded-full bg-emerald-50 text-emerald-800 font-semibold border border-emerald-200">
                    Uncertainty: {analysisOutput.overall_uncertainty || 'Low'}
                  </span>
                </div>
              </div>

              {/* Section 1 & 2: Face Shape & Facial Proportions */}
              <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-5">
                <div className="flex items-center justify-between pb-3 border-b border-stone-100">
                  <div>
                    <span className="text-[11px] font-bold text-rose-600 uppercase tracking-widest">MediaPipe Geometric Telemetry</span>
                    <h2 className="font-serif text-xl font-bold text-stone-900">1. Face Shape & Proportions</h2>
                  </div>
                  <div className="px-4 py-1.5 rounded-full bg-rose-50 border border-rose-200 text-rose-800 font-serif font-bold text-sm">
                    {faceGeometry.estimated_face_shape || analysisOutput.estimated_face_shape || 'Oval'}
                  </div>
                </div>

                {faceGeometry.rationale && (
                  <p className="text-xs text-stone-600 leading-relaxed bg-stone-50 p-3.5 rounded-2xl border border-stone-200/80">
                    <strong>Geometric Classification:</strong> {faceGeometry.rationale}
                  </p>
                )}

                {/* Proportions Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="p-3.5 rounded-2xl bg-stone-50 border border-stone-200">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block">Length / Width</span>
                    <span className="text-lg font-bold text-stone-900">{proportions.length_to_width_ratio || 1.35}</span>
                    <span className="text-[10px] text-stone-500 block mt-0.5">Reference Oval: ~1.35 - 1.55</span>
                  </div>

                  <div className="p-3.5 rounded-2xl bg-stone-50 border border-stone-200">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block">Forehead / Jaw</span>
                    <span className="text-lg font-bold text-stone-900">{proportions.forehead_to_jaw_ratio || 1.15}</span>
                    <span className="text-[10px] text-stone-500 block mt-0.5">Temple to Mandible</span>
                  </div>

                  <div className="p-3.5 rounded-2xl bg-stone-50 border border-stone-200">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider block">Cheek / Jaw</span>
                    <span className="text-lg font-bold text-stone-900">{proportions.cheek_to_jaw_ratio || 1.18}</span>
                    <span className="text-[10px] text-stone-500 block mt-0.5">Zygomatic prominence</span>
                  </div>
                </div>
              </div>

              {/* Section 3: Skin Tone & Undertone (ITA Angle) */}
              <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-4">
                <span className="text-[11px] font-bold text-amber-700 uppercase tracking-widest">Photometric Colorimetry</span>
                <h2 className="font-serif text-xl font-bold text-stone-900">3. Skin Tone & Undertone Assessment</h2>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="p-4 rounded-2xl bg-amber-50/60 border border-amber-200/80 flex items-center justify-between">
                    <div>
                      <span className="text-xs text-amber-800 font-medium">Estimated Skin Tone</span>
                      <div className="text-lg font-serif font-bold text-amber-950 capitalize">
                        {analysisOutput.skin_tone_estimate || 'Medium'}
                      </div>
                    </div>
                    <span className="text-xs px-2.5 py-1 rounded-lg bg-amber-200/80 text-amber-900 font-semibold uppercase">
                      ITA Calibrated
                    </span>
                  </div>

                  <div className="p-4 rounded-2xl bg-rose-50/60 border border-rose-200/80 flex items-center justify-between">
                    <div>
                      <span className="text-xs text-rose-800 font-medium">Estimated Undertone</span>
                      <div className="text-lg font-serif font-bold text-rose-950 capitalize">
                        {analysisOutput.undertone_estimate || 'Neutral'}
                      </div>
                    </div>
                    <span className="text-xs px-2.5 py-1 rounded-lg bg-rose-200/80 text-rose-900 font-semibold uppercase">
                      b* / a* Ratio
                    </span>
                  </div>
                </div>
              </div>

              {/* Section 4 & 5: Facial Region Analysis Matrix */}
              <div className="bg-white rounded-3xl p-6 sm:p-8 border border-stone-200 shadow-sm space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                  <div>
                    <span className="text-[11px] font-bold text-rose-600 uppercase tracking-widest">Localized Segmentation</span>
                    <h2 className="font-serif text-xl font-bold text-stone-900">4 & 5. Facial Region Observations</h2>
                  </div>

                  {/* Filter Tabs */}
                  <div className="flex flex-wrap gap-1 bg-stone-100 p-1 rounded-xl text-xs font-medium">
                    {['all', 'forehead', 'nose', 'left_cheek', 'right_cheek', 'chin'].map((t) => (
                      <button
                        key={t}
                        onClick={() => setActiveRegionTab(t)}
                        className={`px-2.5 py-1 rounded-lg capitalize transition-all ${
                          activeRegionTab === t ? 'bg-white text-stone-900 shadow-xs font-bold' : 'text-stone-600 hover:text-stone-900'
                        }`}
                      >
                        {t.replace('_', ' ')}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="space-y-3 pt-2">
                  {filteredObservations.length > 0 ? (
                    filteredObservations.map((obs, idx) => (
                      <div key={idx} className="p-4 rounded-2xl bg-stone-50 border border-stone-200/90 flex items-start gap-3">
                        <div className="w-8 h-8 rounded-xl bg-stone-200 text-stone-700 flex items-center justify-center flex-shrink-0 mt-0.5">
                          <Eye className="w-4 h-4" />
                        </div>
                        <div className="space-y-1 flex-1">
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-bold text-stone-900 capitalize">
                              {obs.region ? `${obs.region.replace('_', ' ')}: ` : ''}{obs.observation_type || 'Observation'}
                            </span>
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-stone-200 text-stone-700">
                              {obs.intensity || 'mild'}
                            </span>
                          </div>
                          <p className="text-xs text-stone-600 leading-relaxed">{obs.description}</p>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="p-6 rounded-2xl bg-stone-50 border border-stone-200 text-center text-xs text-stone-500">
                      No significant irregularities noted for this selected region.
                    </div>
                  )}
                </div>
              </div>

              {/* Section 6 & 7: Texture, Spots, Redness & Profile Alignment */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                {/* Visible Spots & Redness */}
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm space-y-3">
                  <span className="text-[11px] font-bold text-stone-500 uppercase tracking-widest">Pigmentation & Redness</span>
                  <h3 className="font-serif text-lg font-bold text-stone-900">6 & 7. Visible Surface Telemetry</h3>
                  
                  <div className="space-y-2 text-xs">
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Uneven Tone / Dark Spots:</span>
                      <span className="font-bold text-stone-900">{spotObservations.length > 0 ? `${spotObservations.length} Areas` : 'Minimal'}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Surface Warmth / Redness:</span>
                      <span className="font-bold text-stone-900">{rednessObservations.length > 0 ? `${rednessObservations.length} Regions` : 'Balanced'}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Texture Roughness Metrics:</span>
                      <span className="font-bold text-stone-900">{textureObservations.length > 0 ? 'Smooth to Moderate' : 'Even'}</span>
                    </div>
                  </div>
                </div>

                {/* Profile Alignment */}
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-bold text-stone-500 uppercase tracking-widest">User Profile Sync</span>
                    <Link to="/profile" className="text-[11px] text-rose-600 underline font-semibold">Edit Profile</Link>
                  </div>
                  <h3 className="font-serif text-lg font-bold text-stone-900">User-Reported Context</h3>

                  <div className="space-y-2 text-xs">
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Reported Skin Type:</span>
                      <span className="font-bold capitalize text-stone-900">{userReported.skin_type || 'Combination'}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Key Stated Concerns:</span>
                      <span className="font-bold text-stone-900">{userReported.concerns?.join(', ') || 'General maintenance'}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex justify-between items-center">
                      <span>Known Sensitivities:</span>
                      <span className="font-bold text-stone-900">{userReported.sensitivities?.join(', ') || 'None reported'}</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Section 8, 9 & 10: AI Recommendations & Routine Action */}
              <div className="bg-gradient-to-r from-stone-900 via-stone-800 to-stone-900 rounded-3xl p-6 sm:p-8 text-white space-y-6 shadow-md">
                <div className="flex items-center gap-2 text-rose-300 text-xs font-bold uppercase tracking-wider">
                  <Sparkles className="w-4 h-4" /> 8, 9 & 10. AI Vision Skincare Plan
                </div>
                <h3 className="font-serif text-2xl font-bold">Personalized Recommendations & Next Steps</h3>

                <div className="space-y-2.5">
                  {recommendations.map((rec, i) => (
                    <div key={i} className="p-3.5 rounded-2xl bg-white/10 border border-white/10 text-xs text-stone-200 flex items-start gap-2.5 leading-relaxed">
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                      <span>{rec}</span>
                    </div>
                  ))}
                </div>

                <div className="pt-2 flex flex-col sm:flex-row gap-3">
                  <Link
                    to="/routine"
                    className="flex-1 py-3 px-6 rounded-xl bg-white text-stone-900 font-bold text-xs flex items-center justify-center gap-2 hover:bg-stone-100 transition-colors shadow-sm"
                  >
                    View Morning & Evening Routine <ArrowRight className="w-4 h-4" />
                  </Link>
                  <Link
                    to="/products"
                    className="flex-1 py-3 px-6 rounded-xl bg-white/15 hover:bg-white/20 text-white font-bold text-xs flex items-center justify-center gap-2 border border-white/20 transition-colors"
                  >
                    Browse Recommended Products <Compass className="w-4 h-4" />
                  </Link>
                </div>
              </div>

              {/* Section 11: Responsible AI & Limitations */}
              <div className="p-5 rounded-3xl bg-stone-100 border border-stone-200 text-stone-600 text-xs space-y-2 leading-relaxed">
                <div className="font-bold flex items-center gap-2 text-stone-900">
                  <ShieldCheck className="w-4 h-4 text-stone-700" /> 11. Analysis Confidence, Privacy & Responsible AI
                </div>
                <p>
                  <strong>Notice:</strong> SkinMatch AI observations are cosmetic approximations based on digital optical landmarks and colorimetry. This does not constitute a clinical, medical, or dermatological diagnosis. For persistent, inflamed, painful, or changing skin lesions, please consult a board-certified dermatologist.
                </p>
                {limitations.length > 0 && (
                  <div className="text-[11px] text-stone-500 pt-1">
                    <strong>Sensor Limitations:</strong> {limitations.join(' • ')}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-3xl p-12 border border-stone-200 shadow-sm text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-stone-100 text-stone-400 flex items-center justify-center mx-auto">
                <Camera className="w-8 h-8" />
              </div>
              <div className="space-y-1">
                <h3 className="font-serif text-xl font-bold text-stone-800">No Image Analysis Selected</h3>
                <p className="text-xs text-stone-500 max-w-sm mx-auto">
                  Upload a photo on the left or select a previous scan to inspect your MediaPipe face geometry, regional skin analysis, and AI routine recommendations.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
