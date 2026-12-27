import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { logout } from '../../features/auth/authSlice';
import { 
  Sparkles, 
  User, 
  Camera, 
  Compass, 
  Calendar, 
  Activity, 
  BarChart3, 
  MessageSquare,
  LogOut,
  Package
} from 'lucide-react';

export const Navbar = () => {
  const { isAuthenticated, user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    dispatch(logout());
    navigate('/');
  };

  const navLinks = [
    { name: 'Dashboard', path: '/dashboard', icon: Activity },
    { name: 'Skin Analysis', path: '/analysis', icon: Camera },
    { name: 'Products', path: '/products', icon: Compass },
    { name: 'My Products', path: '/my-products', icon: Package },
    { name: 'Routine', path: '/routine', icon: Calendar },
    { name: 'Daily Tracking', path: '/tracking', icon: Activity },
    { name: 'Reports', path: '/reports', icon: BarChart3 },
    { name: 'AI Chat', path: '/chat', icon: MessageSquare },
  ];

  return (
    <header className="bg-white/80 backdrop-blur-md border-b border-stone-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to={isAuthenticated ? "/dashboard" : "/"} className="flex items-center gap-2">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-700 to-rose-400 flex items-center justify-center text-white shadow-sm">
              <Sparkles className="w-5 h-5" />
            </div>
            <div className="flex flex-col">
              <span className="font-serif text-xl font-bold tracking-tight text-stone-900">
                SkinMatch <span className="text-rose-600 font-sans text-xs tracking-wider uppercase ml-1 px-1.5 py-0.5 bg-rose-50 rounded border border-rose-200">AI</span>
              </span>
              <span className="text-[10px] text-stone-500 uppercase tracking-widest font-medium">Personalized Skincare</span>
            </div>
          </Link>

          {/* Navigation Links for Authenticated Users */}
          {isAuthenticated ? (
            <nav className="hidden lg:flex items-center space-x-1">
              {navLinks.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                      isActive 
                        ? 'bg-stone-900 text-white' 
                        : 'text-stone-600 hover:text-stone-900 hover:bg-stone-100'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {item.name}
                  </Link>
                );
              })}
            </nav>
          ) : (
            <div className="hidden sm:flex items-center gap-6 text-sm font-medium text-stone-600">
              <a href="#how-it-works" className="hover:text-stone-900 transition-colors">How It Works</a>
              <a href="#features" className="hover:text-stone-900 transition-colors">Features</a>
              <a href="#responsible-ai" className="hover:text-stone-900 transition-colors">Responsible AI</a>
            </div>
          )}

          {/* User Controls */}
          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <div className="flex items-center gap-3">
                <Link
                  to="/profile"
                  className="flex items-center gap-2 text-xs font-medium text-stone-700 bg-stone-100 hover:bg-stone-200 px-3 py-1.5 rounded-full transition-colors border border-stone-200"
                >
                  <User className="w-3.5 h-3.5 text-stone-500" />
                  <span className="max-w-[120px] truncate">{user?.email || 'My Profile'}</span>
                </Link>
                <button
                  onClick={handleLogout}
                  title="Log out"
                  className="p-1.5 text-stone-400 hover:text-stone-700 hover:bg-stone-100 rounded-lg transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <Link
                  to="/login"
                  className="text-sm font-medium text-stone-700 hover:text-stone-900 px-3 py-2 transition-colors"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="bg-stone-900 text-white text-sm font-medium px-4 py-2 rounded-xl hover:bg-stone-800 transition-colors shadow-sm"
                >
                  Get Started
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

