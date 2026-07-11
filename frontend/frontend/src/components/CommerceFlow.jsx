import React from 'react';
import { motion } from 'framer-motion';
import { User, Target, Package, Warehouse, Truck, Circle, Store, Brain } from 'lucide-react';

const ICON_MAP = {
  customer: User,
  user: User,
  mission: Target,
  intent: Target,
  bundle: Package,
  product: Package,
  warehouse: Warehouse,
  supplier: Store,
  delivery: Truck,
  fulfillment: Truck,
  ai: Brain,
  agent: Brain,
  default: Circle
};

export default function CommerceFlow({ active = false, network = null }) {
  const defaultSteps = [
    { id: 'customer', icon: User, label: 'Customer' },
    { id: 'mission', icon: Target, label: 'Mission' },
    { id: 'bundle', icon: Package, label: 'Bundle' },
    { id: 'warehouse', icon: Warehouse, label: 'Warehouse' },
    { id: 'delivery', icon: Truck, label: 'Delivery' }
  ];

  let steps = defaultSteps;

  if (network && Array.isArray(network.nodes) && network.nodes.length > 0) {
    steps = network.nodes.map(node => {
      const typeStr = (node.type || node.id || "").toLowerCase();
      
      let Icon = ICON_MAP.default;
      Object.keys(ICON_MAP).forEach(key => {
        if (typeStr.includes(key)) Icon = ICON_MAP[key];
      });

      return {
        id: node.id,
        icon: Icon,
        label: node.label || node.id
      };
    });
  }

  return (
    <div className="w-full py-8 relative">
      <div className="flex justify-between items-center relative max-w-4xl mx-auto px-4">
        {/* Background Track */}
        <div className="absolute top-1/2 left-8 right-8 h-0.5 bg-black/[0.03] -translate-y-1/2 z-0" />
        
        {/* Animated Active Track */}
        <motion.div 
          className="absolute top-1/2 left-8 h-0.5 bg-gradient-to-r from-[#171717] to-[#8B5CF6] -translate-y-1/2 z-0"
          initial={{ width: '0%' }}
          animate={{ width: active ? 'calc(100% - 4rem)' : '0%' }}
          transition={{ duration: steps.length * 0.5, ease: "easeInOut" }}
        />

        {steps.map((step, index) => {
          const Icon = step.icon;
          const isActive = active;
          
          return (
            <motion.div 
              key={step.id}
              initial={{ opacity: 0.5, scale: 0.9 }}
              animate={{ 
                opacity: isActive ? 1 : 0.5,
                scale: isActive ? 1 : 0.9,
              }}
              transition={{ delay: index * 0.4, duration: 0.5 }}
              className="relative z-10 flex flex-col items-center gap-3"
            >
              <motion.div 
                className={`w-12 h-12 rounded-full flex items-center justify-center border-2 transition-colors duration-500
                  ${isActive ? 'bg-white border-[#171717] shadow-lg shadow-black/5' : 'bg-[#F7F7F5] border-black/10 text-black/40'}`}
                animate={isActive ? {
                  boxShadow: ["0px 0px 0px rgba(0,0,0,0)", "0px 4px 20px rgba(0,0,0,0.08)", "0px 4px 10px rgba(0,0,0,0.04)"]
                } : {}}
                transition={{ duration: 2, repeat: Infinity, repeatType: "reverse", delay: index * 0.2 }}
              >
                <Icon className={`w-5 h-5 ${isActive ? 'text-[#171717]' : 'text-black/30'}`} />
              </motion.div>
              <span className={`text-[11px] font-bold uppercase tracking-widest ${isActive ? 'text-[#171717]' : 'text-black/30'}`}>
                {step.label}
              </span>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
