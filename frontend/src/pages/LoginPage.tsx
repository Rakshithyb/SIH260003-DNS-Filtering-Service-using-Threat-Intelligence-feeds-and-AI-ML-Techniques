import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authApi } from '../services/api';
import ConstellationField from '../components/ConstellationField';
import { useGoogleLogin } from '@react-oauth/google';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await authApi.login(email, password);
      localStorage.setItem('token', data.access_token);
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const loginWithGoogle = useGoogleLogin({
    onSuccess: async (tokenResponse) => {
      setError('');
      setLoading(true);
      try {
        const data = await authApi.googleLogin(tokenResponse.access_token);
        localStorage.setItem('token', data.access_token);
        navigate('/');
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Google Login failed');
      } finally {
        setLoading(false);
      }
    },
    onError: () => {
      setError('Google Login was unsuccessful');
    }
  });

  return (
    <div className="min-h-screen bg-black flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden font-sans">
      <ConstellationField />
      
      {/* Light beam from top right */}
      <div className="absolute top-[-20%] right-[10%] w-[500px] h-[500px] bg-white/20 blur-[120px] rounded-full pointer-events-none transform -rotate-45" />

      <div className="sm:mx-auto sm:w-full sm:max-w-md relative z-10 flex flex-col items-center">
        <div className="bg-[#111111]/80 backdrop-blur-2xl py-10 px-8 shadow-2xl sm:rounded-[2rem] sm:px-10 border border-white/10 w-full max-w-[400px]">
          
          <div className="flex flex-col items-center mb-8">
            <div className="text-4xl font-extrabold tracking-widest text-white mb-4 drop-shadow-[0_0_15px_rgba(255,255,255,0.4)] transition-all duration-300 hover:drop-shadow-[0_0_25px_rgba(255,255,255,0.9)] cursor-default">
              SENTRA DNS
            </div>
            
            <h2 className="text-center text-2xl font-bold text-white tracking-tight">
              Sign In
            </h2>
            <p className="mt-2 text-center text-[13px] text-white/50">
              Please enter your details to sign in.
            </p>
          </div>

          <form className="space-y-4" onSubmit={handleLogin}>
            {error && (
              <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-3 rounded-xl text-sm text-center">
                {error}
              </div>
            )}
            
            <div>
              <input
                type="email"
                required
                placeholder="Enter your email address"
                className="w-full px-4 py-3.5 bg-white/5 border border-transparent rounded-xl text-white placeholder:text-white/30 focus:outline-none focus:ring-1 focus:ring-white/20 focus:bg-white/10 transition-colors text-[14px]"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div>
              <input
                type="password"
                required
                placeholder="Password"
                className="w-full px-4 py-3.5 bg-white/5 border border-transparent rounded-xl text-white placeholder:text-white/30 focus:outline-none focus:ring-1 focus:ring-white/20 focus:bg-white/10 transition-colors text-[14px]"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>

            <div className="flex items-center justify-end">
              <a href="#" className="text-[12px] text-white/50 hover:text-white/80 transition-colors">
                Forgot Password?
              </a>
            </div>

            <div>
              <button
                type="submit"
                disabled={loading}
                aria-busy={loading}
                className="w-full flex justify-center py-3.5 px-4 rounded-xl text-[14px] font-semibold text-black bg-white hover:bg-white/90 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-black focus:ring-white transition-all disabled:opacity-50"
              >
                {loading ? 'Signing in...' : 'Sign in'}
              </button>
            </div>
          </form>

          <div className="mt-8">
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-white/10" />
              </div>
              <div className="relative flex justify-center text-[10px]">
                <span className="px-3 bg-transparent text-white/40">OR</span>
              </div>
            </div>

            <div className="mt-6">
              <button
                type="button"
                onClick={() => loginWithGoogle()}
                disabled={loading}
                aria-busy={loading}
                className="w-full flex items-center justify-center gap-3 py-3.5 px-4 bg-white/5 hover:bg-white/10 border border-transparent rounded-xl text-[14px] font-medium text-white/80 transition-all disabled:opacity-50"
              >
                {/* Google SVG Icon */}
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                  <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
                  <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
                  <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05"/>
                  <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
                </svg>
                Continue with Google
              </button>
            </div>
          </div>
          
          <div className="mt-8 text-center">
            <p className="text-[12px] text-white/50">
              Don't have an account? <a href="#" className="text-white hover:underline">Sign up</a>
            </p>
          </div>

        </div>
      </div>
    </div>
  );
}
