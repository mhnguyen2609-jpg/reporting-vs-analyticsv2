
import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { LayoutDashboard, Package, FileText, Settings, RefreshCw, AlertCircle } from 'lucide-react';

// API Base URL (Dev)
const API_URL = "http://localhost:8000/api/projects";

const DashboardOverview = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const fetchData = async () => {
        setLoading(true);
        try {
            const response = await axios.get(`${API_URL}/overview`);
            setData(response.data);
            setError(null);
        } catch (err) {
            console.error(err);
            setError("Failed to load data. Ensure backend is running.");
            // Fallback/Mock Data for demo if backend offline
            setData({
                SHOP: { DK: 43, TT: 4, Ordered: 38, Extra: 0, Reduced: 0 },
                CNC: { DK: 1930, TT: 294 },
                VAN: { DK: 240, TT: 240 },
                VT: { DK: 33, TT: 33 } // Example
            });
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    // Helper to calculate %
    const calcPct = (n, d) => {
        if (!d || d === 0) return "0.0%";
        return `${(n / d * 100).toFixed(1)}%`;
    };

    if (loading) return <div className="p-8 text-center">Loading Dashboard...</div>;

    // Destructure Data
    const { SHOP, CNC, VAN } = data || {};

    // Calculate SHOP Total Actual
    const shopTotalActual = (SHOP?.TT || 0) + (SHOP?.Ordered || 0) + (SHOP?.Extra || 0) + (SHOP?.Reduced || 0);

    return (
        <div className="flex h-screen bg-black text-slate-100 font-sans">
            {/* Sidebar */}
            <aside className="w-64 bg-surface border-r border-slate-700 flex flex-col">
                <div className="p-6 border-b border-slate-700">
                    <h1 className="text-xl font-bold text-primary">LIFE REPORT</h1>
                </div>
                <nav className="flex-1 p-4 space-y-2">
                    <NavItem icon={<LayoutDashboard size={20} />} label="Tổng quan" active />
                    <NavItem icon={<Package size={20} />} label="Sản phẩm" />
                    <NavItem icon={<FileText size={20} />} label="Hợp đồng" />
                    <NavItem icon={<Settings size={20} />} label="Cài đặt" />
                </nav>
                <div className="p-4 border-t border-slate-700">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold">A</div>
                        <div>
                            <p className="text-sm font-medium">Admin User</p>
                            <p className="text-xs text-slate-400">Online</p>
                        </div>
                    </div>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-auto">
                <header className="h-16 border-b border-slate-800 flex items-center justify-between px-8 bg-black/50 backdrop-blur sticky top-0 z-10">
                    <h2 className="text-lg font-semibold">Project Overview</h2>
                    <button
                        onClick={fetchData}
                        className="flex items-center gap-2 px-4 py-2 bg-primary hover:bg-blue-600 rounded transition text-sm font-medium"
                    >
                        <RefreshCw size={16} /> LÀM MỚI DỮ LIỆU
                    </button>
                </header>

                <div className="p-8">
                    {error && (
                        <div className="mb-6 p-4 bg-red-900/20 border border-red-500/50 rounded flex items-center gap-3 text-red-200">
                            <AlertCircle size={20} />
                            {error}
                        </div>
                    )}

                    {/* Table */}
                    <div className="bg-surface rounded-lg border border-slate-700 overflow-hidden">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="bg-slate-800 text-slate-300 text-sm uppercase tracking-wider">
                                    <th className="p-4 border-b border-slate-700">Category</th>
                                    <th className="p-4 border-b border-slate-700">DK (Dự Kiến)</th>
                                    <th className="p-4 border-b border-slate-700">TT (Thực Tế)</th>
                                    <th className="p-4 border-b border-slate-700">Ordered</th>
                                    <th className="p-4 border-b border-slate-700">Extra</th>
                                    <th className="p-4 border-b border-slate-700">Reduced</th>
                                    <th className="p-4 border-b border-slate-700">% Complete</th>
                                    <th className="p-4 border-b border-slate-700">Ghi chú</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-700 text-sm">
                                {/* CAD ROW */}
                                <tr className="hover:bg-slate-700/50 transition">
                                    <td className="p-4 font-medium text-blue-300">CAD (Shop)</td>
                                    <td className="p-4">{SHOP?.DK}</td>
                                    <td className="p-4">{SHOP?.TT}</td>
                                    <td className="p-4">{SHOP?.Ordered}</td>
                                    <td className="p-4">{SHOP?.Extra}</td>
                                    <td className="p-4">{SHOP?.Reduced}</td>
                                    <td className="p-4">
                                        <Badge pct={calcPct(shopTotalActual, SHOP?.DK)} />
                                    </td>
                                    <td className="p-4 text-slate-400">Unique Items</td>
                                </tr>

                                {/* CNC ROW */}
                                <tr className="hover:bg-slate-700/50 transition">
                                    <td className="p-4 font-medium text-orange-300">CNC (SX)</td>
                                    <td className="p-4">{CNC?.DK?.toLocaleString()}</td>
                                    <td className="p-4">{CNC?.TT?.toLocaleString()}</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4">
                                        <Badge pct={calcPct(CNC?.TT, CNC?.DK)} />
                                    </td>
                                    <td className="p-4 text-slate-400">Exclude _PROCESSED</td>
                                </tr>

                                {/* VAN ROW */}
                                <tr className="hover:bg-slate-700/50 transition">
                                    <td className="p-4 font-medium text-yellow-300">VÁN (tấm)</td>
                                    <td className="p-4">{VAN?.DK?.toLocaleString()}</td>
                                    <td className="p-4">{VAN?.TT?.toLocaleString()}</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4 text-slate-600">-</td>
                                    <td className="p-4">
                                        <Badge pct={calcPct(VAN?.TT, VAN?.DK)} />
                                    </td>
                                    <td className="p-4 text-slate-400">Strict Naming</td>
                                </tr>

                            </tbody>
                        </table>
                    </div>
                </div>
            </main>
        </div>
    );
};

// Sub-components
const NavItem = ({ icon, label, active }) => (
    <div className={`flex items-center gap-3 px-4 py-3 rounded cursor-pointer transition ${active ? 'bg-primary text-white shadow shadow-blue-500/20' : 'hover:bg-slate-700 text-slate-300'}`}>
        {icon}
        <span className="font-medium text-sm">{label}</span>
    </div>
);

const Badge = ({ pct }) => {
    const val = parseFloat(pct);
    let color = "bg-slate-600";
    if (val >= 100) color = "bg-green-500";
    else if (val > 50) color = "bg-blue-500";
    else if (val > 0) color = "bg-yellow-500";

    return (
        <span className={`px-2 py-1 rounded text-xs font-bold text-white ${color}`}>
            {pct}
        </span>
    );
};

export default DashboardOverview;
