
import React, { useState, useEffect } from 'react';
import { compareDocuments } from '../api/api';
import { Loader2, ArrowRight, FileDiff, AlertTriangle, Search } from 'lucide-react';

const Comparison = () => {
    const [loading, setLoading] = useState(false);
    const [report, setReport] = useState(null);
    const [oldText, setOldText] = useState("");
    const [newText, setNewText] = useState("");

    const loadFromStorage = () => {
        const storedDoc = localStorage.getItem('currentDoc');
        if (storedDoc) {
            try {
                const doc = JSON.parse(storedDoc);
                if (doc.chunks && doc.chunks.length > 0) {
                    const fullText = doc.chunks.map(c => c.text).join('\n\n');
                    setNewText(fullText);
                }
            } catch(e) { console.error(e); }
        }
    };

    useEffect(() => {
        // Pre-fill "New Text" from currently uploaded doc if available
        const storedDoc = localStorage.getItem('currentDoc');
        if (storedDoc) {
            try {
                const doc = JSON.parse(storedDoc);
                if (doc.chunks && doc.chunks.length > 0) {
                    const fullText = doc.chunks.map(c => c.text).join('\n\n');
                    setNewText(fullText);
                }
            } catch(e) { console.error(e); }
        }
    }, []);

    const handleCompare = async () => {
        if (!oldText || !newText) {
            alert("Please provide both Original and New text to compare.");
            return;
        }

        setLoading(true);
        
        // Convert raw text to "chunks" format expected by API
        // In a real app, we might use the doc-processor to chunk it properly.
        // For now, we'll wrap the text in a single large chunk or split by paragraphs.
        const createChunks = (text) => text.split('\n\n').map((t, i) => ({
            chunk_id: `chunk-${i}`,
            text: t,
            page: 1,
            clause_number: `${i+1}`
        }));

        const oldChunks = createChunks(oldText);
        const newChunks = createChunks(newText);
        
        try {
            const res = await compareDocuments(oldChunks, newChunks);
            setReport(res);
        } catch (e) {
            console.error(e);
            alert("Comparison failed. Ensure backend requires are met.");
        } finally {
            setLoading(false);
        }
    };

    return (
    <div className="max-w-6xl mx-auto animate-fade-in pb-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">
           Semantic <span className="text-gradient">Comparison</span>
        </h1>
        <p className="text-slate-400">Compare document versions and identify semantic risks.</p>
      </div>

      {loading && (
          <div className="flex flex-col items-center justify-center py-20">
              <Loader2 className="w-12 h-12 text-indigo-400 animate-spin mb-4" />
              <p className="text-slate-400">Analyzing clauses for semantic differences...</p>
          </div>
      )}

      {/* Input Stage */}
      {!loading && !report && (
         <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="card">
               <div className="flex justify-between items-center mb-3">
                   <h3 className="font-semibold text-slate-200">Original / Old Version</h3>
                   <div className="text-xs text-slate-500 px-2 py-1 bg-white/5 rounded">Base Document</div>
               </div>
               <textarea 
                   className="input-field h-96 resize-none text-sm leading-relaxed"
                   placeholder="Paste original contract text..."
                   value={oldText}
                   onChange={(e) => setOldText(e.target.value)}
               />
            </div>
            
            <div className="card">
               <div className="flex justify-between items-center mb-3">
                   <h3 className="font-semibold text-slate-200">New / Current Version</h3>
                   <button onClick={loadFromStorage} className="text-xs text-indigo-400 hover:text-indigo-300">
                       Auto-fill from Upload
                   </button>
               </div>
               <textarea 
                   className="input-field h-96 resize-none text-sm leading-relaxed"
                   placeholder="Paste new contract text..."
                   value={newText}
                   onChange={(e) => setNewText(e.target.value)}
               />
            </div>

            <div className="col-span-1 lg:col-span-2 flex justify-center mt-4">
                <button 
                  className="btn btn-primary px-8 py-3 text-lg shadow-lg shadow-indigo-500/25"
                  onClick={handleCompare}
                  disabled={!oldText || !newText}
                >
                  <Search className="w-5 h-5" /> Run Risk Comparison
                </button>
            </div>
         </div>
      )}

      {/* Report Stage */}
      {!loading && report && (
        <div className="space-y-8 animate-fade-in">
          
          {/* Summary Card */}
          <div className={`card border-l-4 ${
              report.risk_summary === 'High' ? 'border-l-red-500 bg-red-500/5' : 
              report.risk_summary === 'Medium' ? 'border-l-amber-500 bg-amber-500/5' : 
              'border-l-emerald-500 bg-emerald-500/5'
          }`}>
            <div className="flex items-center gap-4">
                <div className={`p-3 rounded-full ${
                    report.risk_summary === 'High' ? 'bg-red-500/20 text-red-400' : 
                    report.risk_summary === 'Medium' ? 'bg-amber-500/20 text-amber-400' : 
                    'bg-emerald-500/20 text-emerald-400'
                }`}>
                    <AlertTriangle className="w-6 h-6" />
                </div>
                <div>
                   <h2 className="text-xl font-bold text-white">Risk Level: {report.risk_summary}</h2>
                   <p className="text-slate-400">
                      Found {report.changed_clauses.length} modified clauses, {report.added_clauses.length} additions, and {report.removed_clauses.length} removals.
                   </p>
                </div>
                <button 
                    onClick={() => setReport(null)}
                    className="ml-auto btn btn-secondary text-xs"
                >
                    New Comparison
                </button>
            </div>
          </div>

          <div className="space-y-4">
             <h3 className="text-lg font-semibold text-slate-300 border-b border-white/10 pb-2">Analysis Details</h3>
             
             {/* Modified Clauses */}
             {report.changed_clauses.map((item, idx) => (
                 <div key={idx} className="card p-0 overflow-hidden hover:border-indigo-500/30 transition-colors">
                     <div className="p-4 bg-white/5 border-b border-white/5 flex items-center justify-between">
                        <div className="flex items-center gap-3">
                             <span className="text-xs font-mono text-slate-500">PG {item.page}</span>
                             <span className={`badge ${
                                 item.risk_level === 'High' ? 'badge-danger' : 
                                 item.risk_level === 'Medium' ? 'badge-warning' : 'badge-success'
                             }`}>
                                 {item.risk_level} Risk
                             </span>
                        </div>

                     </div>
                 </div>
             ))}

             {/* Removed Clauses */}
             {report.removed_clauses.map((item, idx) => (
                 <div key={`rm-${idx}`} className="card border-l-4 border-l-red-500 opacity-80 hover:opacity-100">
                     <div className="badge badge-danger mb-2">Clause Removed</div>
                     <p className="text-slate-300 line-through decoration-red-500/50 decoration-2">{item.clause}</p>
                 </div>
             ))}
             
             {/* Added Clauses */}
             {report.added_clauses.map((item, idx) => (
                 <div key={`add-${idx}`} className="card border-l-4 border-l-emerald-500">
                     <div className="badge badge-success mb-2">New Clause Added</div>
                     <p className="text-slate-300">{item.clause}</p>
                 </div>
             ))}

             {report.changed_clauses.length === 0 && report.removed_clauses.length === 0 && report.added_clauses.length === 0 && (
                 <div className="text-center py-10 text-slate-500 italic">
                     No significant differences found between the documents.
                 </div>
             )}
          </div>
        </div>
      )}
    </div>
    );
};

export default Comparison;
