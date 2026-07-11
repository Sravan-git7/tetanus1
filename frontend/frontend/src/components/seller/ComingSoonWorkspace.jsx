import React from 'react';
import { motion } from 'framer-motion';
import { Activity } from 'lucide-react';
import { GlassCard, GlowingOrb } from './DesignSystem';

export default function ComingSoonWorkspace({ title, message, icon: Icon }) {
  return (
    <div className="space-y-8 mt-2 pb-24 h-full flex flex-col">
      <div className="space-y-6 flex-none h-[200px] flex flex-col justify-center relative z-10">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          {title}
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          Live Backend Integration
        </p>
      </div>

      <GlassCard className="flex-1 w-full min-h-[500px] relative overflow-hidden flex items-center justify-center">
        
        <div className="absolute inset-0 z-0 flex items-center justify-center">
          <GlowingOrb />
        </div>

        <div className="relative z-10 flex flex-col items-center max-w-[600px] text-center">
          <div className="w-24 h-24 rounded-[32px] bg-white border border-black/5 shadow-[0_20px_60px_rgba(0,0,0,0.06)] mb-10 flex items-center justify-center relative">
            <div className="absolute inset-0 bg-[#8B5CF6]/5 rounded-[32px] animate-pulse" />
            {Icon ? <Icon className="w-10 h-10 text-[#111111]" strokeWidth={1.5} /> : <Activity className="w-10 h-10 text-[#111111]" strokeWidth={1.5} />}
          </div>
          
          <h2 className="text-[28px] font-medium text-[#111111] mb-6 tracking-tight">
            Waiting for live stream...
          </h2>
          
          <p className="text-[15px] font-medium text-[#6B6B6B] leading-relaxed mb-12">
            {message}
          </p>

          <div className="flex items-center gap-3 bg-white/70 backdrop-blur-2xl px-6 py-3 rounded-full border border-black/5 shadow-[0_8px_30px_rgba(0,0,0,0.04)]">
            <div className="relative flex h-2 w-2">
              <span className="animate-pulse absolute inline-flex h-full w-full rounded-full bg-[#16C784] opacity-80 blur-[2px]"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-[#16C784]"></span>
            </div>
            <span className="text-[12px] font-bold uppercase tracking-widest text-[#111111]">Network Listening</span>
          </div>
        </div>
      </GlassCard>
    </div>
  );
}
