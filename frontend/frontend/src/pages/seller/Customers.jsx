import React from 'react';
import { Users } from 'lucide-react';
import EmptyStateCard from '../../components/seller/EmptyStateCard';

export default function Customers() {
  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Customer Intelligence
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          AI-driven behavioral analysis and lifetime value predictions.
        </p>
      </div>

      <div className="w-full flex">
        <EmptyStateCard 
          title="No customer data available yet"
          message="This section automatically updates once live data becomes available."
          icon={Users}
        />
      </div>
    </div>
  );
}
