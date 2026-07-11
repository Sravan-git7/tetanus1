import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Layers } from 'lucide-react';

export const springTransition = { type: "spring", stiffness: 400, damping: 30 };

export const glassClasses = "bg-white/70 backdrop-blur-3xl border border-white/60 shadow-[0_8px_30px_rgba(0,0,0,0.04)]";

export const GlassCard = ({ children, className = "", hover = true, delay = 0 }) => {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, ...springTransition }}
      whileHover={hover ? { y: -4, scale: 1.005, boxShadow: '0 20px 60px rgba(0,0,0,0.08)', borderColor: 'rgba(255,255,255,0.9)' } : {}}
      className={`${glassClasses} rounded-[28px] overflow-hidden relative transition-colors duration-500 ease-out ${className}`}
    >
      {children}
    </motion.div>
  );
};

export const AnimatedNumber = ({ value, prefix = "", suffix = "" }) => {
  const [displayValue, setDisplayValue] = useState(0);
  useEffect(() => {
    let startTime;
    const duration = 2000;
    const animate = (time) => {
      if (!startTime) startTime = time;
      const progress = Math.min((time - startTime) / duration, 1);
      const easeProgress = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
      setDisplayValue(value * easeProgress);
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [value]);
  return <span>{prefix}{Math.floor(displayValue).toLocaleString()}{suffix}</span>;
};

export const SectionHeader = ({ title, icon: Icon, badge }) => (
  <div className="flex justify-between items-center mb-10 z-10 relative">
    <div className="flex items-center gap-3 text-[11px] font-bold uppercase tracking-widest text-[#111111]">
      {Icon && <Icon className="w-5 h-5" />}
      {title}
    </div>
    {badge && (
      <div className="flex items-center gap-2 bg-white px-4 py-2.5 rounded-[12px] border border-black/5 shadow-sm">
        <div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: badge.color || '#16C784' }} />
        <span className="text-[10px] font-bold uppercase tracking-widest text-[#6B6B6B]">{badge.text}</span>
      </div>
    )}
  </div>
);

export const GlowingOrb = () => {
  const accentPurple = "#8B5CF6";
  return (
    <div className="relative w-[650px] h-[650px] flex items-center justify-center pointer-events-none">
      <motion.div 
        className="absolute w-[300px] h-[300px] rounded-full blur-[100px]"
        style={{ backgroundColor: accentPurple, opacity: 0.1 }}
        animate={{ scale: [1, 1.2, 1], opacity: [0.08, 0.15, 0.08] }}
        transition={{ duration: 8, repeat: Infinity, ease: "easeInOut" }}
      />
      <motion.div 
        className="absolute w-[400px] h-[400px] rounded-full blur-[120px]"
        style={{ backgroundColor: "#16C784", opacity: 0.05 }}
        animate={{ scale: [1.2, 1, 1.2], opacity: [0.05, 0.1, 0.05] }}
        transition={{ duration: 10, repeat: Infinity, ease: "easeInOut", delay: 1 }}
      />
      <div className="absolute w-12 h-12 bg-white rounded-full shadow-[0_0_80px_rgba(255,255,255,1)] z-10" />
      <div className="absolute w-6 h-6 bg-white rounded-full blur-[2px] z-20" />
      {[300, 480, 650].map((size, idx) => (
        <motion.div
          key={`ring-${idx}`}
          className="absolute rounded-full border border-black/[0.02]"
          style={{ width: size, height: size }}
          animate={{ rotate: 360, scale: [1, 1.01, 1] }}
          transition={{ 
            rotate: { duration: 40 + (idx * 20), repeat: Infinity, ease: "linear" },
            scale: { duration: 8 + idx, repeat: Infinity, ease: "easeInOut" }
          }}
        >
          <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 w-1.5 h-1.5 rounded-full bg-[#111111]/10 shadow-[0_0_10px_rgba(0,0,0,0.05)]" />
        </motion.div>
      ))}
    </div>
  );
};
