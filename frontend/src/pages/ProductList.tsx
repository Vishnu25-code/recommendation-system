import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';

export default function ProductList() {
  const [products, setProducts] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  
  useEffect(() => {
    let url = '/products?limit=50';
    if (search) url += `&search=${search}`;
    api.get(url).then(res => setProducts(res.data));
  }, [search]);

  return (
    <div className="space-y-8 animate-in fade-in">
      <div className="flex flex-col md:flex-row justify-between items-center gap-4">
        <h1 className="text-3xl font-bold">All Products</h1>
        <input 
          type="text" 
          placeholder="Search products..." 
          className="px-4 py-3 border rounded-xl w-full md:w-1/3 shadow-sm focus:ring-2 ring-indigo-500 outline-none"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 bg-gray-50 lg:grid-cols-4 gap-6 p-4 rounded-3xl">
        {products.map(p => (
          <Link to={`/products/${p.id}`} key={p.id} className="group block bg-white rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all">
            <div className="aspect-video bg-gray-100 overflow-hidden">
              <img src={p.image_url} alt={p.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
            </div>
            <div className="p-5">
              <h3 className="text-lg font-bold text-gray-900 group-hover:text-indigo-600 truncate transition-colors">{p.name}</h3>
              <p className="mt-4 text-xl font-black text-gray-900">${p.price}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
