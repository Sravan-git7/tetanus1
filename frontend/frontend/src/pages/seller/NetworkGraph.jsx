import React, { useState, useEffect } from 'react';
import { GlassCard } from '../../components/seller/DesignSystem';
import { motion } from 'framer-motion';
import { Activity, Cpu } from 'lucide-react';
import { fetchSellerNetwork } from '../../services/sellerApi';

export default function NetworkGraph() {
  const [networkData, setNetworkData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [neo4jError, setNeo4jError] = useState(false);

  useEffect(() => {
    const getNetwork = async () => {
      try {
        setLoading(true);
        setNeo4jError(false);
        const data = await fetchSellerNetwork();
        // If node_count is 0, Neo4j returned but may be empty or disconnected
        if (!data || data.node_count === 0) {
          setNeo4jError(true);
        } else {
          setNetworkData(data);
        }
      } catch (err) {
        console.error('Network graph load failed:', err);
        setNeo4jError(true);
      } finally {
        setLoading(false);
      }
    };
    getNetwork();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 mt-2 pb-24 h-full flex flex-col animate-pulse">
        <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center">
          <div className="h-16 w-1/3 bg-[#E5E5E5] rounded-3xl"></div>
          <div className="h-6 w-1/2 bg-[#E5E5E5] rounded-full"></div>
        </div>
        <div className="h-[600px] bg-black rounded-[28px]"></div>
      </div>
    );
  }

  const hasData = networkData && networkData.node_count > 0;
  const isNeo4jDown = neo4jError || !hasData;

  return (
    <div className="space-y-8 mt-2 pb-24 h-full flex flex-col">
      <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center relative z-10">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Global Network
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          Live visualization of the Commerce Intelligence Network.
        </p>
      </div>

      <GlassCard className="flex-1 w-full min-h-[600px] relative overflow-hidden bg-black flex items-center justify-center border-[#333]">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-[#8B5CF6]/20 via-black to-black opacity-60"></div>
        
        {/* Animated Grid */}
        <div className="absolute inset-0" style={{ backgroundImage: 'linear-gradient(to right, #333 1px, transparent 1px), linear-gradient(to bottom, #333 1px, transparent 1px)', backgroundSize: '100px 100px', opacity: 0.2 }}></div>

        {/* Floating Nodes */}
        <div className="relative w-full h-full">
          {[...Array(25)].map((_, i) => (
            <motion.div
              key={i}
              className="absolute rounded-full"
              style={{
                width: Math.random() * 8 + 4,
                height: Math.random() * 8 + 4,
                backgroundColor: i % 3 === 0 ? '#16C784' : '#8B5CF6',
                boxShadow: `0 0 20px ${i % 3 === 0 ? '#16C784' : '#8B5CF6'}`
              }}
              initial={{ x: `${Math.random() * 100}%`, y: `${Math.random() * 100}%`, opacity: 0.3 }}
              animate={{
                x: `${Math.random() * 100}%`,
                y: `${Math.random() * 100}%`,
                opacity: [0.3, 1, 0.3]
              }}
              transition={{ duration: 15 + Math.random() * 20, repeat: Infinity, ease: "linear" }}
            />
          ))}
          
          <motion.div 
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ duration: 1 }}
            className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-48 h-48 bg-[#8B5CF6]/10 rounded-full flex items-center justify-center border border-[#8B5CF6]/30 backdrop-blur-md"
          >
            <div className="w-16 h-16 bg-[#8B5CF6] rounded-full shadow-[0_0_50px_rgba(139,92,246,0.8)] flex items-center justify-center text-white font-bold text-xl">CIN</div>
          </motion.div>
        </div>

        {/* Real Network Info Overlay */}
        {hasData && (
          <div className="absolute top-10 left-10 bg-black/70 border border-white/10 p-6 rounded-2xl text-white font-mono text-xs space-y-3 backdrop-blur-md max-w-[320px]">
            <div className="flex items-center gap-2 text-[#8B5CF6] font-bold uppercase tracking-wider mb-2">
              <Cpu className="w-4 h-4" /> Graph Statistics
            </div>
            <div className="flex justify-between"><span>Total Nodes:</span><span className="font-bold text-white">{networkData.node_count}</span></div>
            <div className="flex justify-between"><span>Relationships:</span><span className="font-bold text-white">{networkData.relationship_count}</span></div>
            <div className="border-t border-white/10 my-2 pt-2"></div>
            <div className="flex justify-between"><span>Products:</span><span>{networkData.products_count}</span></div>
            <div className="flex justify-between"><span>Missions:</span><span>{networkData.missions_count}</span></div>
            <div className="flex justify-between"><span>Brands:</span><span>{networkData.brands_count}</span></div>
            <div className="flex justify-between"><span>Categories:</span><span>{networkData.categories_count}</span></div>
          </div>
        )}

        {/* Neo4j status overlay when unavailable */}
        {isNeo4jDown && (
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-black/60 backdrop-blur-xl border border-white/10 px-10 py-8 rounded-3xl text-white text-center max-w-sm">
            <Cpu className="w-8 h-8 text-[#8B5CF6] mx-auto mb-4 animate-pulse" />
            <h3 className="text-[18px] font-bold mb-2 tracking-tight">Waiting for Neo4j connection</h3>
            <p className="text-[13px] text-white/60 leading-relaxed">The graph database is not reachable. The visualization will appear automatically once Neo4j comes online.</p>
          </div>
        )}

        <div className="absolute bottom-10 left-1/2 -translate-x-1/2 bg-white/10 backdrop-blur-xl border border-white/20 px-8 py-4 rounded-full text-white text-sm font-medium tracking-widest uppercase flex items-center gap-2">
          <Activity className={`w-4 h-4 ${isNeo4jDown ? 'text-[#EA3943]' : 'animate-pulse'}`} />
          {hasData ? `Connected to Neo4j · ${networkData.node_count} nodes · ${networkData.relationship_count} relationships` : "Waiting for Neo4j connection..."}
        </div>
      </GlassCard>
    </div>
  );
}
