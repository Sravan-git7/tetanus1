import React, { useState, useEffect } from 'react';
import { Search, Sparkles, Tag, Star, Gift, ShoppingCart, Info, BrainCircuit, ArrowRight } from 'lucide-react';
import { postIntent } from '../services/api';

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

export default function CustomerView() {
  const defaultQuery = "Gamer Bedroom";
  const [query, setQuery] = useState(defaultQuery);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [failedImages, setFailedImages] = useState({});
  const [missionChips, setMissionChips] = useState([]);
  const [profile, setProfile] = useState("balanced");
  const [sessionId, setSessionId] = useState(null);
  const [clarificationAnswers, setClarificationAnswers] = useState({});

  const handleImageError = (id) => {
    setFailedImages(prev => ({ ...prev, [id]: true }));
  };

  // Generate unique session ID on mount
  useEffect(() => {
    setSessionId(Math.random().toString(36).substring(2) + Date.now().toString(36));
  }, []);

  // Load suggestion chips dynamically from GET /api/v1/missions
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
        console.error("Failed to load missions:", err);
        setMissionChips(FALLBACK_MISSIONS.map(m => ({ label: m, text: m })));
      }
    };
    fetchMissions();
  }, []);

  const handleSearchSubmit = async (e, customQuery = query, answers = null) => {
    if (e) e.preventDefault();
    if (!customQuery.trim()) return;

    setLoading(true);
    setResults(null);
    try {
      const data = await postIntent(customQuery, profile, sessionId, answers);
      setResults(data);
    } catch (err) {
      console.error(err);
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

  useEffect(() => {
    setQuery(defaultQuery);
  }, []);

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-12 text-[#171717]">
      {/* Header Section */}
      <div className="text-center space-y-3">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-[#171717]">
          AI Personal Shopper
        </h1>
        <p className="text-[#6F6F73] max-w-2xl mx-auto text-sm md:text-base">
          Describe what you are looking for in natural language. Our neural agent will extract your intent and construct a tailored shopping plan.
        </p>
      </div>

      {/* Main Command Center Card */}
      <div className="max-w-3xl mx-auto bg-white rounded-3xl p-6 md:p-8 shadow-xl border border-black/5 relative overflow-hidden">
        <form onSubmit={(e) => handleSearchSubmit(e)} className="space-y-6">
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <label className="text-xs font-semibold tracking-widest text-[#6F6F73] uppercase">
                What are you looking for?
              </label>
              
              <div className="flex items-center gap-1.5 text-xs font-semibold">
                <span className="text-[#6F6F73]">Strategy:</span>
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
            </div>
            
            <div className="relative group">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. Gamer Bedroom"
                className="w-full pl-5 pr-14 py-4 md:py-5 bg-[#F8F7F5] border border-black/5 focus:border-[#8B5CF6] focus:ring-1 focus:ring-[#8B5CF6] rounded-2xl text-[#171717] placeholder-[#6F6F73]/50 focus:outline-none transition-all duration-300 text-sm md:text-base"
              />
              <button
                type="submit"
                className="absolute right-3 top-1/2 -translate-y-1/2 p-2.5 rounded-xl bg-[#171717] hover:bg-black text-white shadow-md transition-all duration-300 hover:scale-105"
              >
                <Search className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Quick Select Chips */}
          <div className="space-y-2.5">
            <span className="text-xs text-[#6F6F73]">Quick suggestions:</span>
            <div className={missionChips.length > 8 
              ? "flex overflow-x-auto whitespace-nowrap pb-3 gap-2 max-w-full justify-start scrollbar-thin scrollbar-thumb-zinc-200 scrollbar-track-transparent px-1"
              : "flex flex-wrap gap-2"
            }>
              {missionChips.length > 0 ? (
                missionChips.map((chip, index) => (
                  <button
                    key={index}
                    type="button"
                    onClick={() => { setQuery(chip.text); handleSearchSubmit(null, chip.text); }}
                    className="px-3.5 py-1.5 rounded-full text-xs font-medium border border-black/5 bg-white hover:bg-black/5 text-[#6F6F73] hover:text-[#171717] transition-all duration-200 cursor-pointer shadow-sm flex-shrink-0"
                  >
                    {chip.label}
                  </button>
                ))
              ) : (
                <span className="text-xs text-[#6F6F73]">Loading suggestion missions...</span>
              )}
            </div>
          </div>
        </form>
      </div>

      {/* Loading Skeleton State */}
      {loading && (
        <div className="space-y-8 animate-pulse">
          <div className="flex justify-center gap-2 max-w-xl mx-auto">
            <div className="h-7 w-24 bg-[#E5E5E5] rounded-full" />
            <div className="h-7 w-28 bg-[#E5E5E5] rounded-full" />
            <div className="h-7 w-20 bg-[#E5E5E5] rounded-full" />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[1, 2, 3].map((n) => (
              <div key={n} className="bg-white border border-black/5 rounded-2xl p-5 space-y-4">
                <div className="w-full aspect-video rounded-xl bg-[#E5E5E5]" />
                <div className="h-5 w-2/3 bg-[#E5E5E5] rounded" />
                <div className="h-4 w-1/4 bg-[#E5E5E5] rounded" />
                <div className="space-y-2 pt-2">
                  <div className="h-3 w-full bg-[#E5E5E5] rounded" />
                  <div className="h-3 w-5/6 bg-[#E5E5E5] rounded" />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {!loading && !results && (
        <div className="text-center py-12 space-y-4 max-w-md mx-auto">
          <div className="inline-flex p-4 bg-white border border-black/5 rounded-2xl text-[#6F6F73]">
            <Sparkles className="w-8 h-8" />
          </div>
          <div className="space-y-1">
            <h3 className="text-base font-semibold text-[#171717]">No Shopping Plan Generated</h3>
            <p className="text-xs text-[#6F6F73]">
              Submit the query above or select a suggestion chip to let the AI build your shopping recommendation flow.
            </p>
          </div>
        </div>
      )}

      {/* Results View */}
      {!loading && results && !results.needs_clarification && (
        <div className="space-y-8 transition-all duration-500 ease-in-out">
          
          {/* Extracted Intent Section */}
          <div className="flex flex-col items-center gap-3">
            <div className="flex items-center gap-2 text-xs font-semibold text-[#6F6F73] uppercase tracking-widest">
              <Info className="w-3.5 h-3.5 text-[#8B5CF6]" />
              Extracted Intent
            </div>
            <div className="flex flex-wrap justify-center gap-2 max-w-2xl">
              {Object.entries(results.intent).map(([key, value]) => (
                <div
                  key={key}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-[#8B5CF6]/20 bg-[#8B5CF6]/5 text-xs text-[#8B5CF6] font-medium"
                >
                  <span className="opacity-60 capitalize">{key.replace(/_/g, ' ')}:</span>
                  <span>{value}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Shopping Plan Products Grid */}
          <div className="space-y-4">
            <h2 className="text-xl md:text-2xl font-bold text-[#171717] flex items-center gap-2">
              <Gift className="w-5 h-5 text-[#8B5CF6]" />
              Suggested Shopping Plan
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {results.shoppingPlan.length === 0 ? (
                <div className="bg-white border border-black/5 shadow-sm rounded-2xl p-8 text-center col-span-3 text-[#6F6F73] min-h-[200px] flex flex-col items-center justify-center w-full">
                  <Gift className="w-8 h-8 text-[#6F6F73]/30 mb-2 animate-pulse" />
                  <p className="font-semibold text-base text-[#171717]">No products matched this specific query.</p>
                  <p className="text-xs mt-1">Please try refining your search or changing the strategy profile.</p>
                </div>
              ) : (
                results.shoppingPlan.map((product) => (
                  <div
                    key={product.id}
                    className="bg-white border border-black/5 shadow-sm rounded-2xl p-5 flex flex-col justify-between group transition-all duration-300 relative overflow-hidden"
                  >
                    <div className="space-y-4">
                      <div className="w-full aspect-video rounded-xl bg-slate-800 flex items-center justify-center relative overflow-hidden">
                        {product.image_url && !failedImages[product.id] ? (
                          <img 
                            src={product.image_url} 
                            alt={product.name} 
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" 
                            onError={() => handleImageError(product.id)}
                          />
                        ) : (
                          <div className={`w-full h-full bg-gradient-to-br ${product.imageColor} flex items-center justify-center`}>
                            <Gift className="w-10 h-10 text-slate-400 opacity-60 absolute group-hover:rotate-6 group-hover:scale-110 transition-all duration-300" />
                          </div>
                        )}
                        <div className="absolute top-2 right-2 flex items-center gap-1 bg-white/90 backdrop-blur px-2 py-0.5 rounded-md text-[10px] text-[#171717] font-bold shadow-sm">
                          <Star className="w-3.5 h-3.5 fill-current" />
                          {product.rating}
                        </div>
                      </div>

                      <div className="space-y-1">
                        <span className="text-[10px] uppercase font-bold text-[#6F6F73] block">{product.brand || 'Generic'}</span>
                        <h3 className="font-bold text-[#171717] group-hover:text-[#8B5CF6] transition-colors line-clamp-1">
                          {product.name}
                        </h3>
                        <div className="flex items-baseline gap-2">
                          <span className="text-lg font-extrabold text-[#171717]">{product.price}</span>
                          {product.originalPrice && (
                            <span className="text-xs text-[#6F6F73] line-through">{product.originalPrice}</span>
                          )}
                        </div>
                      </div>

                      <div className="pt-2 border-t border-black/5">
                        <p className="text-xs text-[#6F6F73] italic pl-3 border-l-2 border-[#8B5CF6]/40 line-clamp-3">
                          "{product.whyWePickedThis}"
                        </p>
                      </div>
                    </div>

                    <button className="mt-5 w-full py-2.5 rounded-xl border border-black/5 bg-[#F8F7F5] group-hover:bg-black group-hover:text-white text-[#171717] text-xs font-semibold flex items-center justify-center gap-1.5 transition-all duration-300">
                      <ShoppingCart className="w-3.5 h-3.5" />
                      Select & Customize
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Clarification Flow */}
      {!loading && results && results.needs_clarification && (
        <div className="max-w-2xl mx-auto bg-white border border-black/5 shadow-xl rounded-3xl p-6 md:p-8 space-y-6">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-[#8B5CF6]/10 flex items-center justify-center shrink-0">
              <BrainCircuit className="w-6 h-6 text-[#8B5CF6]" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-[#171717]">Intent Clarification</h3>
              <p className="text-xs text-[#6F6F73]">Please answer a few questions to help us tailor your recommendations.</p>
            </div>
          </div>
          
          <div className="space-y-5">
            {results.clarification_questions.map((q) => (
              <div key={q.id} className="space-y-2">
                <label className="text-xs font-bold text-[#6F6F73] uppercase tracking-wider block">{q.question}</label>
                
                {q.type === 'SINGLE_SELECT' && (
                  <div className="flex flex-wrap gap-2">
                    {q.options.map(opt => (
                      <button
                        key={opt}
                        type="button"
                        onClick={() => handleClarificationAnswer(q.id, opt)}
                        className={`px-3.5 py-1.5 text-xs font-semibold rounded-full border transition-all ${
                          clarificationAnswers[q.id] === opt
                            ? 'bg-[#171717] text-white border-[#171717]'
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
                          className={`px-3.5 py-1.5 text-xs font-semibold rounded-full border transition-all ${
                            isSelected
                              ? 'bg-[#171717] text-white border-[#171717]'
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
                        className={`px-3.5 py-1.5 text-xs font-semibold rounded-full border transition-all ${
                          clarificationAnswers[q.id] === opt
                            ? 'bg-[#171717] text-white border-[#171717]'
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
                    className="w-full bg-[#F8F7F5] border border-black/5 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-1 focus:ring-[#8B5CF6]/30 text-[#171717]"
                  />
                )}
              </div>
            ))}
          </div>

          <div className="pt-4 border-t border-black/5 flex justify-end">
            <button
              onClick={handleClarificationSubmit}
              className="px-5 py-2.5 rounded-xl bg-[#8B5CF6] hover:bg-[#7c4fe3] text-white text-xs font-semibold shadow-md flex items-center gap-1.5 transition-transform active:scale-95 cursor-pointer animate-none"
            >
              Submit Answers
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
