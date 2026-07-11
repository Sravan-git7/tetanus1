import React, { useState, useEffect } from 'react';
import { GlassCard, SectionHeader } from '../../components/seller/DesignSystem';
import { Activity, Package, DollarSign, Eye, AlertTriangle, Layers, Target } from 'lucide-react';
import { fetchSellerEvents } from '../../services/sellerApi';

export default function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const getEvents = async () => {
      try {
        setLoading(true);
        const data = await fetchSellerEvents();
        setEvents(data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    getEvents();
  }, []);

  const getEventStyle = (type) => {
    switch (type) {
      case 'PRICE_DROP':
        return {
          title: "Price Drop Alert",
          color: "#8B5CF6",
          bg: "bg-[#8B5CF6]/10",
          icon: DollarSign
        };
      case 'LOW_STOCK':
        return {
          title: "Low Stock Warning",
          color: "#FFB900",
          bg: "bg-[#FFB900]/10",
          icon: AlertTriangle
        };
      case 'OUT_OF_STOCK':
        return {
          title: "Stock Depleted",
          color: "#EA3943",
          bg: "bg-[#EA3943]/10",
          icon: Package
        };
      case 'TRENDING':
        return {
          title: "Trending Product",
          color: "#16C784",
          bg: "bg-[#16C784]/10",
          icon: Eye
        };
      case 'NEW_REVIEW':
        return {
          title: "New Review Received",
          color: "#00BFFF",
          bg: "bg-[#00BFFF]/10",
          icon: Layers
        };
      default:
        return {
          title: type.replace(/_/g, ' '),
          color: "#111111",
          bg: "bg-black/5",
          icon: Activity
        };
    }
  };

  const formatEventValue = (type, val) => {
    if (!val) return null;
    
    switch (type) {
      case 'PRICE_DROP':
        return (
          <div className="flex gap-4 text-xs font-semibold mt-1">
            <span className="text-[#6B6B6B] line-through">Old: ₹{val.old_price?.toLocaleString()}</span>
            <span className="text-[#16C784]">New: ₹{val.new_price?.toLocaleString()}</span>
          </div>
        );
      case 'LOW_STOCK':
        return (
          <div className="text-xs font-semibold text-[#FFB900] mt-1">
            Only {val.remaining} units remaining in inventory.
          </div>
        );
      case 'OUT_OF_STOCK':
        return (
          <div className="text-xs font-semibold text-[#EA3943] mt-1">
            Expected restock date: {val.expected_restock_date || 'TBD'}
          </div>
        );
      case 'TRENDING':
        return (
          <div className="text-xs font-semibold text-[#16C784] mt-1">
            {val.weekly_views?.toLocaleString()} views this week — trending product detected.
          </div>
        );
      case 'NEW_REVIEW':
        return (
          <div className="text-xs font-semibold text-[#00BFFF] mt-1">
            ★ {val.rating_given}/5 — "{val.review_snippet}"
          </div>
        );
      default:
        return <pre className="text-[10px] bg-black/5 p-2 rounded-lg mt-2 overflow-x-auto">{JSON.stringify(val, null, 2)}</pre>;
    }
  };

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          System Events
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          Real-time transactional and operational events feed.
        </p>
      </div>

      <GlassCard className="p-8 flex flex-col min-h-[500px]">
        <div className="flex justify-between items-center mb-10">
          <SectionHeader title="Recent Network Logs" icon={Activity} />
          <span className="text-xs font-bold uppercase tracking-wider text-[#6B6B6B] bg-black/5 px-4 py-1.5 rounded-full">{events.length} Recent Events</span>
        </div>

        {loading ? (
          <div className="flex-1 flex items-center justify-center py-20">
            <div className="w-8 h-8 border-4 border-black border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : events.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center py-20 text-center">
            <Activity className="w-10 h-10 text-[#6B6B6B]/30 mb-4" strokeWidth={1.5} />
            <p className="text-[18px] font-semibold text-[#111111] mb-2">No system events yet</p>
            <p className="text-[14px] font-medium text-[#6B6B6B]">This section automatically updates once live data becomes available.</p>
          </div>
        ) : (
          <div className="relative pl-8 space-y-8 max-w-4xl">
            {/* Timeline Line */}
            <div className="absolute left-[19px] top-4 bottom-4 w-[2px] bg-black/[0.05]" />

            {events.map((ev) => {
              const cfg = getEventStyle(ev.event_type);
              const Icon = cfg.icon;

              return (
                <div key={ev.event_id} className="relative flex gap-6 items-start">
                  {/* Icon Indicator */}
                  <div className={`absolute -left-[30px] w-[26px] h-[26px] rounded-full ${cfg.bg} flex items-center justify-center border-4 border-[#F7F7F5] z-10`}>
                    <Icon className="w-3.5 h-3.5" style={{ color: cfg.color }} strokeWidth={2.5} />
                  </div>

                  {/* Card Content */}
                  <div className="flex-1 bg-white/[0.6] backdrop-blur-[10px] border border-black/[0.03] p-5 rounded-2xl shadow-[0_10px_30px_rgba(0,0,0,0.02)] hover:shadow-[0_15px_35px_rgba(0,0,0,0.04)] transition-all duration-300">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h4 className="font-bold text-base text-[#111111] leading-tight">{cfg.title}</h4>
                        {ev.product_name && (
                          <span className="text-[12px] text-[#6B6B6B] font-semibold">{ev.product_name} <span className="text-[10px] text-black/40 font-normal">({ev.brand})</span></span>
                        )}
                      </div>
                      <span className="text-[11px] font-semibold text-[#6B6B6B]">{new Date(ev.triggered_at).toLocaleTimeString()}</span>
                    </div>

                    {formatEventValue(ev.event_type, ev.event_value)}

                    <div className="mt-4 pt-3 border-t border-black/[0.03] flex justify-between items-center text-[10px] font-bold tracking-wider text-black/30">
                      <span>EVENT ID: {ev.event_id}</span>
                      <span>{new Date(ev.triggered_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </GlassCard>
    </div>
  );
}
