import React, { useState, useEffect } from 'react';
import { GlassCard, SectionHeader } from '../../components/seller/DesignSystem';
import { Target, DollarSign, Award, Layers, ListChecks } from 'lucide-react';
import { fetchSellerMissions } from '../../services/sellerApi';

export default function Missions() {
  const [missions, setMissions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const getMissions = async () => {
      try {
        setLoading(true);
        const data = await fetchSellerMissions();
        setMissions(data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    getMissions();
  }, []);

  const getPriorityBadge = (priority) => {
    switch (priority) {
      case 'CRITICAL':
      case 'HIGH':
        return <span className="px-3 py-1 text-[10px] font-bold tracking-wider rounded-full bg-[#EA3943]/15 text-[#EA3943]">HIGH PRIORITY</span>;
      case 'MEDIUM':
      case 'NORMAL':
        return <span className="px-3 py-1 text-[10px] font-bold tracking-wider rounded-full bg-[#8B5CF6]/15 text-[#8B5CF6]">NORMAL</span>;
      case 'LOW':
        return <span className="px-3 py-1 text-[10px] font-bold tracking-wider rounded-full bg-black/5 text-[#6B6B6B]">LOW</span>;
      default:
        return <span className="px-3 py-1 text-[10px] font-bold tracking-wider rounded-full bg-black/5 text-[#6B6B6B]">{priority}</span>;
    }
  };

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Active Missions
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          AI intent extraction and network-mapped consumer goals.
        </p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <div className="w-8 h-8 border-4 border-black border-t-transparent rounded-full animate-spin"></div>
        </div>
      ) : missions.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <div className="w-16 h-16 rounded-[24px] bg-black/[0.04] flex items-center justify-center mb-6">
            <Target className="w-8 h-8 text-[#6B6B6B]/50" strokeWidth={1.5} />
          </div>
          <p className="text-[20px] font-semibold text-[#111111] mb-2">No active missions yet</p>
          <p className="text-[14px] font-medium text-[#6B6B6B]">This section automatically updates once live data becomes available.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {missions.map((m) => (
            <GlassCard key={m.mission_id} className="p-8 flex flex-col justify-between min-h-[400px]">
              <div className="space-y-6">
                {/* Header */}
                <div className="flex justify-between items-start border-b border-black/[0.04] pb-4">
                  <div>
                    <h3 className="text-2xl font-bold text-[#111111] tracking-tight mb-1">{m.mission_name}</h3>
                    <div className="flex items-center gap-2">
                      {getPriorityBadge(m.priority)}
                      <span className="text-[12px] text-[#6B6B6B] font-medium">Status: {m.status}</span>
                    </div>
                  </div>
                  {m.budget_estimate && (
                    <div className="text-right">
                      <div className="text-[10px] font-bold uppercase tracking-wider text-[#6B6B6B]">Budget Limit</div>
                      <div className="text-xl font-bold text-[#111111]">₹{m.budget_estimate.toLocaleString()}</div>
                    </div>
                  )}
                </div>

                {/* Raw Query & Decomposed Summary */}
                <div className="space-y-2">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-[#6B6B6B]">Consumer Request</div>
                  <blockquote className="border-l-2 border-[#111111]/10 pl-4 py-1 text-[15px] font-medium italic text-[#333]">
                    "{m.raw_text}"
                  </blockquote>
                  <p className="text-[13px] text-[#6B6B6B] font-medium leading-relaxed">
                    {m.decomposed_summary}
                  </p>
                </div>

                {/* Categories */}
                {m.supported_categories?.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-[#6B6B6B]">Associated Categories</div>
                    <div className="flex flex-wrap gap-2">
                      {m.supported_categories.map((c, i) => (
                        <span key={i} className="px-3 py-1 bg-black/[0.03] border border-black/5 rounded-full text-xs font-semibold text-[#111111]">{c}</span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Essential & Optional Products lists */}
                <div className="grid grid-cols-2 gap-6 pt-2">
                  {m.essential_products?.length > 0 && (
                    <div className="space-y-2">
                      <div className="text-[10px] font-bold uppercase tracking-wider text-[#6B6B6B] flex items-center gap-1.5"><ListChecks className="w-3.5 h-3.5 text-[#16C784]" /> Essential</div>
                      <ul className="text-xs space-y-1.5 font-medium text-[#333]">
                        {m.essential_products.map((item, idx) => (
                          <li key={idx} className="truncate">• {item}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {m.optional_products?.length > 0 && (
                    <div className="space-y-2">
                      <div className="text-[10px] font-bold uppercase tracking-wider text-[#6B6B6B] flex items-center gap-1.5"><Layers className="w-3.5 h-3.5 text-[#8B5CF6]" /> Optional</div>
                      <ul className="text-xs space-y-1.5 font-medium text-[#333]">
                        {m.optional_products.map((item, idx) => (
                          <li key={idx} className="truncate">• {item}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>

              {/* Footer */}
              <div className="mt-8 border-t border-black/[0.04] pt-4 flex justify-between items-center text-xs font-semibold text-[#6B6B6B]">
                <span>Created {new Date(m.created_at).toLocaleDateString()}</span>
                <span className="text-[#8B5CF6] font-bold">{m.candidate_products_count} linked candidate products</span>
              </div>
            </GlassCard>
          ))}
        </div>
      )}
    </div>
  );
}
