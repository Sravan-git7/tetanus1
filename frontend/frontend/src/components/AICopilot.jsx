import React from 'react';
import { motion } from 'framer-motion';
import { BrainCircuit, Sparkles } from 'lucide-react';

export default function AICopilot({ reasoning, onSuggestionClick }) {
  const chips = ["Improve Quality", "Save Money", "Premium Version", "Eco Version", "Faster Delivery"];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-[#111111] rounded-3xl p-6 shadow-2xl relative overflow-hidden"
    >
      <div className="absolute top-0 left-0 w-32 h-32 bg-[#8B5CF6]/20 blur-3xl rounded-full" />
      <div className="absolute bottom-0 right-0 w-32 h-32 bg-[#D946EF]/20 blur-3xl rounded-full" />
      
      <div className="relative z-10 flex flex-col gap-6">
        <div className="flex items-center gap-2">
          <BrainCircuit className="w-5 h-5 text-[#8B5CF6]" />
          <h3 className="text-sm uppercase tracking-widest font-semibold text-white/80">Copilot Reasoning</h3>
        </div>
        
        <div className="text-white/90 font-medium leading-relaxed">
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1 }}
          >
            {reasoning || "I have analyzed your mission and built a tailored commerce plan."}
          </motion.p>
        </div>

        <div className="flex flex-wrap gap-2 mt-2">
          {chips.map((chip, idx) => (
            <motion.button
              key={idx}
              onClick={() => onSuggestionClick && onSuggestionClick(chip)}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="px-4 py-2 rounded-full border border-white/10 bg-white/5 hover:bg-white/10 text-xs font-semibold text-white/70 hover:text-white transition-colors flex items-center gap-1.5"
            >
              <Sparkles className="w-3 h-3 text-[#D946EF]" />
              {chip}
            </motion.button>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
