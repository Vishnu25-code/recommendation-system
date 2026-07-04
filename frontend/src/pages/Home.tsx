import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';

export default function Home() {
  const [trending, setTrending] = useState<any[]>([]);
  const [recommended, setRecommended] = useState<any[]>([]);
  const userId = localStorage.getItem('userId');

  useEffect(() => {
    // Fetch Trending
    api.get('/recommendations/trending').then(res => setTrending(res.data));
    
    // Fetch Personalized if logged in
    if (userId) {
      api.get(`/recommendations/user/${userId}`).then(res => {
        setRecommended(res.data);
      }).catch(err => console.error("Could not fetch recommendations", err));
    }
  }, [userId]);

  const ProductCard = ({ product }: { product: any }) => (
    <Link to={`/products/${product.id}`} className="group block bg-white rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300">
      <div className="aspect-video bg-gray-100 overflow-hidden">
        <img src={product.image_url} alt={product.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
      </div>
      <div className="p-5">
         <span className="text-xs font-semibold text-indigo-600 uppercase tracking-wider">{product.category_id}</span>
         <h3 className="mt-2 text-lg font-bold text-gray-900 group-hover:text-indigo-600 transition truncate">{product.name}</h3>
         <p className="mt-1 text-gray-500 text-sm line-clamp-2">{product.description}</p>
         <p className="mt-4 text-xl font-black text-gray-900">${product.price}</p>
      </div>
    </Link>
  );

  return (
    <div className="space-y-12 animate-in fade-in duration-500">
      <div className="text-center space-y-4 py-12 bg-indigo-50 rounded-3xl">
        <h1 className="text-5xl font-extrabold tracking-tight text-gray-900">Discover Something <span className="text-indigo-600">Amazing</span></h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">AI-powered recommendations tailored strictly to your preferences.</p>
      </div>

      {userId && recommended.length > 0 && (
        <section>
          <h2 className="text-3xl font-bold mb-6 flex items-center gap-2">
            <span>✨</span> Recommended For You
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {recommended.map(p => <ProductCard key={p.id} product={p} />)}
          </div>
        </section>
      )}

      <section>
        <h2 className="text-3xl font-bold mb-6 flex items-center gap-2">
          <span>🔥</span> Trending Now
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {trending.map(p => <ProductCard key={p.id} product={p} />)}
        </div>
      </section>
    </div>
  );
}
