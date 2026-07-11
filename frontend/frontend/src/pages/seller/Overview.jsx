import React, { useState, useEffect } from 'react';
import { fetchSellerDashboard, fetchSellerEvents } from '../../services/sellerApi';
import { motion, AnimatePresence } from 'framer-motion';
import { AreaChart, Area, ResponsiveContainer, Tooltip as RechartsTooltip } from 'recharts';
import { 
  ArrowUpRight, Users, Target, Package, 
  Warehouse, Truck, Activity, Box,
  Cpu, Network, CheckCircle2, CircleDashed, ChevronDown,
  AlertTriangle, DollarSign
} from 'lucide-react';
import { GlassCard, AnimatedNumber, GlowingOrb, SectionHeader, springTransition } from '../../components/seller/DesignSystem';

const accentPurple = "#8B5CF6";
const accentGreen = "#16C784";

const MinimalTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-[rgba(255,255,255,0.85)] backdrop-blur-[24px] border border-white p-5 rounded-2xl shadow-[0_20px_60px_rgba(0,0,0,0.08)]">
        <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-[#6B6B6B] mb-2">{label}</p>
        <p className="text-xl font-semibold text-[#111111]">₹{payload[0].value.toLocaleString()}</p>
      </div>
    );
  }
  return null;
};

const getEventStyle = (type) => {
  switch (type) {
    case 'PRICE_DROP':
      return { title: 'Price Drop', color: '#8B5CF6', icon: DollarSign };
    case 'LOW_STOCK':
      return { title: 'Low Stock', color: '#FFB900', icon: AlertTriangle };
    case 'OUT_OF_STOCK':
      return { title: 'Out of Stock', color: '#EA3943', icon: Package };
    default:
      return { title: (type || 'Event').replace(/_/g, ' '), color: '#111111', icon: Activity };
  }
};

export default function Overview() {
  const [stats, setStats] = useState(null);
  const [events, setEvents] = useState([]);
  const [salesData, setSalesData] = useState([]);
  const [reactionStage, setReactionStage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [eventsLoading, setEventsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await fetchSellerDashboard();
        const total = (data.inventory_health?.in_stock || 0) + (data.inventory_health?.low_stock || 0) + (data.inventory_health?.out_of_stock || 0);
        const health = total > 0 ? Math.round((data.inventory_health.in_stock / total) * 100) : 0;
        const qualityScore = data.average_quality_score ? Math.round(data.average_quality_score * 10) : 0;
        
        setStats({
          totalProducts: data.total_products || 0,
          totalCategories: data.total_categories || 0,
          totalBrands: data.total_brands || 0,
          totalMissions: data.total_missions || 0,
          graphNodes: data.graph_nodes || 0,
          graphRelationships: data.graph_relationships || 0,
          averageRating: data.average_rating || 0,
          averageQualityScore: data.average_quality_score || 0,
          qualityPercent: qualityScore,
          inventoryHealth: health,
          topCategories: data.top_categories || [],
          topBrands: data.top_brands || [],
          inStock: data.inventory_health?.in_stock || 0,
          lowStock: data.inventory_health?.low_stock || 0,
          outOfStock: data.inventory_health?.out_of_stock || 0,
        });

        setSalesData([
          { name: '12 AM', value: 0 }, { name: '4 AM', value: 0 }, 
          { name: '8 AM', value: 0 }, { name: '12 PM', value: 0 }, 
          { name: '4 PM', value: 0 }, { name: '8 PM', value: 0 }
        ]);
      } catch (e) {
        console.error("Dashboard load failed:", e);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  useEffect(() => {
    const fetchEventsData = async () => {
      try {
        setEventsLoading(true);
        const data = await fetchSellerEvents();
        setEvents((data || []).slice(0, 3));
      } catch (e) {
        console.error("Events load failed:", e);
      } finally {
        setEventsLoading(false);
      }
    };
    fetchEventsData();
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      setReactionStage(prev => (prev >= 5 ? 0 : prev + 1));
    }, 4500);
    return () => clearInterval(interval);
  }, []);

  if (loading || !stats) {
    return (
      <div className="space-y-8 mt-12 animate-pulse">
        <section className="h-[340px] flex items-center justify-between">
          <div className="space-y-6 flex-1">
            <div className="h-6 w-32 bg-[#E5E5E5] rounded-full"></div>
            <div className="h-24 w-2/3 bg-[#E5E5E5] rounded-[32px]"></div>
            <div className="h-8 w-1/2 bg-[#E5E5E5] rounded-full"></div>
          </div>
        </section>
        <section className="grid grid-cols-1 md:grid-cols-12 gap-8 mt-12">
          <div className="col-span-1 md:col-span-8 grid gap-6" style={{ gridTemplateColumns: '11fr 15fr 12fr 12fr' }}>
            <div className="h-[130px] bg-[#E5E5E5] rounded-[28px]"></div>
            <div className="h-[130px] bg-[#E5E5E5] rounded-[28px]"></div>
            <div className="h-[130px] bg-[#E5E5E5] rounded-[28px]"></div>
            <div className="h-[130px] bg-[#E5E5E5] rounded-[28px]"></div>
          </div>
          <div className="col-span-1 md:col-span-4 h-[130px] bg-[#E5E5E5] rounded-[28px]"></div>
        </section>
      </div>
    );
  }

  return (
    <>
      {/* HERO SECTION */}
      <section className="flex items-center justify-between relative z-10 mt-2 h-[340px]">
        <div className="space-y-6 flex-1">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-[10px] bg-[#111111] flex items-center justify-center shadow-[0_8px_20px_rgba(0,0,0,0.15)]">
              <Package className="w-4 h-4 text-white" />
            </div>
            <span className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Commerce Intelligence Network</span>
          </div>
          <h1 className="text-[110px] font-medium tracking-tight leading-[0.9] text-[#111111]">
            {stats.totalProducts > 0 ? "CIN Active" : "System Ready"}
          </h1>
          <p className="text-[24px] font-medium text-[#6B6B6B] tracking-tight">
            AI-Powered Commerce Intelligence Network
          </p>
        </div>
        <div className="hidden lg:flex justify-end items-center absolute right-[-40px] top-1/2 -translate-y-1/2 pointer-events-none">
          <GlowingOrb />
        </div>
      </section>

      {/* KPI ROW — All from backend */}
      <section className="grid grid-cols-1 md:grid-cols-12 gap-8 mt-12 z-10 relative">
        <div className="col-span-1 md:col-span-8 grid gap-6" style={{ gridTemplateColumns: '11fr 15fr 12fr 12fr' }}>
          
          <GlassCard className="flex flex-col justify-between h-[130px] px-5 py-6">
            <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Total Products</div>
            <div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-black/[0.04] flex items-center justify-center shrink-0"><Package className="w-5 h-5 text-[#111111]" /></div>
                <span className="text-[40px] leading-none font-medium tracking-tight whitespace-nowrap"><AnimatedNumber value={stats.totalProducts} /></span>
              </div>
            </div>
          </GlassCard>

          <GlassCard className="flex flex-col justify-between h-[130px] px-5 py-6" delay={0.1}>
            <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Total Missions</div>
            <div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-black/[0.04] flex items-center justify-center shrink-0"><Target className="w-5 h-5 text-[#111111]" /></div>
                <span className="text-[40px] leading-none font-medium tracking-tight whitespace-nowrap"><AnimatedNumber value={stats.totalMissions} /></span>
              </div>
            </div>
          </GlassCard>

          <GlassCard className="flex flex-col justify-between h-[130px] px-5 py-6" delay={0.2}>
            <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Quality Score</div>
            <div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-black/[0.04] flex items-center justify-center shrink-0"><Activity className="w-5 h-5 text-[#111111]" /></div>
                <span className="text-[40px] leading-none font-medium tracking-tight whitespace-nowrap"><AnimatedNumber value={stats.qualityPercent} />%</span>
              </div>
            </div>
          </GlassCard>

          <GlassCard className="flex flex-col justify-between h-[130px] px-5 py-6" delay={0.3}>
            <div className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">Inventory Health</div>
            <div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-[12px] bg-black/[0.04] flex items-center justify-center shrink-0"><Box className="w-5 h-5 text-[#111111]" /></div>
                <span className="text-[40px] leading-none font-medium tracking-tight whitespace-nowrap"><AnimatedNumber value={stats.inventoryHealth} />%</span>
              </div>
            </div>
          </GlassCard>

        </div>

        {/* CTA Card */}
        <div className="col-span-1 md:col-span-4 relative h-[130px]">
          <motion.div whileHover={{ y: -6, scale: 1.01, boxShadow: '0 25px 80px rgba(0,0,0,0.3)' }} transition={springTransition} className="group w-full h-full bg-[#111111] rounded-[28px] shadow-[0_25px_80px_rgba(0,0,0,0.2)] overflow-hidden relative p-6 flex justify-between items-center cursor-pointer border border-[#333]">
            <div className="absolute inset-0 opacity-40 pointer-events-none">
              <svg viewBox="0 0 500 200" preserveAspectRatio="none" className="w-full h-full">
                <path d="M0,100 C150,200 250,0 500,100" fill="none" stroke="white" strokeWidth="0.5" className="animate-pulse" />
                <path d="M0,120 C180,240 300,-40 500,120" fill="none" stroke="white" strokeWidth="0.3" />
                <path d="M0,80 C120,-20 280,220 500,80" fill="none" stroke="white" strokeWidth="0.2" />
              </svg>
            </div>
            
            <div className="relative z-10 space-y-2">
              <div className="text-[10px] font-bold uppercase tracking-widest text-white/50">Generate AI Bundle</div>
              <h3 className="text-[20px] font-medium text-white tracking-tight leading-tight whitespace-nowrap">Create Intelligent<br/>Product Bundles</h3>
            </div>

            <div className="relative z-10 w-12 h-12 bg-white rounded-full flex items-center justify-center text-[#111111] shadow-[0_15px_40px_rgba(0,0,0,0.5)] shrink-0 group-hover:scale-110 transition-transform duration-500 ease-[cubic-bezier(0.16,1,0.3,1)]">
              <ArrowUpRight className="w-5 h-5 group-hover:translate-x-1 group-hover:-translate-y-1 transition-transform duration-500" />
            </div>
          </motion.div>
        </div>
      </section>

      {/* COMMERCE NETWORK ROW */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-8 mt-12">
        <GlassCard className="col-span-2 p-10 h-[420px] flex flex-col justify-between">
          <SectionHeader title="Commerce Network" icon={Network} badge={{ text: 'Network Active', color: accentGreen }} />

          <div className="w-full relative flex-1 flex items-center">
            <div className="absolute top-1/2 left-12 right-12 h-[1.5px] bg-[#E5E5E5] -translate-y-1/2 z-0" />
            <svg className="absolute inset-0 w-full h-full z-0 overflow-visible pointer-events-none">
              <motion.circle r="4" fill={accentPurple} initial={{ cx: "0%", cy: "50%" }} animate={{ cx: "100%", cy: "50%" }} transition={{ duration: 4.5, repeat: Infinity, ease: "linear" }} />
              <motion.circle r="2.5" fill="#111111" initial={{ cx: "-15%", cy: "50%" }} animate={{ cx: "115%", cy: "50%" }} transition={{ duration: 5, repeat: Infinity, ease: "linear" }} />
            </svg>

            <div className="w-full flex justify-between items-center z-10 px-8">
              {[
                { label: 'Customer', icon: Users, stat: '0', active: reactionStage >= 0 },
                { label: 'Mission', icon: Target, stat: String(stats.totalMissions || 0), active: reactionStage >= 1 },
                { label: 'Bundle', icon: Package, stat: String(stats.totalProducts || 0), active: reactionStage >= 2, highlight: true },
                { label: 'Warehouse', icon: Warehouse, stat: '0', active: reactionStage >= 3 },
                { label: 'Delivery', icon: Truck, stat: 'Live', active: reactionStage >= 4 },
              ].map((node, i) => (
                <div key={i} className="flex flex-col items-center gap-6 w-28 relative">
                  {node.highlight && (
                    <div className="absolute top-0 w-24 h-24 rounded-full opacity-[0.25] blur-[24px]" style={{ backgroundColor: accentPurple }} />
                  )}
                  <motion.div 
                    animate={node.active ? { scale: [1, 1.05, 1] } : {}}
                    transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                    className={`w-24 h-24 rounded-[28px] flex items-center justify-center relative bg-white border-[1px] ${
                      node.highlight 
                        ? 'border-[#E0D4FF] shadow-[0_25px_50px_rgba(139,92,246,0.18)]' 
                        : 'border-[rgba(0,0,0,0.05)] shadow-[0_20px_40px_rgba(0,0,0,0.04)]'
                    } ${node.active ? 'text-[#111111]' : 'text-[#6B6B6B] opacity-50'}`}
                  >
                    <node.icon className="w-8 h-8" strokeWidth={2.5} />
                  </motion.div>
                  <div className="text-center space-y-1.5 mt-2">
                    <div className={`text-[13px] font-bold ${node.active ? 'text-[#111111]' : 'text-[#6B6B6B]'}`}>{node.label}</div>
                    <div className="text-[14px] font-medium text-[#6B6B6B]">{node.stat}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </GlassCard>

        {/* AI Reasoning Engine Panel */}
        <div className="col-span-1 bg-[#111111] rounded-[28px] p-10 shadow-[0_25px_80px_rgba(0,0,0,0.2)] border border-[#333] flex flex-col relative overflow-hidden text-white font-mono h-[420px]">
          <div className="flex justify-between items-center mb-10 font-sans">
            <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-white/50">
              <Cpu className="w-4 h-4" /> AI Reasoning Engine
            </div>
            <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-[#8B5CF6]">
              Active <span className="w-1.5 h-1.5 rounded-full bg-[#8B5CF6] animate-pulse" />
            </div>
          </div>

          <div className="flex-1 space-y-8 text-[15px] text-white/80 leading-relaxed tracking-tight mt-4">
            {[
              { text: "Detecting demand spike...", stage: 1 },
              { text: "Cross-referencing mission graph...", stage: 2 },
              { text: "Checking inventory levels...", stage: 3 },
              { text: "Selecting optimal warehouse...", stage: 4 },
              { text: "Calculating best bundle...", stage: 5 }
            ].map((item, i) => {
              const isDone = reactionStage >= item.stage;
              const isCurrent = reactionStage === item.stage - 1;
              const isPending = reactionStage < item.stage - 1;

              return (
                <div key={i} className={`flex justify-between items-center transition-opacity duration-500 ${isPending ? 'opacity-30' : 'opacity-100'}`}>
                  <div className="flex items-center gap-4">
                    {isDone ? (
                      <CheckCircle2 className="w-5 h-5 text-[#16C784]" strokeWidth={3} />
                    ) : isCurrent ? (
                      <CircleDashed className="w-5 h-5 text-[#8B5CF6] animate-spin" strokeWidth={3} />
                    ) : (
                      <div className="w-5 h-5 rounded-full border-[1.5px] border-white/20" />
                    )}
                    <span>{item.text}</span>
                  </div>
                  <span className={`text-[11px] uppercase tracking-widest ${isDone ? 'text-[#16C784]' : isCurrent ? 'text-white' : 'text-white/30'}`}>
                    {isDone ? 'Completed' : isCurrent ? 'Processing' : 'Queued'}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* BOTTOM INTELLIGENCE ROW */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-8 relative z-10">
        
        {/* Graph & Catalog Summary */}
        <GlassCard className="col-span-1 p-10 h-[350px] flex flex-col">
          <h2 className="text-[11px] font-bold uppercase tracking-widest text-[#6B6B6B] mb-8 relative z-10">Graph & Catalog Summary</h2>
          <div className="flex-1 space-y-5">
            {[
              { label: 'Total Products', value: stats.totalProducts.toLocaleString(), color: '#111111' },
              { label: 'Categories', value: stats.totalCategories.toLocaleString(), color: '#8B5CF6' },
              { label: 'Brands', value: stats.totalBrands.toLocaleString(), color: '#16C784' },
              { label: 'Graph Nodes', value: stats.graphNodes.toLocaleString(), color: '#FFB900' },
              { label: 'Graph Relationships', value: stats.graphRelationships.toLocaleString(), color: '#EA3943' },
              { label: 'Avg Rating', value: stats.averageRating ? stats.averageRating.toFixed(2) : '—', color: '#111111' },
            ].map((item, idx) => (
              <div key={idx} className="flex justify-between items-center border-b border-black/[0.03] pb-2">
                <span className="text-[13px] font-semibold text-[#6B6B6B]">{item.label}</span>
                <span className="text-[15px] font-bold" style={{ color: item.color }}>{item.value}</span>
              </div>
            ))}
          </div>
        </GlassCard>

        {/* Top Categories */}
        <GlassCard className="col-span-1 p-10 h-[350px] flex flex-col">
          <h2 className="text-[11px] font-bold uppercase tracking-widest text-[#6B6B6B] mb-8 relative z-10">Top Categories</h2>
          <div className="flex-1 space-y-4">
            {stats.topCategories.length === 0 ? (
              <p className="text-[13px] text-[#6B6B6B] font-medium">No category data available yet.</p>
            ) : (
              stats.topCategories.map((cat, idx) => (
                <div key={idx} className="flex justify-between items-center border-b border-black/[0.03] pb-2">
                  <span className="text-[14px] font-semibold text-[#111111] truncate max-w-[180px]">{cat.category}</span>
                  <span className="text-[13px] font-bold text-[#8B5CF6]">{cat.product_count} products</span>
                </div>
              ))
            )}
          </div>
        </GlassCard>

        {/* Live System Events — Real from backend */}
        <GlassCard className="col-span-1 p-10 h-[350px] flex flex-col">
          <SectionHeader title="Live System Events" icon={Activity} badge={{ text: 'Live', color: accentGreen }} />
          
          <div className="space-y-5 flex-1 mt-2">
            {eventsLoading ? (
              <div className="flex items-center justify-center py-10">
                <div className="w-6 h-6 border-2 border-black border-t-transparent rounded-full animate-spin" />
              </div>
            ) : events.length === 0 ? (
              <div className="flex flex-col items-center justify-center flex-1 py-6 text-center">
                <Activity className="w-8 h-8 text-[#6B6B6B]/40 mb-3" strokeWidth={1.5} />
                <p className="text-[13px] font-medium text-[#6B6B6B]">No system events yet.</p>
                <p className="text-[11px] text-[#6B6B6B]/60 mt-1">This section automatically updates once live data becomes available.</p>
              </div>
            ) : (
              <AnimatePresence mode="popLayout">
                {events.map((ev, idx) => {
                  const cfg = getEventStyle(ev.event_type);
                  const Icon = cfg.icon;
                  return (
                    <motion.div
                      key={ev.event_id || idx}
                      initial={{ opacity: 0, y: 20, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.9 }}
                      transition={{ type: "spring", stiffness: 400, damping: 30 }}
                      className="flex items-center justify-between"
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-[12px] bg-[#111111] flex items-center justify-center text-white shadow-[0_8px_16px_rgba(0,0,0,0.15)] shrink-0">
                          <Icon className="w-5 h-5" strokeWidth={2} />
                        </div>
                        <div className="flex flex-col gap-0.5">
                          <span className="text-[14px] font-semibold text-[#111111] tracking-tight">{cfg.title}</span>
                          <span className="text-[12px] text-[#6B6B6B] font-medium truncate max-w-[140px]">{ev.product_name}</span>
                        </div>
                      </div>
                      <span className="text-[11px] font-medium text-[#6B6B6B] shrink-0">
                        {new Date(ev.triggered_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </motion.div>
                  );
                })}
              </AnimatePresence>
            )}
          </div>
        </GlassCard>

      </section>
    </>
  );
}
