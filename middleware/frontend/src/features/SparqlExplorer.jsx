import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Search, Play, Database, FileCode, CheckCircle2, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const SparqlExplorer = () => {
    const [query, setQuery] = useState('SELECT ?type (count(?event) as ?nb) WHERE { ?event a ?type } GROUP BY ?type');
    const [results, setResults] = useState(null);
    const [templates, setTemplates] = useState({});
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchTemplates = async () => {
            try {
                const res = await axios.get(`${API_BASE_URL}/sparql/templates`);
                setTemplates(res.data);
            } catch (err) { console.error(err); }
        };
        fetchTemplates();
    }, []);

    const handleRunQuery = async () => {
        setLoading(true);
        setError(null);
        try {
            const res = await axios.post(`${API_BASE_URL}/sparql/query`, { query });
            setResults(res.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Erreur lors de la requête');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-8 max-w-7xl mx-auto">
            <header>
                <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Requêteur SPARQL</h2>
                <p className="text-slate-400 text-lg font-medium">Interrogez directement l'intelligence sémantique du graphe.</p>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Templates & Editor */}
                <div className="lg:col-span-12 space-y-4">
                    <div className="flex gap-4 overflow-x-auto pb-4 custom-scrollbar">
                        {Object.entries(templates).map(([key, q]) => (
                            <button
                                key={key}
                                onClick={() => setQuery(q)}
                                className="px-5 py-2.5 bg-slate-50 hover:bg-strawberry-50 text-slate-600 hover:text-strawberry-600 rounded-xl text-xs font-black uppercase tracking-widest border border-slate-100 transition-all flex-shrink-0"
                            >
                                {key.replace('_', ' ')}
                            </button>
                        ))}
                    </div>

                    <div className="relative rounded-[32px] overflow-hidden border-2 border-slate-50 bg-slate-900 shadow-2xl">
                        <div className="bg-slate-800 px-6 py-3 flex items-center justify-between border-b border-slate-700">
                            <div className="flex items-center gap-2">
                                <FileCode className="w-4 h-4 text-strawberry-400" />
                                <span className="text-[11px] font-black text-slate-400 uppercase tracking-widest">Query Editor (SPARQL 1.1)</span>
                            </div>
                            <button
                                onClick={handleRunQuery}
                                disabled={loading}
                                className="flex items-center gap-2 bg-strawberry-500 hover:bg-strawberry-600 text-white px-6 py-2 rounded-xl font-bold text-xs transition-all shadow-lg shadow-strawberry-500/20"
                            >
                                {loading ? 'Execution...' : <><Play className="w-4 h-4" /> Run Query</>}
                            </button>
                        </div>
                        <textarea
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            className="w-full bg-transparent text-emerald-400 font-mono p-8 h-48 focus:outline-none resize-none text-[15px]"
                            spellCheck="false"
                        />
                    </div>
                </div>

                {/* Results View */}
                <div className="lg:col-span-12">
                    {error && (
                        <div className="p-6 rounded-[24px] bg-red-50 border border-red-100 flex items-center gap-4 text-red-500">
                            <AlertCircle className="w-6 h-6" />
                            <span className="font-bold">{error}</span>
                        </div>
                    )}

                    {results && (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="bg-white rounded-[32px] border border-slate-50 shadow-sm overflow-hidden"
                        >
                            <div className="px-8 py-4 border-b border-slate-50 bg-slate-50/50 flex items-center justify-between">
                                <div className="flex items-center gap-2">
                                    <Database className="w-4 h-4 text-slate-400" />
                                    <span className="text-[11px] font-black text-slate-400 uppercase tracking-widest">Dataset Results</span>
                                </div>
                                <span className="text-[10px] font-black bg-emerald-50 text-emerald-600 px-3 py-1 rounded-full uppercase tracking-widest">
                                    {results.results.length} rows found
                                </span>
                            </div>
                            <div className="overflow-x-auto">
                                <table className="w-full text-left text-sm">
                                    <thead className="bg-white text-slate-400 uppercase tracking-widest font-black text-[10px]">
                                        <tr>
                                            {results.vars.map(v => (
                                                <th key={v} className="px-8 py-4">{v}</th>
                                            ))}
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-50">
                                        {results.results.map((row, i) => (
                                            <tr key={i} className="hover:bg-slate-50/20 transition-colors">
                                                {results.vars.map(v => (
                                                    <td key={v} className="px-8 py-4 font-semibold text-slate-600">{row[v]}</td>
                                                ))}
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </motion.div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default SparqlExplorer;
