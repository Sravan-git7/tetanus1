import React, { useState, useEffect } from 'react';
import { GlassCard, SectionHeader } from '../../components/seller/DesignSystem';
import { BarChart2, PieChart as PieIcon, LineChart as LineIcon, Activity, Star, Award, Layers } from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, 
  Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line 
} from 'recharts';
import { fetchSellerAnalytics } from '../../services/sellerApi';

const PIE_COLORS = ['#8B5CF6', '#16C784', '#FFB900', '#EA3943', '#00BFFF', '#FF1493'];

export default function Analytics() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const getAnalytics = async () => {
      try {
        setLoading(true);
        setError(false);
        const data = await fetchSellerAnalytics();
        setAnalytics(data);
      } catch (err) {
        console.error('Analytics load failed:', err);
        setError(true);
      } finally {
        setLoading(false);
      }
    };
    getAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 mt-2 animate-pulse">
        <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center">
          <div className="h-16 w-1/3 bg-[#E5E5E5] rounded-3xl"></div>
          <div className="h-6 w-1/2 bg-[#E5E5E5] rounded-full"></div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="h-[350px] bg-[#E5E5E5] rounded-[28px]"></div>
          <div className="h-[350px] bg-[#E5E5E5] rounded-[28px]"></div>
        </div>
      </div>
    );
  }

  if (!analytics) {
    return (
      <div className="space-y-8 mt-2 pb-24">
        <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center">
          <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
            Analytics
          </h1>
          <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
            Macro-level performance of your commerce network.
          </p>
        </div>
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <BarChart2 className="w-10 h-10 text-[#6B6B6B]/30 mb-4" strokeWidth={1.5} />
          <p className="text-[18px] font-semibold text-[#111111] mb-2">Analytics data unavailable</p>
          <p className="text-[14px] font-medium text-[#6B6B6B]">This section automatically updates once live data becomes available.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Analytics
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          Macro-level performance of your commerce network.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* Chart 1: Products per Category */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Products Per Category" icon={Layers} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.products_per_category} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="category" tick={{ fontSize: 9, fontWeight: 600 }} interval={0} angle={-30} textAnchor="end" stroke="rgba(0,0,0,0.4)" />
                <YAxis tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" />
                <Tooltip contentStyle={{ background: 'rgba(255,255,255,0.9)', border: '1px solid rgba(0,0,0,0.05)', borderRadius: '12px' }} />
                <Bar dataKey="product_count" fill="#8B5CF6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Chart 2: Inventory Distribution */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Inventory Distribution" icon={PieIcon} />
          <div className="flex-1 w-full mt-4 flex items-center justify-center h-[280px]">
            <div className="w-[60%] h-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={analytics.inventory_distribution}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={90}
                    paddingAngle={3}
                    dataKey="total_stock"
                    nameKey="status"
                  >
                    {analytics.inventory_distribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `${value.toLocaleString()} units`} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="w-[40%] flex flex-col gap-2">
              {analytics.inventory_distribution.map((item, idx) => (
                <div key={idx} className="flex items-center gap-2 text-xs font-semibold">
                  <span className="w-3 h-3 rounded-full shrink-0" style={{ backgroundColor: PIE_COLORS[idx % PIE_COLORS.length] }}></span>
                  <span className="text-[#6B6B6B] truncate max-w-[120px]">{item.status}</span>
                  <span className="text-[#111111] ml-auto font-bold">{item.total_stock?.toLocaleString()}</span>
                </div>
              ))}
            </div>
          </div>
        </GlassCard>

        {/* Chart 3: Top Brands (Review volume) */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Top Brands by Review Volume" icon={Star} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.top_brands} margin={{ top: 10, right: 10, left: -10, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="brand" tick={{ fontSize: 10, fontWeight: 600 }} stroke="rgba(0,0,0,0.4)" />
                <YAxis tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11, fontWeight: 600 }} />
                <Bar dataKey="total_reviews" name="Total Reviews" fill="#16C784" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Chart 4: Top Categories (Average Price) */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Category Average Price" icon={Activity} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.top_categories} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="category" tick={{ fontSize: 9, fontWeight: 600 }} interval={0} angle={-30} textAnchor="end" stroke="rgba(0,0,0,0.4)" />
                <YAxis tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" formatter={(v) => `₹${v}`} />
                <Tooltip formatter={(v) => `₹${v.toLocaleString()}`} />
                <Bar dataKey="avg_price" name="Avg Price" fill="#FFB900" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Chart 5: Average Rating per Category */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Average Rating per Category" icon={Star} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.average_ratings} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="category" tick={{ fontSize: 9, fontWeight: 600 }} interval={0} angle={-30} textAnchor="end" stroke="rgba(0,0,0,0.4)" />
                <YAxis domain={[0, 5]} tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" />
                <Tooltip />
                <Bar dataKey="avg_rating" name="Rating" fill="#EA3943" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Chart 6: Average Quality Score per Category */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between">
          <SectionHeader title="Average Quality Score" icon={Award} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={analytics.average_quality} margin={{ top: 10, right: 20, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="category" tick={{ fontSize: 9, fontWeight: 600 }} interval={0} angle={-30} textAnchor="end" stroke="rgba(0,0,0,0.4)" />
                <YAxis domain={[0, 10]} tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" />
                <Tooltip />
                <Line type="monotone" dataKey="avg_quality" name="Quality Score" stroke="#8B5CF6" strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Chart 7: Missions Distribution */}
        <GlassCard className="p-8 h-[400px] flex flex-col justify-between md:col-span-2">
          <SectionHeader title="Missions Budget Estimates" icon={Layers} />
          <div className="flex-1 w-full mt-4 h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.mission_distribution} margin={{ top: 10, right: 10, left: 10, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.03)" />
                <XAxis dataKey="mission_name" tick={{ fontSize: 10, fontWeight: 600 }} stroke="rgba(0,0,0,0.4)" />
                <YAxis tick={{ fontSize: 10 }} stroke="rgba(0,0,0,0.4)" formatter={(v) => `₹${v}`} />
                <Tooltip formatter={(v) => `₹${v.toLocaleString()}`} />
                <Bar dataKey="avg_budget" name="Avg Budget Limit" fill="#8B5CF6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

      </div>
    </div>
  );
}
