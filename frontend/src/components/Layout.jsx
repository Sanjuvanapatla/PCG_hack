import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { 
  LayoutDashboard, 
  FileText, 
  GitCompare, 
  MessageSquare, 
  Settings,
  History,
  Bot
} from 'lucide-react';

const Layout = () => {
  return (
    <div className="layout-container">
      {/* Glass Sidebar */}
      <aside className="w-72 flex flex-col glass-panel m-4 mr-0 border-r-0 rounded-2xl relative z-10">
        
        {/* Header */}
        <div className="p-6 flex items-center gap-3 border-b border-white/5">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-pink-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Bot className="text-white w-6 h-6" />
          </div>
          <div>
            <h1 className="font-bold text-lg tracking-tight">DocIntel AI</h1>
            <p className="text-xs text-slate-400">Enterprise Edition</p>
          </div>
        </div>
        
        {/* Navigation */}
        <nav className="flex-1 p-4 flex flex-col gap-2">
          <NavItem to="/" icon={<LayoutDashboard size={20} />} label="Dashboard" />
          <NavItem to="/extraction" icon={<FileText size={20} />} label="Analysis" />
          <NavItem to="/comparison" icon={<GitCompare size={20} />} label="Comparison" />
          <NavItem to="/chat" icon={<MessageSquare size={20} />} label="Q&A Agent" />
          <div className="h-px bg-white/5 my-2 mx-2" />
          <NavItem to="/audit" icon={<History size={20} />} label="Audit Log" />
        </nav>
        
        {/* User Profile */}
        <div className="p-4 border-t border-white/5 m-2 bg-white/5 rounded-xl">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-sky-400 to-blue-500 flex items-center justify-center text-white font-bold shadow-md">
              JD
            </div>
            <div className="overflow-hidden">
              <p className="text-sm font-medium text-white truncate">John Doe</p>
              <p className="text-xs text-slate-400 truncate">Admin Access</p>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="main-content-area">
        <div className="max-w-7xl mx-auto h-full">
           <Outlet />
        </div>
      </main>
    </div>
  );
};

// Helper Component for Nav Links
const NavItem = ({ to, icon, label }) => (
  <NavLink 
    to={to} 
    className={({ isActive }) => 
      `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group ${
        isActive 
          ? 'bg-gradient-to-r from-indigo-600/80 to-purple-600/80 text-white shadow-lg shadow-indigo-900/20' 
          : 'text-slate-400 hover:text-white hover:bg-white/5'
      }`
    }
  >
    {({ isActive }) => (
      <>
        <div className={`transition-colors ${isActive ? 'text-white' : 'text-slate-400 group-hover:text-indigo-400'}`}>
          {icon}
        </div>
        <span className="font-medium">{label}</span>
        {isActive && (
            <div className="ml-auto w-1.5 h-1.5 rounded-full bg-white shadow-[0_0_8px_rgba(255,255,255,0.8)]" />
        )}
      </>
    )}
  </NavLink>
);

export default Layout;
