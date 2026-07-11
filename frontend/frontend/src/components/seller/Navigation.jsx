import React from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { 
  Home, FileText, ShoppingCart, Box, 
  Warehouse, Users, BarChart2, Network, 
  Layers, ChevronDown, Activity, LogOut, Package, Target
} from 'lucide-react';
import { resetDemoState } from '../../services/api';

const accentGreen = "#16C784";

export const menuItems = [
  { id: 'overview', icon: Home, label: 'Overview' },
  { id: 'products', icon: Package, label: 'Products' },
  { id: 'inventory', icon: Box, label: 'Inventory' },
  { id: 'missions', icon: Target, label: 'Missions' },
  { id: 'bundle-requests', icon: FileText, label: 'Bundle Requests' },
  { id: 'analytics', icon: BarChart2, label: 'Analytics' },
  { id: 'network', icon: Network, label: 'Network Graph' },
  { id: 'events', icon: Activity, label: 'Events' },
  { id: 'orders', icon: ShoppingCart, label: 'Orders' },
  { id: 'customers', icon: Users, label: 'Customers' },
  { id: 'warehouses', icon: Warehouse, label: 'Warehouses' },
];

export const Sidebar = ({ activePage, setActivePage }) => {
  return (
    <aside className="w-[240px] h-screen sticky top-0 left-0 p-6 flex flex-col z-30">
      <div className="flex-1 bg-white/80 backdrop-blur-[24px] rounded-[32px] shadow-[0_20px_60px_rgba(0,0,0,0.04)] border-[1px] border-[rgba(255,255,255,0.45)] flex flex-col overflow-hidden relative">
        <div className="pt-10 px-8 pb-6 flex items-center gap-3">
          <div className="w-10 h-10 bg-[#111111] rounded-[12px] flex items-center justify-center shadow-[0_8px_20px_rgba(0,0,0,0.15)]">
            <Layers className="w-5 h-5 text-white" />
          </div>
          <span className="font-semibold text-2xl tracking-tight text-[#111111]">CIN.</span>
        </div>

        <nav className="flex-1 px-5 pt-4 space-y-3">
          {menuItems.map((item) => {
            const isActive = activePage === item.id;
            return (
              <motion.div
                key={item.id}
                onClick={() => setActivePage(item.id)}
                whileHover={{ x: 4 }}
                className={`flex items-center gap-4 px-4 py-3.5 rounded-2xl cursor-pointer transition-all duration-300 ${
                  isActive 
                  ? 'bg-[#111111] shadow-[0_10px_30px_rgba(0,0,0,0.15)] text-white font-semibold' 
                  : 'text-[#6B6B6B] hover:text-[#111111] hover:bg-black/[0.04] font-medium'
                }`}
              >
                <item.icon className={`w-[18px] h-[18px] ${isActive ? 'text-white' : 'text-[#6B6B6B]'}`} strokeWidth={isActive ? 2.5 : 2} />
                <span className="text-[14px]">{item.label}</span>
              </motion.div>
            );
          })}
        </nav>

        <div className="p-8 border-t border-black/[0.03] bg-gradient-to-b from-transparent to-black/[0.01]">
          <div className="mb-10">
            <div className="text-[9px] font-bold uppercase tracking-widest text-[#6B6B6B] mb-4">System Health</div>
            <div className="flex items-center gap-3">
              <div className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75" style={{ backgroundColor: accentGreen }}></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5" style={{ backgroundColor: accentGreen }}></span>
              </div>
              <span className="text-[12px] font-semibold text-[#111111]">All Systems Operational</span>
            </div>
            <div className="flex gap-1.5 mt-4 h-5 items-end">
              {[...Array(16)].map((_, i) => (
                <motion.div 
                  key={i} 
                  className="w-1 bg-[#111111]/10 rounded-full" 
                  animate={{ height: ['20%', '80%', '40%', '100%', '30%'][i % 5] }}
                  transition={{ duration: 1.5 + (i * 0.1), repeat: Infinity, repeatType: 'reverse' }}
                />
              ))}
            </div>
          </div>
          
          <div className="flex items-center justify-between cursor-pointer group">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-[#111111] text-white flex items-center justify-center font-bold text-sm shadow-[0_8px_20px_rgba(0,0,0,0.15)]">
                S
              </div>
              <div className="flex flex-col">
                <span className="text-[13px] font-semibold text-[#111111]">Seller Account</span>
                <span className="text-[10px] text-[#6B6B6B]">seller@cin.com</span>
              </div>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-[#6B6B6B] group-hover:text-[#111111] transition-colors" />
          </div>
        </div>
      </div>
    </aside>
  );
};

export const TopNav = ({ title = "Seller" }) => {
  const navigate = useNavigate();
  return (
    <header className="w-full pt-4 pb-2 flex items-center justify-between px-2 z-20 relative">
      <div className="flex items-center gap-3 bg-white px-5 py-2.5 rounded-full border border-[rgba(255,255,255,0.45)] shadow-[0_10px_30px_rgba(0,0,0,0.04)]">
        <div className="w-2.5 h-2.5 rounded-full shadow-[0_0_10px_rgba(22,199,132,0.5)]" style={{ backgroundColor: accentGreen }} />
        <span className="text-[11px] font-bold uppercase tracking-widest text-[#111111]">Live Network</span>
      </div>
      <div className="flex items-center gap-8">
        <div className="flex items-center gap-2">
          <span className="text-[13px] font-medium text-[#6B6B6B]">Active Mode:</span>
          <span className="text-[13px] font-bold text-[#111111]">{title}</span>
        </div>
        <div className="h-4 w-px bg-black/10" />
        <button onClick={() => { resetDemoState(); window.location.reload(); }} className="text-[13px] font-medium text-[#6B6B6B] hover:text-[#111111] transition-colors flex items-center gap-2">
          <Activity className="w-4 h-4" /> Reset Demo
        </button>
        <button onClick={() => { localStorage.clear(); navigate('/login'); }} className="bg-[#111111] text-white px-6 py-2.5 rounded-full text-[13px] font-semibold hover:bg-black hover:scale-105 active:scale-95 transition-all flex items-center gap-2 shadow-[0_10px_30px_rgba(0,0,0,0.15)]">
          <LogOut className="w-4 h-4" /> Sign Out
        </button>
      </div>
    </header>
  );
};
