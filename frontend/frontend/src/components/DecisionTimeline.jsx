import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2 } from 'lucide-react';

export default function DecisionTimeline({ timeline = [] }) {
  if (!timeline || timeline.length === 0) return null;

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-3xl p-6 border border-black/5 shadow-[0_8px_30px_rgba(0,0,0,0.03)]"
    >
      <h3 className="text-sm font-semibold tracking-widest uppercase text-[#171717] mb-6">Decision Timeline</h3>
      
      <div className="space-y-6 relative before:absolute before:inset-0 before:ml-3 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-[#8B5CF6] before:via-[#8B5CF6]/50 before:to-transparent">
        {timeline.map((step, idx) => (
          <motion.div 
            key={idx}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.15 }}
            className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active"
          >
            <div className="flex items-center justify-center w-6 h-6 rounded-full border-4 border-white bg-[#8B5CF6] shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 z-10">
              <CheckCircle2 className="w-3 h-3 text-white" />
            </div>
            
            <div className="w-[calc(100%-2.5rem)] md:w-[calc(50%-1.5rem)] p-4 rounded-2xl bg-[#F8F7F5] border border-black/5 shadow-sm group-hover:shadow-md transition-shadow">
              <div className="flex items-center justify-between mb-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[#8B5CF6]">{step.stage || `T-0${timeline.length - idx}`}</span>
                <span className="text-[10px] font-medium text-[#6F6F73]">{step.time}</span>
              </div>
              <div className="text-sm font-semibold text-[#171717]">{step.label}</div>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
