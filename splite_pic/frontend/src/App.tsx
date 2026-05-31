import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { 
  Settings, 
  CheckCircle2, 
  XCircle, 
  Undo2, 
  Download, 
  FolderOpen,
  ChevronLeft,
  ChevronRight,
  ZoomIn,
  ZoomOut,
  Maximize2
} from 'lucide-react';

const API_BASE = 'http://localhost:8000';

interface Config {
  source_dir: string;
  clean_dir: string;
  noise_dir: string;
}

interface Stats {
  clean: number;
  noise: number;
  total: number;
}

function App() {
  const [images, setImages] = useState<string[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [config, setConfig] = useState<Config>({ source_dir: '', clean_dir: '', noise_dir: '' });
  const [stats, setStats] = useState<Stats>({ clean: 0, noise: 0, total: 0 });
  const [showConfig, setShowConfig] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });

  const fetchImages = async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/images`);
      setImages(res.data);
      if (res.data.length > 0 && currentIndex >= res.data.length) {
        setCurrentIndex(0);
      }
    } catch (err) {
      console.error("Failed to fetch images", err);
    }
  };

  const fetchConfig = async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/config`);
      setConfig(res.data);
      if (res.data.source_dir) fetchImages();
    } catch (err) {
      console.error("Failed to fetch config", err);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/stats`);
      setStats(res.data);
    } catch (err) {
      console.error("Failed to fetch stats", err);
    }
  };

  useEffect(() => {
    fetchConfig();
    fetchStats();
  }, []);

  const handleClassify = async (label: 'clean' | 'noise') => {
    if (images.length === 0) return;
    const filename = images[currentIndex];
    try {
      await axios.post(`${API_BASE}/api/classify`, { filename, label });
      await fetchStats();
      await fetchImages();
      setZoom(1);
      setOffset({ x: 0, y: 0 });
    } catch (err) {
      alert("Classification failed: " + (err as any).response?.data?.detail || "Unknown error");
    }
  };

  const handleUndo = async () => {
    try {
      await axios.post(`${API_BASE}/api/undo`);
      await fetchStats();
      await fetchImages();
    } catch (err) {
      alert("Undo failed: " + (err as any).response?.data?.detail || "Unknown error");
    }
  };

  const handleExport = async (format: 'csv' | 'json') => {
    try {
      const res = await axios.get(`${API_BASE}/api/export?format=${format}`);
      if (res.data.file) {
        alert(`Report exported to ${res.data.file}`);
      } else {
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(res.data));
        const downloadAnchorNode = document.createElement('a');
        downloadAnchorNode.setAttribute("href", dataStr);
        downloadAnchorNode.setAttribute("download", `report.${format}`);
        document.body.appendChild(downloadAnchorNode);
        downloadAnchorNode.click();
        downloadAnchorNode.remove();
      }
    } catch (err) {
      alert("Export failed");
    }
  };

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (showConfig) return;
    if (e.key === '1') handleClassify('clean');
    if (e.key === '2') handleClassify('noise');
    if (e.key === 'z' && (e.ctrlKey || e.metaKey)) handleUndo();
    if (e.key === 'ArrowRight') setCurrentIndex(prev => (prev + 1) % images.length);
    if (e.key === 'ArrowLeft') setCurrentIndex(prev => (prev - 1 + images.length) % images.length);
  }, [images, currentIndex, showConfig]);

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  const handleWheel = (e: React.WheelEvent) => {
    const delta = e.deltaY > 0 ? -0.1 : 0.1;
    setZoom(prev => Math.min(Math.max(0.1, prev + delta), 5));
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setDragStart({ x: e.clientX - offset.x, y: e.clientY - offset.y });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    setOffset({
      x: e.clientX - dragStart.x,
      y: e.clientY - dragStart.y
    });
  };

  const handleMouseUp = () => setIsDragging(false);

  return (
    <div className="flex flex-col h-screen bg-zinc-950 text-zinc-100 overflow-hidden font-sans">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 bg-zinc-900 border-b border-zinc-800">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-indigo-600 rounded-lg">
            <FolderOpen className="w-5 h-5 text-white" />
          </div>
          <h1 className="text-xl font-bold tracking-tight">Image Classifier</h1>
        </div>
        
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-4 text-sm font-medium">
            <div className="flex flex-col items-center">
              <span className="text-zinc-500 uppercase text-[10px] tracking-wider">Clean</span>
              <span className="text-emerald-500">{stats.clean}</span>
            </div>
            <div className="w-px h-6 bg-zinc-800" />
            <div className="flex flex-col items-center">
              <span className="text-zinc-500 uppercase text-[10px] tracking-wider">Noise</span>
              <span className="text-rose-500">{stats.noise}</span>
            </div>
            <div className="w-px h-6 bg-zinc-800" />
            <div className="flex flex-col items-center">
              <span className="text-zinc-500 uppercase text-[10px] tracking-wider">Total</span>
              <span>{stats.total}</span>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <button 
              onClick={() => handleExport('csv')}
              className="p-2 hover:bg-zinc-800 rounded-full transition-colors"
              title="Export CSV"
            >
              <Download className="w-5 h-5" />
            </button>
            <button 
              onClick={() => setShowConfig(true)}
              className="p-2 hover:bg-zinc-800 rounded-full transition-colors"
              title="Settings"
            >
              <Settings className="w-5 h-5" />
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 relative flex items-center justify-center bg-zinc-950">
        {images.length > 0 ? (
          <div 
            className="relative w-full h-full flex items-center justify-center overflow-hidden cursor-move"
            onWheel={handleWheel}
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
            onMouseLeave={handleMouseUp}
          >
            <img 
              src={`${API_BASE}/api/image/${images[currentIndex]}?t=${Date.now()}`}
              alt="Current image"
              className="max-w-none transition-transform duration-75 ease-out select-none pointer-events-none"
              style={{
                transform: `translate(${offset.x}px, ${offset.y}px) scale(${zoom})`,
              }}
            />
            
            {/* Navigation Arrows */}
            <button 
              onClick={() => setCurrentIndex(prev => (prev - 1 + images.length) % images.length)}
              className="absolute left-6 p-3 bg-zinc-900/50 hover:bg-zinc-900 rounded-full backdrop-blur-md transition-all border border-white/5"
            >
              <ChevronLeft className="w-6 h-6" />
            </button>
            <button 
              onClick={() => setCurrentIndex(prev => (prev + 1) % images.length)}
              className="absolute right-6 p-3 bg-zinc-900/50 hover:bg-zinc-900 rounded-full backdrop-blur-md transition-all border border-white/5"
            >
              <ChevronRight className="w-6 h-6" />
            </button>

            {/* Image Info Overlay */}
            <div className="absolute bottom-6 left-1/2 -translate-x-1/2 px-4 py-2 bg-zinc-900/80 backdrop-blur-md rounded-full border border-white/5 text-xs text-zinc-400">
              {images[currentIndex]} ({currentIndex + 1} / {images.length})
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-4 text-zinc-500">
            <div className="p-6 bg-zinc-900 rounded-2xl border border-zinc-800">
              <FolderOpen className="w-12 h-12 mb-2 mx-auto opacity-20" />
              <p className="text-center">No images found in source directory.</p>
              <button 
                onClick={() => setShowConfig(true)}
                className="mt-4 w-full px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors text-sm font-medium"
              >
                Configure Folders
              </button>
            </div>
          </div>
        )}

        {/* Zoom Controls */}
        <div className="absolute top-6 right-6 flex flex-col gap-2">
          <button onClick={() => setZoom(z => Math.min(5, z + 0.2))} className="p-2 bg-zinc-900/50 hover:bg-zinc-900 rounded-lg backdrop-blur-md border border-white/5"><ZoomIn className="w-5 h-5" /></button>
          <button onClick={() => setZoom(z => Math.max(0.1, z - 0.2))} className="p-2 bg-zinc-900/50 hover:bg-zinc-900 rounded-lg backdrop-blur-md border border-white/5"><ZoomOut className="w-5 h-5" /></button>
          <button onClick={() => {setZoom(1); setOffset({x:0, y:0})}} className="p-2 bg-zinc-900/50 hover:bg-zinc-900 rounded-lg backdrop-blur-md border border-white/5"><Maximize2 className="w-5 h-5" /></button>
        </div>
      </main>

      {/* Footer Controls */}
      <footer className="p-6 bg-zinc-900 border-t border-zinc-800 flex items-center justify-between">
        <button 
          onClick={handleUndo}
          className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-zinc-400 hover:text-zinc-100 hover:bg-zinc-800 rounded-lg transition-all"
        >
          <Undo2 className="w-4 h-4" />
          Undo (Ctrl+Z)
        </button>

        <div className="flex items-center gap-4">
          <button 
            onClick={() => handleClassify('noise')}
            className="group flex items-center gap-3 px-8 py-3 bg-rose-500/10 hover:bg-rose-500 text-rose-500 hover:text-white rounded-xl border border-rose-500/20 transition-all font-bold"
          >
            <XCircle className="w-6 h-6" />
            <span>NOISE [2]</span>
          </button>
          
          <button 
            onClick={() => handleClassify('clean')}
            className="group flex items-center gap-3 px-8 py-3 bg-emerald-500/10 hover:bg-emerald-500 text-emerald-500 hover:text-white rounded-xl border border-emerald-500/20 transition-all font-bold"
          >
            <CheckCircle2 className="w-6 h-6" />
            <span>CLEAN [1]</span>
          </button>
        </div>

        <div className="w-[120px]" /> {/* Spacer for balance */}
      </footer>

      {/* Config Modal */}
      {showConfig && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-black/60 backdrop-blur-sm">
          <div className="w-full max-w-md bg-zinc-900 rounded-2xl border border-zinc-800 shadow-2xl overflow-hidden">
            <div className="px-6 py-4 border-b border-zinc-800 flex items-center justify-between">
              <h2 className="text-lg font-bold">Configuration</h2>
              <button onClick={() => setShowConfig(false)} className="text-zinc-500 hover:text-white">&times;</button>
            </div>
            <div className="p-6 space-y-4">
              <div>
                <label className="block text-xs font-bold text-zinc-500 uppercase tracking-wider mb-2">Source Folder</label>
                <input 
                  type="text" 
                  value={config.source_dir}
                  onChange={e => setConfig({...config, source_dir: e.target.value})}
                  className="w-full px-4 py-2 bg-zinc-950 border border-zinc-800 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none transition-all"
                  placeholder="C:\Images\Input"
                />
              </div>
              <div>
                <label className="block text-xs font-bold text-zinc-500 uppercase tracking-wider mb-2">Clean Folder</label>
                <input 
                  type="text" 
                  value={config.clean_dir}
                  onChange={e => setConfig({...config, clean_dir: e.target.value})}
                  className="w-full px-4 py-2 bg-zinc-950 border border-zinc-800 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none transition-all"
                  placeholder="C:\Images\Clean"
                />
              </div>
              <div>
                <label className="block text-xs font-bold text-zinc-500 uppercase tracking-wider mb-2">Noise Folder</label>
                <input 
                  type="text" 
                  value={config.noise_dir}
                  onChange={e => setConfig({...config, noise_dir: e.target.value})}
                  className="w-full px-4 py-2 bg-zinc-950 border border-zinc-800 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none transition-all"
                  placeholder="C:\Images\Noise"
                />
              </div>
            </div>
            <div className="p-6 bg-zinc-950/50 border-t border-zinc-800 flex gap-3">
              <button 
                onClick={() => setShowConfig(false)}
                className="flex-1 px-4 py-2 text-zinc-400 hover:text-white font-medium transition-colors"
              >
                Cancel
              </button>
              <button 
                onClick={async () => {
                  await axios.post(`${API_BASE}/api/config`, config);
                  setShowConfig(false);
                  fetchImages();
                }}
                className="flex-1 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors"
              >
                Save Settings
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
