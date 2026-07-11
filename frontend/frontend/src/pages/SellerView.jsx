import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Sidebar, TopNav, menuItems } from '../components/seller/Navigation';

// Page imports
import Overview from './seller/Overview';
import Products from './seller/Products';
import Inventory from './seller/Inventory';
import Missions from './seller/Missions';
import BundleRequests from './seller/BundleRequests';
import Orders from './seller/Orders';
import Warehouses from './seller/Warehouses';
import Customers from './seller/Customers';
import Analytics from './seller/Analytics';
import NetworkGraph from './seller/NetworkGraph';
import Events from './seller/Events';

export default function SellerView() {
  const [activePage, setActivePage] = useState('overview');
  const [bgOffset, setBgOffset] = useState(0);

  useEffect(() => {
    let animationFrameId;
    const animate = () => {
      setBgOffset(prev => (prev - 0.15) % 2000); 
      animationFrameId = requestAnimationFrame(animate);
    };
    animate();
    return () => cancelAnimationFrame(animationFrameId);
  }, []);

  const activeLabel = menuItems.find(m => m.id === activePage)?.label || 'Overview';

  return (
    <div className="min-h-screen bg-[#F7F7F5] flex overflow-hidden font-sans text-[#111111] selection:bg-[#111111] selection:text-white relative">
      
      {/* Ambient Lighting & Grain Overlay */}
      <div className="absolute top-[-10%] left-[20%] w-[1000px] h-[1000px] bg-white rounded-full blur-[180px] pointer-events-none opacity-[0.8] z-0" />
      <div className="absolute top-[30%] right-[10%] w-[800px] h-[800px] bg-white rounded-full blur-[180px] pointer-events-none opacity-[0.6] z-0" />
      <div className="fixed inset-0 z-0 pointer-events-none opacity-[0.03] mix-blend-overlay" style={{ backgroundImage: 'url("data:image/svg+xml,%3Csvg viewBox=%220 0 200 200%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cfilter id=%22noiseFilter%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%220.65%22 numOctaves=%223%22 stitchTiles=%22stitch%22/%3E%3C/filter%3E%3Crect width=%22100%25%22 height=%22100%25%22 filter=%22url(%23noiseFilter)%22/%3E%3C/svg%3E")' }} />

      <div className="fixed inset-0 pointer-events-none z-0 flex items-center opacity-[0.02] select-none whitespace-nowrap">
        <motion.div 
          style={{ x: bgOffset }}
          className="text-[320px] font-bold tracking-tighter leading-none text-[#111111]"
        >
          NETWORK INTELLIGENCE SYSTEM GRAPH MISSION
        </motion.div>
      </div>

      <Sidebar activePage={activePage} setActivePage={setActivePage} />

      <main className="flex-1 flex flex-col relative z-10 h-screen overflow-y-auto custom-scrollbar">
        <div className="max-w-[1700px] w-full mx-auto px-12 pb-32">
          
          <TopNav title={`Seller / ${activeLabel}`} />

          <AnimatePresence mode="wait">
            <motion.div
              key={activePage}
              initial={{ opacity: 0, y: 10, filter: 'blur(8px)' }}
              animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
              exit={{ opacity: 0, y: -10, filter: 'blur(8px)' }}
              transition={{ type: "spring", stiffness: 350, damping: 30 }}
            >
              {activePage === 'overview' && <Overview />}
              {activePage === 'products' && <Products />}
              {activePage === 'inventory' && <Inventory />}
              {activePage === 'missions' && <Missions />}
              {activePage === 'bundle-requests' && <BundleRequests />}
              {activePage === 'orders' && <Orders />}
              {activePage === 'warehouses' && <Warehouses />}
              {activePage === 'customers' && <Customers />}
              {activePage === 'analytics' && <Analytics />}
              {activePage === 'network' && <NetworkGraph />}
              {activePage === 'events' && <Events />}
            </motion.div>
          </AnimatePresence>

        </div>
      </main>
    </div>
  );
}
