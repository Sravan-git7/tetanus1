import React, { useState, useEffect } from 'react';
import { GlassCard, AnimatedNumber, SectionHeader } from '../../components/seller/DesignSystem';
import { Box, CheckCircle2, AlertTriangle, XCircle, BarChart2 } from 'lucide-react';
import EmptyStateCard from '../../components/seller/EmptyStateCard';
import { fetchSellerInventory } from '../../services/sellerApi';

export default function Inventory() {
  const [inventory, setInventory] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const getInventory = async () => {
      try {
        setLoading(true);
        setError(false);
        const data = await fetchSellerInventory();
        setInventory(data);
      } catch (err) {
        console.error('Inventory load failed:', err);
        setError(true);
      } finally {
        setLoading(false);
      }
    };
    getInventory();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 mt-2 animate-pulse">
        <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
          <div className="h-16 w-1/3 bg-[#E5E5E5] rounded-3xl"></div>
          <div className="h-6 w-1/2 bg-[#E5E5E5] rounded-full"></div>
        </div>
        <div className="grid grid-cols-1 gap-6">
          <div className="h-[120px] bg-[#E5E5E5] rounded-[28px] md:max-w-xs"></div>
        </div>
        <div className="h-[300px] bg-[#E5E5E5] rounded-[28px]"></div>
      </div>
    );
  }

  const hasData = inventory && inventory.total_inventory > 0;

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Inventory Intelligence
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          AI forecasting and predictive stock management.
        </p>
      </div>

      {!hasData ? (
        <div className="w-full flex">
          <EmptyStateCard 
            title="No inventory data available yet"
            message="This section automatically updates once live data becomes available."
            icon={Box}
          />
        </div>
      ) : (
        <div className="space-y-8">
          {/* KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <GlassCard className="p-6 flex flex-col justify-between h-[130px]">
              <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Total Stock</div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-black/[0.04] flex items-center justify-center"><Box className="w-5 h-5 text-[#111111]" /></div>
                <span className="text-[36px] leading-none font-medium tracking-tight"><AnimatedNumber value={inventory.total_inventory} /></span>
              </div>
            </GlassCard>

            <GlassCard className="p-6 flex flex-col justify-between h-[130px]">
              <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">In Stock</div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-[#16C784]/[0.1] flex items-center justify-center"><CheckCircle2 className="w-5 h-5 text-[#16C784]" /></div>
                <span className="text-[36px] leading-none font-medium tracking-tight"><AnimatedNumber value={inventory.in_stock} /></span>
              </div>
            </GlassCard>

            <GlassCard className="p-6 flex flex-col justify-between h-[130px]">
              <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Low Stock</div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-[#FFB900]/[0.1] flex items-center justify-center"><AlertTriangle className="w-5 h-5 text-[#FFB900]" /></div>
                <span className="text-[36px] leading-none font-medium tracking-tight"><AnimatedNumber value={inventory.low_stock} /></span>
              </div>
            </GlassCard>

            <GlassCard className="p-6 flex flex-col justify-between h-[130px]">
              <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Out Of Stock</div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-[#EA3943]/[0.1] flex items-center justify-center"><XCircle className="w-5 h-5 text-[#EA3943]" /></div>
                <span className="text-[36px] leading-none font-medium tracking-tight"><AnimatedNumber value={inventory.out_of_stock} /></span>
              </div>
            </GlassCard>
          </div>

          {/* Breakdown Grids */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <GlassCard className="p-8 flex flex-col min-h-[300px]">
              <SectionHeader title="Category Breakdown" icon={BarChart2} />
              <div className="flex-1 space-y-4 pr-2 custom-scrollbar overflow-y-auto max-h-[350px]">
                {inventory.inventory_by_category?.map((item, idx) => (
                  <div key={idx} className="flex justify-between items-center text-sm border-b border-black/[0.03] pb-3">
                    <span className="text-[#111111] font-semibold">{item.category}</span>
                    <div className="flex items-center gap-6">
                      <span className="text-[12px] text-[#6B6B6B]">{item.product_count} Products</span>
                      <span className="text-[#111111] font-bold">{item.stock_count?.toLocaleString()} units</span>
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>

            <GlassCard className="p-8 flex flex-col min-h-[300px]">
              <SectionHeader title="Brand Breakdown" icon={Box} />
              <div className="flex-1 space-y-4 pr-2 custom-scrollbar overflow-y-auto max-h-[350px]">
                {inventory.inventory_by_brand?.map((item, idx) => (
                  <div key={idx} className="flex justify-between items-center text-sm border-b border-black/[0.03] pb-3">
                    <span className="text-[#111111] font-semibold">{item.brand}</span>
                    <span className="text-[#111111] font-bold">{item.stock_count?.toLocaleString()} units</span>
                  </div>
                ))}
              </div>
            </GlassCard>
          </div>
        </div>
      )}
    </div>
  );
}
