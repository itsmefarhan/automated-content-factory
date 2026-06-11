'use client';
import { useState } from 'react';

export default function ContentFactoryDashboard() {
  const [topic, setTopic] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<'newsletter' | 'twitter' | 'linkedin' | 'video'>('newsletter');

  const handleGenerate = async () => {
    if (!topic) return;
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/generate-content', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic }),
      });
      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error("Error running the content engine", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-900 text-slate-100 p-8">
      <div className="max-w-5xl mx-auto">
        <header className="mb-10 text-center">
          <h1 className="text-4xl font-extrabold tracking-tight bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
            Automated Content Factory
          </h1>
          <p className="text-slate-400 mt-2">Turn a single niche topic into a comprehensive cross-platform strategy</p>
        </header>

        {/* Input Control */}
        <div className="flex gap-4 mb-8 bg-slate-800 p-4 rounded-xl border border-slate-700">
          <input
            type="text"
            className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-cyan-500 text-slate-200"
            placeholder="e.g., Agentic AI in FinTech, Next.js 15 Server Actions..."
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            disabled={loading}
          />
          <button
            onClick={handleGenerate}
            disabled={loading}
            className="bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-600 hover:to-blue-700 font-semibold px-6 py-2 rounded-lg transition-all disabled:opacity-50"
          >
            {loading ? 'Engine Running...' : 'Launch Factory'}
          </button>
        </div>

        {loading && (
          <div className="text-center my-12 animate-pulse space-y-2">
            <p className="text-cyan-400 font-mono">🤖 Factory Agents are collaborating...</p>
            <p className="text-xs text-slate-500">Hunter gathering sources → Editor compiling newsletter → Social Media Manager formatting variants</p>
          </div>
        )}

        {/* Output Workspaces */}
        {result && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Sources & Meta */}
            <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 h-fit">
              <h3 className="text-lg font-bold mb-4 text-cyan-400">Verified Sources Used</h3>
              <ul className="space-y-3 text-sm">
                {result.sources?.map((src: any, idx: number) => (
                  <li key={idx} className="bg-slate-950 p-3 rounded border border-slate-800 hover:border-slate-700 transition">
                    <a href={src.url} target="_blank" rel="noreferrer" className="block text-slate-300 hover:text-cyan-400 font-medium line-clamp-2">
                      {src.title}
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            {/* Generated Assets Display */}
            <div className="md:col-span-2 bg-slate-800 rounded-xl border border-slate-700 overflow-hidden">
              <div className="flex border-b border-slate-700 bg-slate-850">
                {(['newsletter', 'twitter', 'linkedin', 'video'] as const).map((tab) => (
                  <button
                    key={tab}
                    onClick={() => setActiveTab(tab)}
                    className={`flex-1 py-3 font-semibold text-sm capitalize transition-all ${activeTab === tab ? 'bg-slate-800 text-cyan-400 border-b-2 border-cyan-400' : 'text-slate-400 hover:bg-slate-750'
                      }`}
                  >
                    {tab === 'video' ? 'Video Script' : tab === 'twitter' ? 'X Thread' : tab}
                  </button>
                ))}
              </div>

              <div className="p-6 whitespace-pre-wrap font-sans text-slate-300 leading-relaxed max-h-[500px] overflow-y-auto">
                {activeTab === 'newsletter' && result.newsletter}
                {activeTab === 'twitter' && result.social_assets?.twitter_thread}
                {activeTab === 'linkedin' && result.social_assets?.linkedin_post}
                {activeTab === 'video' && result.social_assets?.video_script}
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}