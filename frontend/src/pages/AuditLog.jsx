
import React, { useState, useEffect } from 'react';
import { History, Clock, FileText, Search } from 'lucide-react';

const AuditLog = () => {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    // In a real app, this would fetch from backend /audit/logs
    // Here, we'll read a mocked session history from localStorage, 
    // or just display some demo logs + real session actions if we were tracking them.
    // For now, let's just show the "Real" session actions if we implemented tracking,
    // or just static data to demonstrate the UI requirement.
    
    // Let's implement a simple tracking mechanism in API.js?
    // Or just check 'sessionLogs' from localStorage which we will populate.
    const sessionLogs = JSON.parse(localStorage.getItem('sessionLogs') || '[]');
    setLogs(sessionLogs.reverse()); // Newest first
  }, []);

  return (
    <div className="max-w-6xl mx-auto animate-fade-in pb-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">
           Session <span className="text-gradient">Audit Log</span>
        </h1>
        <p className="text-slate-400">Track all user actions and system events within this session.</p>
      </div>

      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
                <thead>
                    <tr className="bg-white/5 border-b border-white/5 text-slate-400 sticky top-0">
                        <th className="p-4 font-semibold w-48">Timestamp</th>
                        <th className="p-4 font-semibold w-40">Action</th>
                        <th className="p-4 font-semibold">Details</th>
                        <th className="p-4 font-semibold w-32">Status</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                    {logs.length > 0 ? (
                        logs.map((log, idx) => (
                            <tr key={idx} className="hover:bg-white/5 transition-colors">
                                <td className="p-4 font-mono text-slate-500 whitespace-nowrap">
                                    {new Date(log.timestamp).toLocaleString()}
                                </td>
                                <td className="p-4">
                                    <span className="font-medium text-slate-200 bg-white/5 px-2 py-1 rounded border border-white/5">
                                        {log.action}
                                    </span>
                                </td>
                                <td className="p-4 text-slate-300">
                                    {typeof log.details === 'object' 
                                        ? JSON.stringify(log.details) 
                                        : log.details}
                                </td>
                                <td className="p-4">
                                    <span className={`inline-flex items-center gap-1.5 px-2 py-1 rounded-full text-xs font-semibold ${
                                        log.status === 'success' 
                                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' 
                                          : 'bg-red-500/10 text-red-400 border border-red-500/20'
                                    }`}>
                                        <div className={`w-1.5 h-1.5 rounded-full ${log.status === 'success' ? 'bg-emerald-400' : 'bg-red-400'}`} />
                                        {log.status.toUpperCase()}
                                    </span>
                                </td>
                            </tr>
                        ))
                    ) : (
                        <tr>
                            <td colSpan="4" className="p-12 text-center text-slate-500">
                                No activity recorded in this session.
                            </td>
                        </tr>
                    )}
                </tbody>
            </table>
        </div>
      </div>
    </div>
  );
};

export default AuditLog;
