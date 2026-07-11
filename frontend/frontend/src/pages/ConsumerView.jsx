import React, { useState, useEffect } from 'react';
import { Search, BrainCircuit, Star, ShoppingBag, Plus, Sparkles, Activity, Layers, ArrowRight, Check, X, ShieldAlert } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { postIntent } from '../services/api';
import MoneyLeftCard from '../components/MoneyLeftCard';
import CommerceFlow from '../components/CommerceFlow';
import LogisticsSnapshot from '../components/LogisticsSnapshot';
import DecisionTimeline from '../components/DecisionTimeline';
import AICopilot from '../components/AICopilot';
import { GlassCard } from '../components/seller/DesignSystem';

const CircularProgress = ({ progress }) => {
  const radius = 30;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (progress / 100) * circumference;

  return (
    <div className="relative flex items-center justify-center w-20 h-20">
      <svg className="w-full h-full transform -rotate-90">
        <circle cx="40" cy="40" r={radius} stroke="currentColor" strokeWidth="6" fill="transparent" className="text-black/5" />
        <motion.circle
          cx="40" cy="40" r={radius} stroke="currentColor" strokeWidth="6" fill="transparent"
          strokeLinecap="round" className="text-[#8B5CF6]"
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset }}
          transition={{ duration: 1.5, ease: "easeOut", delay: 0.5 }}
          style={{ strokeDasharray: circumference }}
        />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="text-lg font-bold text-[#171717]">{progress}%</span>
      </div>
    </div>
  );
};

const FALLBACK_MISSIONS = [
  "I'm moving into my first hostel",
  "I'm moving into my first apartment",
  "I want to start running",
  "I want to set up a work from home office",
  "Weekly grocery shopping",
  "Monthly grocery shopping",
  "I need study essentials",
  "I need electronics for my home",
  "I need skincare essentials",
  "I need cleaning essentials",
  "I need a birthday gift"
];

export default function ConsumerView() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [loadingStep, setLoadingStep] = useState(0);
  const [results, setResults] = useState(null);
  const [failedImages, setFailedImages] = useState({});
  const [nearbyProducts, setNearbyProducts] = useState([]);
  
  // Custom Flow States
  const [profile, setProfile] = useState("balanced");
  const [sessionId, setSessionId] = useState(null);
  const [clarificationAnswers, setClarificationAnswers] = useState({});
  const [devMode, setDevMode] = useState(false);
  const [missionChips, setMissionChips] = useState([]);
  const [isBackendHealthy, setIsBackendHealthy] = useState(true);

  const loadingMessages = [
    "Understanding intent...",
    "Analyzing mission...",
    "Searching CIN...",
    "Ranking products...",
    "Building bundle...",
    "Preparing recommendations..."
  ];

  const handleImageError = (id) => setFailedImages(prev => ({ ...prev, [id]: true }));

  // Generate unique session ID on mount
  useEffect(() => {
    setSessionId(Math.random().toString(36).substring(2) + Date.now().toString(36));
  }, []);

  const checkHealth = async () => {
    try {
      const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/health`);
      if (response.ok) {
        const data = await response.json();
        if (data.status === "healthy") {
          setIsBackendHealthy(true);
          return true;
        }
      }
      setIsBackendHealthy(false);
      return false;
    } catch (err) {
      setIsBackendHealthy(false);
      return false;
    }
  };

  // Run health check on mount
  useEffect(() => {
    checkHealth();
  }, []);

  // Fetch dynamic mission chips from backend
  useEffect(() => {
    const fetchMissions = async () => {
      try {
        const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
        const response = await fetch(`${apiUrl}/api/v1/missions`);
        if (response.ok) {
          const data = await response.json();
          if (data.missions && data.missions.length > 0) {
            setMissionChips(data.missions.map(m => ({ label: m, text: m })));
            return;
          }
        }
        throw new Error("Failed to load missions");
      } catch (err) {
        console.error("Failed to fetch dynamic missions:", err);
        setMissionChips(FALLBACK_MISSIONS.map(m => ({ label: m, text: m })));
      }
    };
    fetchMissions();
  }, []);

  // Fetch nearby products
  useEffect(() => {
    const fetchNearbyProducts = async () => {
      try {
        const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
        const response = await fetch(`${apiUrl}/api/products/nearby`);
        if (!response.ok) throw new Error("Failed");
        const data = await response.json();
        setNearbyProducts(data.products || []);
      } catch (err) {
        setNearbyProducts([]);
      }
    };
    fetchNearbyProducts();
  }, []);

  // Handle loading animations step transition
  useEffect(() => {
    let interval;
    if (loading) {
      interval = setInterval(() => {
        setLoadingStep(prev => Math.min(prev + 1, loadingMessages.length - 1));
      }, 700);
    } else {
      setLoadingStep(0);
    }
    return () => clearInterval(interval);
  }, [loading]);

  const handleSearchSubmit = async (e, customQuery = query, answers = null) => {
    if (e) e.preventDefault();
    if (!customQuery.trim()) return;

    setLoading(true);
    setResults(null);
    setError(null);

    try {
      const data = await postIntent(customQuery, profile, sessionId, answers);
      if (!data) throw new Error("Invalid response received from the backend.");
      setResults(data);
    } catch (err) {
      setError(err.message || "Failed to process your request. Ensure backend is running.");
    } finally {
      setLoading(false);
    }
  };

  const handleClarificationAnswer = (questionId, value) => {
    setClarificationAnswers(prev => ({
      ...prev,
      [questionId]: value
    }));
  };

  const handleClarificationSubmit = () => {
    handleSearchSubmit(null, query, clarificationAnswers);
  };

  return (
    <div className="w-full bg-[#F8F7F5] min-h-screen text-[#171717] pb-32 overflow-hidden selection:bg-[#8B5CF6]/20 selection:text-[#8B5CF6]">
      
      {/* 1. HERO SEARCH AREA */}
      <section className="pt-24 pb-8 px-6">
        <div className="max-w-[800px] mx-auto text-center space-y-10">
          <motion.div 
            initial={{ filter: 'blur(10px)', opacity: 0, y: 20 }}
            animate={{ filter: 'blur(0px)', opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
            className="space-y-4"
          >
            <AnimatePresence mode="wait">
              <motion.h1 
                key={results?.mission || "What is your mission?"}
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 10 }}
                className="text-4xl md:text-5xl tracking-tight font-medium"
              >
                {results?.mission || "What is your mission?"}
              </motion.h1>
            </AnimatePresence>
            <p className="text-[#6F6F73] text-lg font-light max-w-[700px] mx-auto">
              {results?.summary || "Describe your goal naturally. CIN handles the rest."}
            </p>
          </motion.div>

          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="w-full space-y-6"
          >
            {/* Controls Row: Profile & Developer Mode Toggles */}
            <div className="flex flex-wrap items-center justify-center gap-4 text-xs font-semibold">
              <div className="flex items-center gap-2 bg-white/70 backdrop-blur-md px-4 py-2 rounded-full border border-black/5 shadow-sm">
                <span className="text-[#6F6F73]">Ranking Strategy:</span>
                <select
                  value={profile}
                  onChange={(e) => setProfile(e.target.value)}
                  className="bg-transparent text-[#171717] focus:outline-none cursor-pointer font-bold"
                >
                  <option value="balanced">Balanced</option>
                  <option value="budget_first">Budget First</option>
                  <option value="quality_first">Quality First</option>
                  <option value="premium">Premium</option>
                </select>
              </div>

              <button
                onClick={() => setDevMode(!devMode)}
                className={`px-4 py-2 rounded-full border transition-all ${
                  devMode 
                    ? 'bg-black text-white border-black shadow-sm' 
                    : 'bg-white/70 backdrop-blur-md text-[#6F6F73] border-black/5 hover:bg-white shadow-sm'
                }`}
              >
                Developer Mode: {devMode ? "ON" : "OFF"}
              </button>
            </div>

            {!isBackendHealthy && (
              <div className="bg-red-500/10 border border-red-500/20 rounded-2xl p-4 flex flex-col sm:flex-row items-center justify-between gap-4 max-w-[800px] mx-auto text-red-600 text-sm font-medium">
                <div className="flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-red-500 animate-ping" />
                  <span>Backend Offline: Recommendation pipeline is currently unavailable.</span>
                </div>
                <button
                  type="button"
                  onClick={checkHealth}
                  className="px-4 py-2 bg-red-500 text-white font-bold rounded-xl hover:bg-red-600 transition-colors cursor-pointer text-xs"
                >
                  Retry Connection
                </button>
              </div>
            )}

            <form onSubmit={(e) => handleSearchSubmit(e)} className="relative group">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. Gamer Bedroom or Coffee Corner"
                disabled={!isBackendHealthy}
                className={`w-full border border-black/5 shadow-xl shadow-black/[0.03] rounded-3xl py-6 pl-8 pr-20 text-lg md:text-xl font-medium focus:outline-none focus:ring-1 focus:ring-black/10 transition-all ${
                  !isBackendHealthy 
                    ? "bg-gray-100 text-gray-400 cursor-not-allowed placeholder-gray-300"
                    : "bg-white text-[#171717] placeholder-[#6F6F73]/50"
                }`}
              />
              <button
                type="submit"
                disabled={!isBackendHealthy}
                className={`absolute right-4 top-1/2 -translate-y-1/2 w-12 h-12 rounded-2xl flex items-center justify-center transition-transform ${
                  !isBackendHealthy 
                    ? "bg-gray-300 text-gray-400 cursor-not-allowed"
                    : "bg-[#171717] text-white hover:bg-black hover:scale-105"
                }`}
              >
                <Search className="w-5 h-5" />
              </button>
            </form>
            
            <AnimatePresence mode="wait">
              {!results ? (
                <motion.div 
                  key="chips" 
                  initial={{ opacity: 0 }} 
                  animate={{ opacity: 1 }} 
                  exit={{ opacity: 0 }} 
                  className={missionChips.length > 8 
                    ? "mt-8 flex overflow-x-auto whitespace-nowrap pb-3 gap-3 max-w-full justify-start scrollbar-thin scrollbar-thumb-zinc-200 scrollbar-track-transparent px-1"
                    : "mt-8 flex flex-wrap justify-center gap-3"
                  }
                >
                  {missionChips.length > 0 ? (
                    missionChips.map((chip, idx) => (
                      <motion.button
                        key={idx}
                        whileHover={isBackendHealthy ? { scale: 1.05 } : {}}
                        whileTap={isBackendHealthy ? { scale: 0.95 } : {}}
                        onClick={() => { 
                          if (isBackendHealthy) {
                            setQuery(chip.text); 
                            handleSearchSubmit(null, chip.text); 
                          }
                        }}
                        disabled={!isBackendHealthy}
                        className={`px-5 py-2 rounded-full border text-sm font-medium transition-all flex-shrink-0 ${
                          !isBackendHealthy 
                            ? "border-black/5 bg-gray-100 text-gray-400 cursor-not-allowed"
                            : "border-black/5 bg-white/50 hover:bg-white text-[#6F6F73] hover:text-[#171717]"
                        }`}
                      >
                        {chip.label}
                      </motion.button>
                    ))
                  ) : (
                    <span className="text-xs text-[#6F6F73] mx-auto">Loading suggestion missions...</span>
                  )}
                </motion.div>
              ) : (
                <motion.div key="intent" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="mt-8 flex flex-wrap justify-center gap-3">
                  {Object.entries(results.intent || {}).map(([key, val], idx) => (
                    <motion.div 
                      key={key} 
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: idx * 0.1 }}
                      className="px-4 py-2 rounded-full bg-white/60 backdrop-blur-md border border-black/5 text-sm shadow-sm"
                    >
                      <span className="text-[#6F6F73] mr-2 capitalize">{key.replace(/_/g, ' ')}:</span>
                      <span className="font-semibold text-[#171717]">{val}</span>
                    </motion.div>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        </div>
      </section>

      {/* 2. LOADING SEQUENCE */}
      <AnimatePresence>
        {loading && (
          <motion.div 
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 1.05 }}
            transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
            className="max-w-[600px] mx-auto py-12 flex flex-col items-center gap-8"
          >
            <div className="w-20 h-20 rounded-3xl bg-white border border-black/5 shadow-[0_20px_50px_rgba(0,0,0,0.06)] flex items-center justify-center relative overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-r from-[#8B5CF6]/10 to-[#D946EF]/10 animate-pulse" />
              <BrainCircuit className="w-8 h-8 text-[#171717] animate-bounce" />
            </div>
            <div className="flex flex-col items-center gap-2">
              <AnimatePresence mode="wait">
                <motion.span 
                  key={loadingStep}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  className="text-sm tracking-widest uppercase font-bold text-[#171717]"
                >
                  {loadingMessages[loadingStep]}
                </motion.span>
              </AnimatePresence>
              <div className="flex gap-1.5 mt-2">
                {loadingMessages.map((_, idx) => (
                  <div key={idx} className={`w-1.5 h-1.5 rounded-full transition-colors duration-300 ${idx <= loadingStep ? 'bg-[#8B5CF6]' : 'bg-black/10'}`} />
                ))}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* 3. ERROR STATE */}
      {error && !loading && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-[800px] mx-auto mt-12 p-6 bg-red-50 border border-red-100 rounded-3xl text-center text-red-600 font-medium">
          {error}
        </motion.div>
      )}

      {/* 4. CLARIFICATION FLOW */}
      {!loading && results && results.needs_clarification && (
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          className="max-w-[700px] mx-auto px-6 mt-6"
        >
          <GlassCard className="p-8 space-y-8 bg-white border border-black/5 rounded-[2rem] shadow-xl" hover={false}>
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-[16px] bg-[#8B5CF6]/10 flex items-center justify-center shrink-0">
                <BrainCircuit className="w-6 h-6 text-[#8B5CF6]" />
              </div>
              <div>
                <h3 className="text-xl font-bold tracking-tight text-[#171717]">Intent Clarification</h3>
                <p className="text-sm text-[#6F6F73]">Please answer a few questions to finalize recommendations.</p>
              </div>
            </div>
            
            <div className="space-y-6">
              {results.clarification_questions.map((q) => (
                <div key={q.id} className="space-y-3">
                  <label className="text-sm font-semibold text-[#171717] block">{q.question}</label>
                  
                  {q.type === 'SINGLE_SELECT' && (
                    <div className="flex flex-wrap gap-2">
                      {q.options.map(opt => (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => handleClarificationAnswer(q.id, opt)}
                          className={`px-4 py-2 text-xs font-semibold rounded-full border transition-all ${
                            clarificationAnswers[q.id] === opt
                              ? 'bg-black text-white border-black'
                              : 'bg-white text-[#6F6F73] border-black/5 hover:bg-black/5'
                          }`}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  )}
                  
                  {q.type === 'MULTI_SELECT' && (
                    <div className="flex flex-wrap gap-2">
                      {q.options.map(opt => {
                        const currentAnswers = clarificationAnswers[q.id] ? clarificationAnswers[q.id].split(",") : [];
                        const isSelected = currentAnswers.includes(opt);
                        return (
                          <button
                            key={opt}
                            type="button"
                            onClick={() => {
                              let newAnswers;
                              if (isSelected) {
                                newAnswers = currentAnswers.filter(a => a !== opt);
                              } else {
                                newAnswers = [...currentAnswers, opt];
                              }
                              handleClarificationAnswer(q.id, newAnswers.join(","));
                            }}
                            className={`px-4 py-2 text-xs font-semibold rounded-full border transition-all ${
                              isSelected
                                ? 'bg-black text-white border-black'
                                : 'bg-white text-[#6F6F73] border-black/5 hover:bg-black/5'
                            }`}
                          >
                            {opt}
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {q.type === 'BOOLEAN' && (
                    <div className="flex gap-2">
                      {['Yes', 'No'].map(opt => (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => handleClarificationAnswer(q.id, opt)}
                          className={`px-4 py-2 text-xs font-semibold rounded-full border transition-all ${
                            clarificationAnswers[q.id] === opt
                              ? 'bg-black text-white border-black'
                              : 'bg-white text-[#6F6F73] border-black/5 hover:bg-black/5'
                          }`}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  )}

                  {q.type === 'NUMBER' && (
                    <input
                      type="number"
                      placeholder="Enter details..."
                      value={clarificationAnswers[q.id] || ""}
                      onChange={(e) => handleClarificationAnswer(q.id, e.target.value)}
                      className="w-full bg-[#F8F7F5] border border-black/5 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-1 focus:ring-black/10 text-[#171717]"
                    />
                  )}
                </div>
              ))}
            </div>

            <div className="pt-6 border-t border-black/5 flex justify-end">
              <button
                onClick={handleClarificationSubmit}
                className="px-6 py-3 rounded-full bg-[#8B5CF6] hover:bg-[#7c4fe3] text-white text-sm font-semibold shadow-md flex items-center gap-2 transition-transform active:scale-95"
              >
                Submit Answers
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </GlassCard>
        </motion.div>
      )}

      {/* 5. RESULTS VIEW */}
      {!loading && results && !results.needs_clarification && !error && (
        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, staggerChildren: 0.1 }}
          className="max-w-[1200px] mx-auto px-6 space-y-12"
        >
          {/* Commerce Flow Header */}
          <CommerceFlow active={true} network={results.commerceNetwork} />

          {/* Developer Mode Pipeline stats */}
          {devMode && results.pipeline_stats && (
            <motion.div 
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              className="grid grid-cols-2 md:grid-cols-6 gap-4"
            >
              {[
                { label: 'Retrieved', value: results.pipeline_stats.retrieved },
                { label: 'Filtered', value: results.pipeline_stats.filtered },
                { label: 'Returned', value: results.pipeline_stats.returned },
                { label: 'Exec Time', value: `${results.pipeline_stats.execution_ms} ms` },
                { label: 'Retrieval Latency', value: `${results.pipeline_stats.retrieval_ms} ms` },
                { label: 'Ranking Latency', value: `${results.pipeline_stats.ranking_ms} ms` }
              ].map((stat, idx) => (
                <div key={idx} className="bg-white/80 backdrop-blur-md rounded-2xl p-4 border border-black/5 shadow-sm text-center">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-[#6F6F73]">{stat.label}</div>
                  <div className="text-sm font-extrabold text-[#171717] mt-1">{stat.value}</div>
                </div>
              ))}
            </motion.div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            
            {/* Left Column: Bundle & Products */}
            <div className="lg:col-span-2 space-y-8">
              
              {/* Curated Bundle Card */}
              {results.bundle && (
                <motion.div 
                  initial={{ opacity: 0, y: 40 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="bg-white rounded-[2rem] p-8 border border-black/5 shadow-[0_8px_30px_rgba(0,0,0,0.03)] flex flex-col md:flex-row gap-8 items-center"
                >
                  <div className="flex-1 space-y-4">
                    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 text-emerald-600 text-xs font-bold uppercase tracking-wider">
                      <Sparkles className="w-3 h-3" /> Recommended Bundle
                    </div>
                    <h2 className="text-3xl font-bold tracking-tight text-[#171717]">
                      {results.bundle.name}
                    </h2>
                    
                    <div className="text-4xl font-extrabold text-[#8B5CF6]">
                      ₹{results.bundle.total_price?.toLocaleString() || 0}
                    </div>

                    <div className="flex flex-wrap gap-4 text-xs font-semibold text-[#6F6F73] pt-2 border-t border-black/5">
                      <span>Score: <strong className="text-[#171717]">{results.bundle.bundle_score?.toFixed(1) || '0.0'}</strong></span>
                      <span>Product Count: <strong className="text-[#171717]">{results.bundle.product_count}</strong></span>
                      {results.bundle.estimated_remaining_cost > 0 && (
                        <span>Est. Remaining Cost: <strong className="text-[#171717]">₹{results.bundle.estimated_remaining_cost.toLocaleString()}</strong></span>
                      )}
                    </div>
                  </div>

                  <div className="flex flex-col items-center gap-2 border-l border-black/5 pl-8 shrink-0">
                    <CircularProgress progress={Math.round(results.bundle.completion_percentage * 100) || 100} />
                    <span className="text-[10px] uppercase font-bold tracking-widest text-[#6F6F73]">Completion</span>
                  </div>
                </motion.div>
              )}

              {/* Budget & Missing Categories */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <MoneyLeftCard remainingBudget={results.bundle?.remaining_budget || 0} />
                
                {results.missingCategories && results.missingCategories.length > 0 ? (
                  <div className="bg-white rounded-3xl p-6 border border-black/5 shadow-sm flex flex-col justify-center gap-3">
                    <h3 className="text-xs uppercase tracking-widest font-bold text-[#6F6F73] flex items-center gap-1.5">
                      <ShieldAlert className="w-3.5 h-3.5 text-[#FFB900]" /> Missing Essentials
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {results.missingCategories.map((cat, idx) => (
                        <div key={idx} className="px-3 py-1 rounded-lg bg-[#FFB900]/10 text-[#FFB900] text-xs font-semibold flex items-center gap-1.5">
                          <Plus className="w-3 h-3 opacity-75" /> {cat}
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="bg-white rounded-3xl p-6 border border-black/5 shadow-sm flex flex-col justify-center items-center text-center gap-1">
                    <div className="w-8 h-8 rounded-full bg-emerald-50 text-emerald-500 flex items-center justify-center mb-1">
                      <Check className="w-4 h-4" strokeWidth={3} />
                    </div>
                    <span className="text-xs font-bold text-[#171717]">All Essentials Mapped</span>
                    <span className="text-[11px] text-[#6F6F73]">No missing categories found.</span>
                  </div>
                )}
              </div>

              {/* Products Grid */}
              <div className="space-y-6">
                <h3 className="text-xl font-bold tracking-tight">Curated Products</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {results.shoppingPlan.length === 0 ? (
                    <div className="bg-white rounded-3xl p-8 border border-black/5 shadow-sm text-center col-span-2 text-[#6F6F73] min-h-[200px] flex flex-col items-center justify-center">
                      <ShoppingBag className="w-8 h-8 text-[#6F6F73]/30 mb-2" />
                      <p className="font-semibold text-base text-[#171717]">No products matched this specific query.</p>
                      <p className="text-xs mt-1">Please try modifying your query, budget, or strategy profile.</p>
                    </div>
                  ) : (
                    results.shoppingPlan.map((product, idx) => (
                    <motion.div
                      key={product.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.3 + (idx * 0.1) }}
                      whileHover={{ y: -6, boxShadow: "0 20px 40px rgba(0,0,0,0.08)" }}
                      className="bg-white rounded-3xl p-4 border border-black/5 shadow-sm group relative overflow-hidden transition-all duration-300 flex flex-col justify-between"
                    >
                      <div>
                        <div className="aspect-[4/3] bg-[#F2F1EE] rounded-2xl overflow-hidden mb-4 relative">
                          {product.image_url && !failedImages[product.id] ? (
                            <img 
                              src={product.image_url} 
                              alt={product.name} 
                              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700 ease-out" 
                              onError={() => handleImageError(product.id)}
                            />
                          ) : (
                            <div className="w-full h-full flex items-center justify-center">
                              <ShoppingBag className="w-8 h-8 text-[#6F6F73]/30" />
                            </div>
                          )}
                          <div className="absolute top-3 right-3 bg-white/90 backdrop-blur px-2.5 py-1 rounded-full text-xs font-bold flex items-center gap-1 shadow-sm">
                            <Star className="w-3 h-3 text-[#171717] fill-current" />
                            {product.rating}
                          </div>
                        </div>
                        
                        <div className="px-2 space-y-2 pb-2">
                          <span className="text-[10px] font-bold uppercase tracking-wider text-[#6F6F73] block">{product.brand || 'Generic'} · {product.category || 'Standard'}</span>
                          <h3 className="font-semibold text-base leading-tight line-clamp-2 text-[#171717] group-hover:text-[#8B5CF6] transition-colors">
                            {product.name}
                          </h3>
                          <p className="text-lg font-bold text-[#171717]">
                            {product.price}
                          </p>
                        </div>
                      </div>

                      {/* Hover Reveal Justification / Specs */}
                      <div className="absolute inset-x-0 bottom-0 p-4 bg-white/95 backdrop-blur-md border-t border-black/5 translate-y-full group-hover:translate-y-0 transition-transform duration-300 ease-out shadow-[0_-10px_20px_rgba(0,0,0,0.05)] space-y-3 flex flex-col justify-between h-[65%]">
                        <p className="text-xs font-medium text-[#6F6F73] leading-relaxed flex items-start gap-2 overflow-y-auto custom-scrollbar">
                          <Sparkles className="w-4 h-4 text-[#8B5CF6] shrink-0 mt-0.5" />
                          {product.whyWePickedThis}
                        </p>
                        
                        <div className="flex justify-between items-center text-[10px] font-bold tracking-wider text-[#6F6F73] pt-2 border-t border-black/5 shrink-0">
                          <span>Quality: <strong className="text-[#8B5CF6]">{product.quality_score}</strong></span>
                          <span>Score: <strong className="text-black">{product.final_score?.toFixed(1) || '0.0'}</strong></span>
                        </div>
                      </div>
                    </motion.div>
                  )))}
                </div>
              </div>
            </div>

            {/* Right Column: AI & Logistics */}
            <div className="space-y-8">
              <AICopilot 
                reasoning={results.summary} 
                onSuggestionClick={(chip) => {
                  setQuery(chip);
                  handleSearchSubmit(null, chip);
                }} 
              />
              <LogisticsSnapshot logistics={results.logistics} />
              <DecisionTimeline timeline={results.decisionTimeline} />
            </div>

          </div>
        </motion.div>
      )}

      {/* 6. INITIAL STATE: EMPTY / NEARBY */}
      {!loading && !results && !error && (
        <div className="max-w-[1200px] mx-auto px-6 mt-32 space-y-12">
          {nearbyProducts.length > 0 ? (
            <div className="space-y-8">
              <div className="text-center">
                <h2 className="text-xs uppercase tracking-widest font-bold text-[#6F6F73]">Available Locally</h2>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
                {nearbyProducts.map((prod, idx) => (
                  <motion.div key={prod.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: idx * 0.05 }} className="group cursor-pointer">
                    <div className="aspect-square bg-[#F2F1EE] rounded-2xl mb-4 overflow-hidden relative">
                      {prod.image_url && !failedImages[prod.id] ? (
                        <img src={prod.image_url} alt={prod.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700 ease-out" onError={() => handleImageError(prod.id)} />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center"><ShoppingBag className="w-6 h-6 text-[#6F6F73]/30" /></div>
                      )}
                    </div>
                    <h3 className="text-sm font-medium text-[#171717] line-clamp-1 group-hover:text-[#8B5CF6] transition-colors">{prod.name}</h3>
                    <p className="text-sm font-bold text-[#6F6F73] mt-1">₹{prod.price}</p>
                  </motion.div>
                ))}
              </div>
            </div>
          ) : (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center justify-center py-20 text-center gap-4">
              <div className="w-16 h-16 rounded-2xl bg-white border border-black/5 flex items-center justify-center shadow-sm">
                <Sparkles className="w-6 h-6 text-[#171717]/40" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-[#171717]">No recommendations yet</h3>
                <p className="text-sm text-[#6F6F73] mt-1">Enter a mission above to activate the intelligence network.</p>
              </div>
            </motion.div>
          )}
        </div>
      )}
    </div>
  );
}
