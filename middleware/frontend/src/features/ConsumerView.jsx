import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { ShieldCheck, Info, MapPin, Calendar, Leaf } from 'lucide-react';
import { motion } from 'framer-motion';

const ConsumerView = () => {
    const { batchId } = useParams();
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                // Simulation d'appel API pour obtenir les détails du lot
                // const res = await axios.get(`${API_BASE_URL}/trace/lot/${batchId}`);
                // setData(res.data);

                // MOCK DATA pour la démo
                setTimeout(() => {
                    setData({
                        batch_id: batchId || "STW-MOR-2026",
                        variety: "Sabrina",
                        origin: "Larache, Maroc",
                        harvest_date: "2026-05-15",
                        trust_score: 98.4,
                        path: [[35.15, -6.15], [35.5, -6.0], [35.7, -5.8]],
                        certificates: ["ONSSA", "GLOBALGAP"]
                    });
                    setLoading(false);
                }, 1000);
            } catch (err) { console.error(err); setLoading(false); }
        };
        fetchData();
    }, [batchId]);

    if (loading) return <div className="min-h-screen flex items-center justify-center">Loading Data...</div>;
    if (!data) return <div className="min-h-screen flex items-center justify-center">Lot introuvable.</div>;

    return (
        <div className="max-w-md mx-auto bg-white min-h-screen font-['Inter'] shadow-2xl relative overflow-hidden">
            {/* Header / Hero */}
            <div className="h-64 bg-strawberry-600 relative overflow-hidden">
                <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1464965211904-c72145313900?ixlib=rb-1.2.1&auto=format&fit=crop&w=1350&q=80')] bg-cover bg-center mix-blend-overlay opacity-60" />
                <div className="absolute inset-0 bg-gradient-to-t from-strawberry-600 to-transparent" />
                <div className="absolute bottom-6 left-6 text-white">
                    <div className="flex items-center gap-2 mb-2">
                        <Leaf className="w-5 h-5" />
                        <span className="text-[10px] font-black uppercase tracking-widest bg-white/20 px-2 py-1 rounded">Origine Maroc</span>
                    </div>
                    <h1 className="text-4xl font-black font-['Outfit']">{data.variety}</h1>
                    <p className="opacity-80 text-sm font-medium">{data.batch_id}</p>
                </div>
            </div>

            {/* Trust Meter */}
            <div className="px-6 -mt-8 relative z-10">
                <div className="bg-white rounded-3xl p-6 shadow-xl flex items-center justify-between border border-emerald-100">
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 rounded-full border-4 border-emerald-500 border-t-transparent animate-spin-slow flex items-center justify-center">
                            <ShieldCheck className="w-6 h-6 text-emerald-500 animate-pulse" />
                        </div>
                        <div>
                            <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Score de Confiance</div>
                            <div className="text-xl font-black text-emerald-600">{data.trust_score}%</div>
                        </div>
                    </div>
                    <Info className="w-5 h-5 text-slate-300" />
                </div>
            </div>

            {/* Trajectory Map (Leaflet) */}
            <div className="p-6 space-y-6">
                <div>
                    <h3 className="text-sm font-black text-slate-900 uppercase tracking-widest mb-4 flex items-center gap-2">
                        <MapPin className="w-4 h-4 text-strawberry-500" /> Trajet du Produit
                    </h3>
                    <div className="h-48 w-full rounded-3xl overflow-hidden border border-slate-100 shadow-sm">
                        <MapContainer center={[35.15, -6.15]} zoom={8} style={{ height: "100%", width: "100%" }} zoomControl={false}>
                            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
                            <Marker position={[35.15, -6.15]} />
                            <Polyline positions={data.path} color="#FF3366" />
                        </MapContainer>
                    </div>
                </div>

                {/* Timeline */}
                <div className="space-y-4">
                    <h3 className="text-sm font-black text-slate-900 uppercase tracking-widest flex items-center gap-2">
                        <Calendar className="w-4 h-4 text-strawberry-500" /> Histoire du Lot
                    </h3>
                    <div className="relative pl-8 space-y-8 before:absolute before:left-3 before:top-2 before:bottom-2 before:w-[2px] before:bg-slate-50">
                        <div className="relative">
                            <div className="absolute -left-8 w-6 h-6 bg-emerald-500 rounded-full border-4 border-white shadow-sm flex items-center justify-center">
                                <ShieldCheck className="w-3 h-3 text-white" />
                            </div>
                            <div className="font-bold text-slate-900 text-sm">Récolté le {data.harvest_date}</div>
                            <div className="text-xs text-slate-400 font-medium">Coopérative Larache — Validé par Audit AI</div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Footer */}
            <div className="p-8 bg-slate-50 mt-10 text-center">
                <p className="text-[10px] font-bold text-slate-300 uppercase tracking-[0.3em]">Propulsé par SemanticChain-Trace</p>
            </div>
        </div>
    );
};

export default ConsumerView;
