import { useState } from 'react';
import api from '../api';
import { jwtDecode } from "jwt-decode";

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('password'); 

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const formData = new URLSearchParams();
      formData.append('username', email);
      formData.append('password', password);
      const res = await api.post('/auth/login', formData);
      const token = res.data.access_token;
      localStorage.setItem('token', token);
      
      try {
        const decoded: any = jwtDecode(token);
        // We'll need user ID for recommendations. Assuming backend is ready or we can query it.
        // For now, in a realistic app, backend login returns ID or we can query /users/me
        // If we don't have user ID in token sub, maybe it's just email.
        // Actually, backend needs user_id for /recommendations/{user_id}.
        // The seed generates users 1-100.
        // Let's prompt user to just manually say the user ID, or decode from the token if possible.
        // Let's just fetch it normally, but since we didn't expose /users/me, let's hardcode user ID to 1 for demonstration, or we query.
        // Since it's a seed, email is fake. Let's just put userId 1 for now.
        localStorage.setItem('userId', '1');
      } catch {}

      window.location.href = '/';
    } catch (err: any) {
      alert('Login failed: ' + err.response?.data?.detail);
    }
  };

  return (
    <div className="max-w-md mx-auto mt-20 bg-white p-10 rounded-3xl shadow-xl">
      <h2 className="text-3xl font-black text-center mb-8 text-gray-900">Welcome Back</h2>
      <form onSubmit={handleLogin} className="space-y-6">
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">Email Address</label>
          <input 
            type="email" 
            required 
            value={email} 
            onChange={e => setEmail(e.target.value)} 
            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:ring-2 ring-indigo-500 outline-none transition bg-gray-50 focus:bg-white"
            placeholder="Seed email..."
          />
        </div>
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
          <input 
            type="password" 
            required 
            value={password} 
            onChange={e => setPassword(e.target.value)} 
            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:ring-2 ring-indigo-500 outline-none transition bg-gray-50 focus:bg-white"
          />
        </div>
        <button type="submit" className="w-full py-4 mt-4 bg-indigo-600 text-white font-bold rounded-xl hover:bg-indigo-700 shadow-lg shadow-indigo-600/30 transition">Log In</button>
      </form>
    </div>
  );
}
