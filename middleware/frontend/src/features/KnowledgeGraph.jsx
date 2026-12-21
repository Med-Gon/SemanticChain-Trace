import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ForceGraph2D from 'react-force-graph-2d';
import { Maximize2, ZoomIn, ZoomOut, Database, Share2 } from 'lucide-react';
import { motion } from 'framer-motion';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const KnowledgeGraphView = () => {
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    const [loading, setLoading] = useState(true);
    const fgRef = useRef();

    useEffect(() => {
        const fetchGraph = async () => {
            try {
                const res = await axios.get(`${API_BASE_URL}/trace/graph`);
                // Formatage des données pour le graphe
                setGraphData(res.data);
            } catch (err) { console.error(err); }
            finally { setLoading(false); }
        };
        fetchGraph();
    }, []);

    return (
        <div className="space-y-8 h-full flex flex-col">
            <header className="flex items-center justify-between">
                <div>
                    <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Graphe de Connaissances</h2>
                    <p className="text-slate-400 text-lg font-medium">Exploration interactive des relations sémantiques.</p>
                </div>
                <div className="flex gap-3">
                    <button className="p-3 bg-white border border-slate-100 rounded-2xl text-slate-400 hover:text-strawberry-500 transition-all">
                        <Share2 className="w-5 h-5" />
                    </button>
                    <button className="p-3 bg-white border border-slate-100 rounded-2xl text-slate-400 hover:text-strawberry-500 transition-all">
                        <Maximize2 className="w-5 h-5" />
                    </button>
                </div>
            </header>

            <div className="flex-1 min-h-[600px] relative rounded-[40px] overflow-hidden border-2 border-slate-50 bg-slate-50/20 shadow-inner">
                {loading ? (
                    <div className="absolute inset-0 flex items-center justify-center bg-white/50 backdrop-blur-md z-10">
                        <div className="flex flex-col items-center gap-4">
                            <div className="w-12 h-12 border-4 border-strawberry-100 border-t-strawberry-500 rounded-full animate-spin" />
                            <span className="text-sm font-black text-slate-400 uppercase tracking-widest">Calcul du Graphe...</span>
                        </div>
                    </div>
                ) : (
                    <ForceGraph2D
                        ref={fgRef}
                        graphData={graphData}
                        nodeLabel="label"
                        nodeAutoColorBy="label"
                        linkDirectionalArrowLength={3.5}
                        linkDirectionalArrowRelPos={1}
                        linkCurvature={0.25}
                        nodeCanvasObject={(node, ctx, globalScale) => {
                            const label = node.label;
                            const fontSize = 12 / globalScale;
                            ctx.font = `${fontSize}px Outfit`;
                            const textWidth = ctx.measureText(label).width;
                            const bckgDimensions = [textWidth, fontSize].map(n => n + fontSize * 0.5);

                            ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
                            ctx.fillRect(node.x - bckgDimensions[0] / 2, node.y - bckgDimensions[1] / 2, ...bckgDimensions);

                            ctx.textAlign = 'center';
                            ctx.textBaseline = 'middle';
                            ctx.fillStyle = node.color;
                            ctx.fillText(label, node.x, node.y);

                            node.__bckgDimensions = bckgDimensions;
                        }}
                    />
                )}

                {/* Floating Controls */}
                <div className="absolute bottom-8 right-8 flex flex-col gap-3">
                    <button onClick={() => fgRef.current.zoomToFit(400)} className="p-4 bg-white shadow-xl rounded-2xl text-slate-900 border border-slate-50 hover:scale-110 transition-all">
                        <Database className="w-6 h-6" />
                    </button>
                    <button onClick={() => fgRef.current.zoomIn()} className="p-4 bg-white shadow-xl rounded-2xl text-slate-900 border border-slate-50 hover:scale-110 transition-all">
                        <ZoomIn className="w-6 h-6" />
                    </button>
                    <button onClick={() => fgRef.current.zoomOut()} className="p-4 bg-white shadow-xl rounded-2xl text-slate-900 border border-slate-50 hover:scale-110 transition-all">
                        <ZoomOut className="w-6 h-6" />
                    </button>
                </div>
            </div>
        </div>
    );
};

export default KnowledgeGraphView;
