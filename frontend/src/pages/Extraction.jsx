import React, { useState, useEffect } from 'react';
import { extractMetadata } from '../api/api';
import { Loader2, AlertTriangle, FileText, Sparkles } from 'lucide-react';

const Extraction = () => {
  const [loading, setLoading] = useState(false);
  const [metadata, setMetadata] = useState(null);
  const [text, setText] = useState("");

  const loadFromStorage = () => {
    const storedDoc = localStorage.getItem('currentDoc');
    if (storedDoc) {
      try {
        const doc = JSON.parse(storedDoc);
        if (doc.chunks && doc.chunks.length > 0) {
          const sampleText = doc.chunks.map(c => c.text).join('\n');
          setText(sampleText);
        }
      } catch (e) { console.error(e); }
    }
  };

  useEffect(() => {
    loadFromStorage();
  }, []);

  const handleExtract = async () => {
    setLoading(true);
    try {
      const result = await extractMetadata(text);
      setMetadata(result);
    } catch (error) {
      console.error(error);
      alert("Extraction failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto animate-fade-in pb-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">
            Contract <span className="text-gradient">Analysis</span>
        </h1>
        <p className="text-slate-400">Extract key metadata and clauses from your documents.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">

        {/* Input Column */}
        <div className="space-y-6">
          <div className="card">
             <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold text-lg flex items-center gap-2">
                    <FileText className="w-5 h-5 text-indigo-400" />
                    Input Text
                </h3>
                <button
                    onClick={loadFromStorage}
                    className="text-xs text-indigo-300 hover:text-indigo-200 hover:underline"
                >
                    Load Recent File
                </button>
             </div>

             <textarea
                className="input-field min-h-[400px] resize-none text-sm leading-relaxed"
                placeholder="Paste contract text here..."
                value={text}
                onChange={(e) => setText(e.target.value)}
             />

             <div className="mt-4 flex justify-end">
                <button
                    className="btn btn-primary w-full sm:w-auto"
                    onClick={handleExtract}
                    disabled={loading || !text}
                >
                    {loading ? (
                        <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing...</>
                    ) : (
                        <><Sparkles className="w-4 h-4" /> Extract Metadata</>
                    )}
                </button>
             </div>
          </div>
        </div>

        {/* Results Column */}
        <div className="space-y-6">
           {metadata ? (
             <div className="space-y-4 animate-fade-in">
                {Object.entries(metadata).map(([key, fieldData]) => (
                   <div key={key} className="card p-5 hover:border-indigo-500/30 transition-colors">
                      <div className="flex justify-between items-start mb-2">
                          <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                             {key.replace(/_/g, " ")}
                          </span>
                          {fieldData?.confidence != null && (
                             <div className={`text-xs px-2 py-0.5 rounded-full border ${
                                fieldData.confidence > 80 ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' :
                                fieldData.confidence > 50 ? 'bg-amber-500/10 text-amber-400 border-amber-500/20' :
                                'bg-red-500/10 text-red-400 border-red-500/20'
                             }`}>
                                {fieldData.confidence}% Conf
                             </div>
                          )}
                      </div>
                      <p className="text-white font-medium">
                          {fieldData?.value || (typeof fieldData === 'string' ? fieldData : JSON.stringify(fieldData))}
                      </p>
                      {fieldData?.quoted_text && (
                          <p className="text-xs text-slate-400 mt-2 italic border-l-2 border-indigo-500/30 pl-3">
                              "{fieldData.quoted_text}"
                          </p>
                      )}
                      {fieldData?.page > 0 && (
                          <span className="text-[10px] text-slate-500 mt-1 inline-block">
                              Page {fieldData.page}
                          </span>
                      )}
                   </div>
                ))}
             </div>
           ) : (
             <div className="h-full flex flex-col items-center justify-center p-10 border border-dashed border-slate-700/50 rounded-2xl bg-white/5 text-center text-slate-500 min-h-[400px]">
                <AlertTriangle className="w-12 h-12 mb-4 opacity-50" />
                <p>Extracted metadata will appear here.</p>
             </div>
           )}
        </div>
      </div>
    </div>
  );
};

export default Extraction;
