import React, { useState, useEffect } from 'react';
import { GlassCard, SectionHeader } from '../../components/seller/DesignSystem';
import { FileText, CheckCircle2, XCircle, ArrowUpRight } from 'lucide-react';
import EmptyStateCard from '../../components/seller/EmptyStateCard';
import { motion } from 'framer-motion';
import { fetchSellerBundles } from '../../services/sellerApi';

export default function BundleRequests() {
  const [bundles, setBundles] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const getBundles = async () => {
      try {
        setLoading(true);
        const data = await fetchSellerBundles();
        setBundles(data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    getBundles();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 mt-2 animate-pulse">
        <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
          <div className="h-16 w-1/3 bg-[#E5E5E5] rounded-3xl"></div>
          <div className="h-6 w-1/2 bg-[#E5E5E5] rounded-full"></div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="h-[250px] bg-[#E5E5E5] rounded-[28px]"></div>
          <div className="h-[250px] bg-[#E5E5E5] rounded-[28px]"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Bundle Requests
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          AI-generated product bundles pending your approval.
        </p>
      </div>

      {bundles.length === 0 ? (
        <div className="w-full flex">
          <EmptyStateCard 
            title="No bundle requests yet"
            message="This section automatically updates once live data becomes available."
            icon={FileText}
          />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {bundles.map((bundle, index) => (
            <GlassCard key={index} className="p-8 flex flex-col justify-between h-[300px]">
              <div>
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h3 className="text-xl font-bold text-[#111111] mb-1">{bundle.bundle_name}</h3>
                    <span className="text-[12px] text-[#6B6B6B] font-medium">Estimated Cost: ₹{bundle.estimated_cost?.toLocaleString()}</span>
                  </div>
                  <div className="flex items-center gap-2 bg-[#8B5CF6]/10 px-3 py-1.5 rounded-full">
                    <span className="text-[10px] font-bold uppercase tracking-widest text-[#8B5CF6]">Coverage: {Math.round(bundle.coverage * 100)}%</span>
                  </div>
                </div>
                
                <div className="space-y-3 max-h-[120px] overflow-y-auto pr-2 custom-scrollbar">
                  {bundle.products?.map((p, idx) => (
                    <div key={idx} className="flex justify-between items-center text-sm font-medium">
                      <span className="text-[#111111] truncate max-w-[250px]">{p.name}</span>
                      <span className="text-[#6B6B6B]">₹{p.price?.toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
              
              <div className="flex gap-4 mt-6 border-t border-black/[0.04] pt-6">
                <button className="flex-1 bg-[#111111] text-white py-3 rounded-full text-sm font-semibold hover:bg-black transition-all flex items-center justify-center gap-2">
                  <CheckCircle2 className="w-4 h-4" /> Approve
                </button>
                <button className="flex-1 border border-black/10 text-[#6B6B6B] py-3 rounded-full text-sm font-semibold hover:bg-black/[0.02] transition-all flex items-center justify-center gap-2">
                  <XCircle className="w-4 h-4" /> Reject
                </button>
              </div>
            </GlassCard>
          ))}
        </div>
      )}
    </div>
  );
}
