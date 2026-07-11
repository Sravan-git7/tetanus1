import React from 'react';
import { motion } from 'framer-motion';
import { Box, Truck, ShieldCheck, MapPin } from 'lucide-react';

export default function LogisticsSnapshot({ logistics }) {
  if (!logistics || !logistics.warehouse) return null;

  const metrics = [
    {
      id: 'eta',
      icon: Truck,
      label: 'Delivery ETA',
      value: logistics.fulfillment?.estimated_delivery_days ? `${logistics.fulfillment.estimated_delivery_days} Days` : '2 Days'
    },
    {
      id: 'warehouse',
      icon: MapPin,
      label: 'Fulfillment Hub',
      value: logistics.warehouse.name || 'Central Hub'
    },
    {
      id: 'reliability',
      icon: ShieldCheck,
      label: 'Supplier Score',
      value: logistics.supplier?.reliability_score ? `${logistics.supplier.reliability_score * 100}%` : '99.9%'
    },
    {
      id: 'stock',
      icon: Box,
      label: 'Availability',
      value: logistics.warehouse.stock_available ? 'In Stock' : 'Ready'
    }
  ];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-3xl p-6 border border-black/5 shadow-[0_8px_30px_rgba(0,0,0,0.03)]"
    >
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-sm font-semibold tracking-widest uppercase text-[#171717]">Logistics Snapshot</h3>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-600">Ready to Ship</span>
        </div>
      </div>
      
      <div className="grid grid-cols-2 gap-4">
        {metrics.map((metric, idx) => {
          const Icon = metric.icon;
          return (
            <motion.div 
              key={metric.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
              className="bg-[#F8F7F5] p-4 rounded-2xl flex flex-col gap-3 group hover:bg-[#F2F1EE] transition-colors"
            >
              <div className="w-8 h-8 rounded-full bg-white flex items-center justify-center shadow-sm border border-black/5 group-hover:scale-110 transition-transform">
                <Icon className="w-4 h-4 text-[#171717]" />
              </div>
              <div>
                <div className="text-lg font-bold text-[#171717]">{metric.value}</div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#6F6F73] mt-1">{metric.label}</div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </motion.div>
  );
}
