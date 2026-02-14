
import React, { useState } from 'react';
import { UploadCloud, FileType, CheckCircle, Loader2, AlertCircle } from 'lucide-react';
import { uploadDocument, indexDocument } from '../api/api';

const Dashboard = () => {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState('idle'); // idle, uploading, processing, indexing, success, error
  const [error, setError] = useState(null);
  const [docData, setDocData] = useState(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setStatus('idle');
      setError(null);
    }
  };

  const startPipeline = async () => {
    if (!file) return;

    try {
      // Step 1: Upload & Process
      setStatus('uploading');
      const uploadRes = await uploadDocument(file);
      
      console.log("Upload Result:", uploadRes);
      // Expecting { document_id, chunks, message }
      
      setStatus('indexing');
      if (!uploadRes.chunks) {
          throw new Error("No chunks returned from processing.");
      }

      // Step 2: Index
      const indexRes = await indexDocument(uploadRes.chunks, uploadRes.document_id);
      console.log("Index Result:", indexRes);

      setDocData(uploadRes);
      setStatus('success');
      
      // Save full doc data to local storage for other pages to use mock-state
      localStorage.setItem('currentDoc', JSON.stringify(uploadRes));

    } catch (err) {
      console.error(err);
      setError(err.message || "Pipeline failed");
      setStatus('error');
    }
  };

  return (
    <div className="max-w-5xl mx-auto animate-fade-in pb-10">
      <div className="mb-10 text-center">
         <h1 className="text-4xl font-bold mb-3 tracking-tight">
           <span className="text-gradient">Document Intelligence</span> Dashboard
         </h1>
         <p className="text-slate-400 text-lg max-w-2xl mx-auto">
           Upload legal contracts to extract insights, compare versions, and identify risks using our advanced AI pipeline.
         </p>
      </div>

      {/* Upload Card */}
      <div className="card mb-8 relative overflow-hidden group">
        <div className="absolute inset-0 bg-gradient-to-r from-indigo-500/10 to-purple-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
        
        <div className="relative flex flex-col items-center justify-center border-2 border-dashed border-slate-600 rounded-xl p-12 bg-slate-800/50 hover:bg-slate-800/80 hover:border-indigo-500/50 transition-all cursor-pointer">
          <input 
            type="file" 
            accept=".pdf" 
            onChange={handleFileChange}
            className="absolute inset-0 opacity-0 cursor-pointer z-20"
          />
          <div className="w-20 h-20 rounded-full bg-slate-900/80 flex items-center justify-center mb-6 shadow-lg shadow-indigo-500/20 group-hover:scale-110 transition-transform duration-300">
             <UploadCloud className="w-10 h-10 text-indigo-400" />
          </div>
          <p className="text-xl font-medium text-slate-200">
            {file ? file.name : "Drop your contract PDF here"}
          </p>
          <p className="text-sm text-slate-500 mt-2">Maximum file size: 50MB</p>
          
          {file && status === 'idle' && (
            <div className="mt-8 z-30">
              <button 
                className="btn btn-primary animate-fade-in" 
                onClick={(e) => {
                    e.stopPropagation(); // Prevent triggering file input
                    startPipeline();
                }}
              >
                Start AI Analysis
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Pipeline Status */}
      {status !== 'idle' && (
        <div className="card">
          <h3 className="font-semibold mb-6 flex items-center gap-2 text-lg">
            <Loader2 className={`w-5 h-5 text-indigo-400 ${status !== 'success' && status !== 'error' ? 'animate-spin' : ''}`} />
            Processing Pipeline
          </h3>
          
          <div className="space-y-6">
            {/* Step 1: Upload */}
            <StatusStep 
              status={status} 
              stepStatus={status === 'uploading' ? 'active' : (status === 'indexing' || status === 'success' ? 'completed' : 'pending')}
              label="Document Processing" 
              desc="OCR, Text Extraction & Chunking"
            />

            {/* Step 2: Index */}
             <StatusStep 
              status={status} 
              stepStatus={status === 'indexing' ? 'active' : (status === 'success' ? 'completed' : 'pending')}
              label="Vector Indexing" 
              desc="Generating Embeddings & Storing Metadata"
            />
            
            {status === 'success' && (
                <div className="mt-6 p-4 glass-panel bg-emerald-500/10 border-emerald-500/20 flex flex-col gap-2 animate-fade-in">
                    <div className="flex items-center gap-2 text-emerald-400 font-semibold">
                        <CheckCircle className="w-5 h-5" />
                        <span>Pipeline Complete</span>
                    </div>
                    <div className="text-sm text-slate-400 ml-7 space-y-1">
                       <p>Document ID: <span className="font-mono text-emerald-300">{docData?.document_id}</span></p>
                       <p>Chunks Processed: <span className="text-white">{docData?.chunks?.length}</span></p>
                    </div>
                </div>
            )}

            {error && (
                <div className="mt-6 p-4 glass-panel bg-red-500/10 border-red-500/20 text-red-400 animate-fade-in flex items-center gap-3">
                    <AlertCircle className="w-5 h-5" />
                    <span>Error: {error}</span>
                </div>
            )}

          </div>
        </div>
      )}
    </div>
  );
};

const StatusStep = ({ stepStatus, label, desc }) => {
    // stepStatus: 'pending' | 'active' | 'completed' | 'error'
    
    let icon = <div className="w-3 h-3 rounded-full bg-slate-600" />;
    let colorClass = "text-slate-500 border-slate-700";
    let bgClass = "bg-slate-800/50";

    if (stepStatus === 'active') {
        icon = <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" />;
        colorClass = "text-white border-indigo-500/50";
        bgClass = "bg-indigo-500/10 shadow-[0_0_15px_rgba(99,102,241,0.15)]";
    } else if (stepStatus === 'completed') {
        icon = <CheckCircle className="w-5 h-5 text-emerald-400" />;
        colorClass = "text-slate-300 border-emerald-500/30";
        bgClass = "bg-emerald-500/5";
    }

    return (
        <div className={`p-4 rounded-xl border ${colorClass} ${bgClass} flex items-center gap-4 transition-all duration-300`}>
            <div className="w-10 h-10 rounded-full bg-slate-900 flex items-center justify-center shrink-0">
                {icon}
            </div>
            <div>
                <p className={`font-medium ${stepStatus === 'active' ? 'text-indigo-300' : ''}`}>{label}</p>
                <p className="text-xs text-slate-500">{desc}</p>
            </div>
            {stepStatus === 'active' && (
                <div className="ml-auto px-3 py-1 rounded-full bg-indigo-500/20 text-indigo-300 text-xs font-medium animate-pulse">
                    Processing...
                </div>
            )}
        </div>
    );
};

export default Dashboard;
