import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';

export default function ProductDetail() {
  const { id } = useParams();
  const [product, setProduct] = useState<any>(null);
  const [similar, setSimilar] = useState<any[]>([]);
  const isAuthenticated = !!localStorage.getItem('token');

  useEffect(() => {
    if (!id) return;
    
    // Log view interaction if authenticated
    if (isAuthenticated) {
      api.post('/interactions', { product_id: parseInt(id), interaction_type: 'view' }).catch(() => {});
    }
    
    // Fetch product details
    api.get(`/products/${id}`).then(res => setProduct(res.data));
    
    // Fetch content-based similar products
    api.get(`/recommendations/similar/${id}`).then(res => setSimilar(res.data));
  }, [id, isAuthenticated]);

  const interact = (type: string) => {
    if (!id) return;
    if (!isAuthenticated) return alert("Please login to interact.");
    api.post('/interactions', { product_id: parseInt(id), interaction_type: type })
      .then(() => alert(`Successfully recorded ${type} interaction!`))
      .catch((e) => alert(e.response?.data?.detail || "Interaction failed."));
  };

  if (!product) return <div className="text-center py-20 text-gray-500">Loading Product...</div>;

  return (
    <div className="space-y-16 animate-in slide-in-from-bottom-5">
      <div className="flex flex-col md:flex-row gap-12 bg-white p-8 rounded-3xl shadow-sm border border-gray-100">
        <div className="md:w-1/2 rounded-2xl overflow-hidden bg-gray-100 aspect-square">
          <img src={product.image_url} alt={product.name} className="w-full h-full object-cover" />
        </div>
        <div className="md:w-1/2 flex flex-col justify-center space-y-6">
          <div>
             <span className="text-indigo-600 font-semibold tracking-wider text-sm uppercase bg-indigo-50 px-3 py-1 rounded-full">Category {product.category_id}</span>
             <h1 className="text-4xl font-extrabold text-gray-900 mt-4">{product.name}</h1>
          </div>
          <p className="text-gray-600 text-lg leading-relaxed">{product.description}</p>
          <div className="text-4xl font-black text-gray-900">${product.price}</div>
          <div className="flex gap-4 pt-4">
            <button onClick={() => interact('add_to_cart')} className="flex-1 bg-gray-900 text-white rounded-xl py-4 font-bold hover:bg-gray-800 transition shadow-lg">Add to Cart</button>
            <button onClick={() => interact('purchase')} className="flex-1 bg-indigo-600 text-white rounded-xl py-4 font-bold hover:bg-indigo-700 transition shadow-lg shadow-indigo-600/30">Buy Now</button>
          </div>
        </div>
      </div>

      {similar.length > 0 && (
        <section>
          <h2 className="text-3xl font-bold mb-6 text-gray-900">Customers Also Liked</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {similar.map(p => (
              <Link to={`/products/${p.id}`} key={p.id} className="block bg-white rounded-2xl overflow-hidden shadow hover:shadow-xl transition group">
                 <div className="aspect-video overflow-hidden">
                    <img src={p.image_url} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                 </div>
                 <div className="p-4">
                    <h3 className="font-bold truncate text-gray-800 group-hover:text-indigo-600 transition">{p.name}</h3>
                    <p className="text-lg font-black mt-2 text-gray-900">${p.price}</p>
                 </div>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
