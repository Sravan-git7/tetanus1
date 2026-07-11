import React, { useState, useEffect } from 'react';
import { GlassCard, SectionHeader } from '../../components/seller/DesignSystem';
import { Package, Star, Award, Box, Eye } from 'lucide-react';
import { fetchSellerProducts } from '../../services/sellerApi';

export default function Products() {
  const [products, setProducts] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const limit = 20;

  useEffect(() => {
    const getProducts = async () => {
      try {
        setLoading(true);
        const data = await fetchSellerProducts({ page, limit });
        if (data) {
          setProducts(data.items || []);
          setTotal(data.total_count || 0);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    getProducts();
  }, [page]);

  const getStatusBadge = (status) => {
    switch (status) {
      case 'IN_STOCK':
        return <span className="px-3 py-1 text-[11px] font-bold tracking-wider rounded-full bg-[#16C784]/15 text-[#16C784]">IN STOCK</span>;
      case 'LOW_STOCK':
        return <span className="px-3 py-1 text-[11px] font-bold tracking-wider rounded-full bg-[#FFB900]/15 text-[#FFB900]">LOW STOCK</span>;
      case 'OUT_OF_STOCK':
        return <span className="px-3 py-1 text-[11px] font-bold tracking-wider rounded-full bg-[#EA3943]/15 text-[#EA3943]">OUT OF STOCK</span>;
      default:
        return <span className="px-3 py-1 text-[11px] font-bold tracking-wider rounded-full bg-black/5 text-[#6B6B6B]">UNKNOWN</span>;
    }
  };

  return (
    <div className="space-y-8 mt-2 pb-24">
      <div className="space-y-6 flex-1 h-[200px] flex flex-col justify-center">
        <h1 className="text-[80px] font-medium tracking-tight leading-[0.9] text-[#111111]">
          Product Catalog
        </h1>
        <p className="text-[20px] font-medium text-[#6B6B6B] tracking-tight">
          Real-time catalog database synchronised with the commerce network.
        </p>
      </div>

      <GlassCard className="p-8 flex flex-col min-h-[500px]">
        <div className="flex justify-between items-center mb-6">
          <SectionHeader title={`All Products (${total})`} icon={Package} />
          <div className="flex items-center gap-3">
            <button 
              disabled={page <= 1 || loading}
              onClick={() => setPage(p => p - 1)}
              className="px-4 py-2 rounded-full border border-black/10 text-sm font-semibold hover:bg-black/5 disabled:opacity-30 disabled:hover:bg-transparent"
            >
              Previous
            </button>
            <span className="text-sm font-medium text-[#6B6B6B]">Page {page} of {Math.ceil(total / limit) || 1}</span>
            <button 
              disabled={page >= Math.ceil(total / limit) || loading}
              onClick={() => setPage(p => p + 1)}
              className="px-4 py-2 rounded-full border border-black/10 text-sm font-semibold hover:bg-black/5 disabled:opacity-30 disabled:hover:bg-transparent"
            >
              Next
            </button>
          </div>
        </div>

        {loading ? (
          <div className="flex-1 flex items-center justify-center py-20">
            <div className="w-8 h-8 border-4 border-black border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : products.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center py-20 text-center">
            <Package className="w-10 h-10 text-[#6B6B6B]/30 mb-4" strokeWidth={1.5} />
            <p className="text-[18px] font-semibold text-[#111111] mb-2">No products found</p>
            <p className="text-[14px] font-medium text-[#6B6B6B]">This section automatically updates once live data becomes available.</p>
          </div>
        ) : (
          <div className="overflow-x-auto w-full">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-black/[0.05] text-[11px] font-bold uppercase tracking-wider text-[#6B6B6B] pb-4">
                  <th className="pb-4 font-bold">Product</th>
                  <th className="pb-4 font-bold">Brand</th>
                  <th className="pb-4 font-bold">Category</th>
                  <th className="pb-4 font-bold">Price</th>
                  <th className="pb-4 font-bold text-center">Rating</th>
                  <th className="pb-4 font-bold text-center">Quality</th>
                  <th className="pb-4 font-bold text-right">Stock</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-black/[0.03]">
                {products.map((p) => (
                  <tr key={p.id} className="hover:bg-black/[0.01] transition-colors">
                    <td className="py-4 pr-4">
                      <div className="flex items-center gap-4">
                        {p.image_url ? (
                          <img src={p.image_url} alt={p.name} className="w-12 h-12 rounded-xl object-contain bg-white p-1 border border-black/5" />
                        ) : (
                          <div className="w-12 h-12 rounded-xl bg-black/5 flex items-center justify-center"><Package className="w-5 h-5 text-[#6B6B6B]" /></div>
                        )}
                        <span className="font-semibold text-sm text-[#111111] max-w-[280px] truncate block">{p.name}</span>
                      </div>
                    </td>
                    <td className="py-4 text-sm font-medium text-[#6B6B6B]">{p.brand}</td>
                    <td className="py-4 text-sm font-medium text-[#6B6B6B]">{p.category}</td>
                    <td className="py-4 text-sm font-bold text-[#111111]">₹{p.price?.toLocaleString()}</td>
                    <td className="py-4 text-center">
                      <div className="flex items-center justify-center gap-1.5 text-sm font-semibold">
                        <Star className="w-4 h-4 text-[#FFB900] fill-[#FFB900]" />
                        <span>{p.rating || '0.0'}</span>
                        <span className="text-[11px] text-[#6B6B6B] font-medium">({p.review_count})</span>
                      </div>
                    </td>
                    <td className="py-4 text-center">
                      <div className="flex items-center justify-center gap-1 text-sm font-bold text-[#8B5CF6]">
                        <Award className="w-4 h-4" />
                        <span>{p.quality_score}</span>
                      </div>
                    </td>
                    <td className="py-4 text-right">
                      <div className="flex flex-col items-end gap-1">
                        {getStatusBadge(p.inventory_status)}
                        <span className="text-[11px] text-[#6B6B6B] font-bold">{p.stock_count?.toLocaleString()} units</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </GlassCard>
    </div>
  );
}
