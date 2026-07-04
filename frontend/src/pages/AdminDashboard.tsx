import { useState, useEffect } from 'react';
import api from '../api';

export default function AdminDashboard() {
  const [metrics, setMetrics] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const isAuthenticated = !!localStorage.getItem('token');

  useEffect(() => {
    if (isAuthenticated) {
      api.get('/admin/metrics')
        .then(res => setMetrics(res.data.metrics || res.data.error || 'No metrics generated.'))
        .catch(err => setMetrics('Failed to load metrics.'));
    }
  }, [isAuthenticated]);

  const handleRetrain = async () => {
    if (!isAuthenticated) return alert("Must be logged in.");
    setLoading(true);
    try {
      const res = await api.post('/admin/retrain');
      alert(res.data.message);
    } catch (err: any) {
      alert('Error triggering retrain: ' + err.message);
    }
    setLoading(false);
  };

  if (!isAuthenticated) {
    return <div className="text-center py-20 text-gray-500 font-semibold">Access Denied. Please login.</div>;
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-in fade-in">
      <div className="flex flex-col md:flex-row justify-between items-center bg-white p-8 rounded-3xl shadow-sm border border-gray-100 gap-6">
        <div>
          <h1 className="text-3xl font-extrabold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-500 mt-2">Manage recommendation operations and view latest evaluations.</p>
        </div>
        <button 
          onClick={handleRetrain} 
          disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-4 px-8 rounded-2xl shadow-lg shadow-indigo-600/30 transition disabled:opacity-50"
        >
          {loading ? 'Triggering...' : 'Trigger Model Retraining'}
        </button>
      </div>

      <div className="bg-gray-900 text-gray-100 p-8 rounded-3xl shadow-lg">
        <h2 className="text-xl font-bold mb-4 flex items-center gap-3">
          <span>📊</span> Recommendation Model (SVD) Offline Evaluation Metrics
        </h2>
        <pre className="bg-black/50 p-6 rounded-2xl overflow-auto text-sm text-green-400 font-mono min-h-[150px]">
          {metrics || 'Loading evaluation metrics offline. This can take a few seconds...'}
        </pre>
      </div>
    </div>
  );
}
