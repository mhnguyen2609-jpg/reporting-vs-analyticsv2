import React, { useState, useEffect, useMemo } from 'react';
import { MemoryRouter, Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';
import './index.css';

// --- Components ---

const Sidebar = ({ isOpen, onToggle }) => {
    const location = useLocation();
    const [isRefreshing, setIsRefreshing] = useState(false);

    const handleRefresh = async () => {
        if (isRefreshing) return;
        setIsRefreshing(true);
        try {
            const res = await fetch('/api/projects/refresh', { method: 'POST' });
            if (!res.ok) {
                const text = await res.text();
                throw new Error(`${res.status} ${res.statusText} - ${text}`);
            }
            // Reload to fetch fresh data
            window.location.reload();
        } catch (err) {
            console.error(err);
            alert('Lỗi làm mới: ' + err.message);
            setIsRefreshing(false);
        }
    };

    const navItems = [
        { path: '/', icon: 'home', label: 'Tổng quan' },
        { path: '/details', icon: 'analytics', label: 'Chi tiết' },
        { path: '/timeline', icon: 'factory', label: 'Timeline' },
        { path: '/settings', icon: 'settings', label: 'Cài đặt' },
    ];

    return (
        <>
            {/* Overlay khi sidebar mở trên mobile */}
            {isOpen && (
                <div className="fixed inset-0 bg-black/50 z-40 lg:hidden" onClick={onToggle} />
            )}
            <aside className={`fixed inset-y-0 left-0 w-64 bg-sidebar-bg border-r border-brand-blue/30 text-white flex flex-col z-50 transition-transform duration-300 ease-in-out ${isOpen ? 'translate-x-0' : '-translate-x-full'}`}>
                <div className="px-6 py-6 flex items-center gap-4">
                    <button className="text-slate-400 hover:text-white" onClick={onToggle}>
                        <span className="material-symbols-outlined">menu</span>
                    </button>
                    <div className="flex items-center gap-2">
                        <span className="material-symbols-outlined text-brand-blue text-2xl" style={{ fontVariationSettings: "'FILL' 1" }}>shield</span>
                        <h1 className="text-brand-blue text-base font-bold tracking-wider uppercase">PMS CORE</h1>
                    </div>
                </div>
                {/* Navigation */}
                <div className="flex-1 py-4 overflow-y-auto">
                    <nav className="space-y-1">
                        {navItems.map((item) => {
                            const isActive = location.pathname === item.path;
                            return (
                                <Link
                                    key={item.path}
                                    to={item.path}
                                    className={`flex items-center gap-4 px-6 py-4 transition-colors ${isActive ? 'active-nav' : 'text-slate-400 hover:bg-slate-900/50 hover:text-white'}`}
                                >
                                    <span className="material-symbols-outlined text-[24px]">{item.icon}</span>
                                    <span className="text-sm font-medium">{item.label}</span>
                                </Link>
                            );
                        })}
                    </nav>
                </div>
                <div className="mt-auto border-t border-slate-800">
                    <div className="p-4 space-y-4">
                        <div className="px-2">
                            <button
                                onClick={handleRefresh}
                                disabled={isRefreshing}
                                className={`w-full py-2.5 bg-primary text-white text-[11px] font-bold uppercase tracking-widest rounded hover:bg-blue-600 transition-colors flex items-center justify-center gap-2 ${isRefreshing ? 'opacity-70 cursor-not-allowed' : ''}`}
                            >
                                <span className={`material-symbols-outlined text-base ${isRefreshing ? 'animate-spin' : ''}`}>refresh</span>
                                {isRefreshing ? 'ĐANG XỬ LÝ...' : 'LÀM MỚI DỮ LIỆU'}
                            </button>
                        </div>
                        <div className="flex items-center gap-3 px-2">
                            <div className="size-10 rounded-full bg-cover bg-center border border-slate-700 shrink-0" style={{ backgroundImage: "url('https://lh3.googleusercontent.com/aida-public/AB6AXuD070OVt-YCOsWSXc2miqQvmO0_yCGP8B1X3Pps_Gu9pQtHwnUnM4cblucYq_-xboiy1gma6BMa3rc8-lHpvVNzAurW_aF4yzp2jCqP3gI0eTETdvhsldEcqFwCayExV1Y5CWY3TJFDiRW3WNqrTfVsZ1c5e_RVL5f6O7W5i71IDzG1NwKUPkG_fJrxqUMFEsUmtY3MYffe-e3Vj005Ut_VtiX4iswieCdUph2QaVvexdQ2He_8uhU2vAA-GE5CTfdvXegD0M4ZWds')" }}></div>

                            <div className="flex-1 overflow-hidden">
                                <p className="text-[13px] font-bold text-white truncate">Admin User</p>
                                <p className="text-[10px] text-slate-500 truncate font-semibold tracking-tight uppercase">QUẢN TRỊ VIÊN</p>
                            </div>
                        </div>
                        <a className="flex items-center gap-4 px-2 py-2 text-slate-400 hover:text-white transition-colors" href="#">
                            <span className="material-symbols-outlined text-[22px]">logout</span>
                            <span className="text-sm font-medium">Đăng xuất</span>
                        </a>
                    </div>
                </div>
            </aside>
        </>
    );
};

const Footer = () => (
    <footer className="mt-auto p-8 border-t border-slate-900 text-center">
        <p className="text-[10px] text-slate-600 uppercase tracking-[0.2em]">Internal Enterprise Production Control • PMS CORE v2.4.1</p>
    </footer>
);


// --- Pages ---


const COLUMNS = [
    { key: 'id', label: 'Mã hợp đồng - Tên khách hàng', width: 'w-[180px]' },
    { key: 'sp', label: 'Mã SP', width: 'w-[80px]' },
    { key: 'name', label: 'Tên SP', width: 'w-[100px]' },
    { key: 'item', label: 'Tên hàng', width: 'w-[120px]' },
    { key: 'mahieu', label: 'Mã hiệu', width: 'w-[80px]' },
    { key: 'size', label: 'Kích thước', width: 'w-[80px]' },
    { key: 'unit', label: 'Đơn vị', width: 'w-[60px]' },
    { key: 'qty', label: 'Số lượng', width: 'w-[70px]' }, // Virtual key for grouping
    { key: 'time', label: 'Thời gian', width: 'w-[160px]' }, // Virtual key for grouping
    { key: 'note', label: 'Ghi chú', width: '' },
];

const FilterHeader = ({ col, filters, setFilters, activeFilter, setActiveFilter, sortConfig, onSort, rowSpan }) => {
    const isOpen = activeFilter === col.key;
    const hasValue = filters[col.key] && filters[col.key].length > 0;
    const isSorted = sortConfig.key === col.key;
    const sortIcon = isSorted ? (sortConfig.dir === 'asc' ? 'arrow_upward' : 'arrow_downward') : '';

    return (
        <th className={`${col.width} text-left py-2 px-4 border-r border-table-border relative`} rowSpan={rowSpan}>
            <div className="flex items-center justify-between gap-1">
                <span
                    className={`cursor-pointer hover:text-brand-blue transition-colors select-none flex items-center gap-1 ${isSorted ? 'text-brand-blue' : ''}`}
                    onClick={() => onSort(col.key)}
                >
                    {col.label}
                    {isSorted && <span className="material-symbols-outlined text-[14px]">{sortIcon}</span>}
                </span>
                <span
                    className={`material-symbols-outlined header-filter-icon ${hasValue ? '!opacity-100 !text-brand-blue' : ''} ${isOpen ? '!opacity-100' : ''}`}
                    onClick={(e) => { e.stopPropagation(); setActiveFilter(isOpen ? null : col.key); }}
                    style={{ cursor: 'pointer' }}
                >filter_alt</span>
            </div>
            {isOpen && (
                <div className="absolute top-full left-0 right-0 z-50 mt-1 p-2 bg-slate-800 border border-slate-700 rounded shadow-lg shadow-black/50" onClick={(e) => e.stopPropagation()}>
                    <input
                        autoFocus
                        className="w-full bg-slate-900 border border-slate-600 rounded px-2 py-1 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-brand-blue"
                        placeholder={`Lọc ${col.label}...`}
                        value={filters[col.key] || ''}
                        onChange={(e) => setFilters(prev => ({ ...prev, [col.key]: e.target.value }))}
                    />
                    {hasValue && (
                        <button
                            className="mt-1 text-[9px] text-red-400 hover:text-red-300 uppercase tracking-wider"
                            onClick={() => setFilters(prev => ({ ...prev, [col.key]: '' }))}
                        >Xóa bộ lọc</button>
                    )}
                </div>
            )}
        </th>
    );
};

const DashboardOverview = ({ sidebarOpen, onToggleSidebar }) => {
    const [activeTab, setActiveTab] = useState('project');

    // Project Data State (array of projects)
    const [projectData, setProjectData] = useState([]);
    const [projectLoading, setProjectLoading] = useState(false);
    const [projectError, setProjectError] = useState(null);
    const [projectSearch, setProjectSearch] = useState('');
    const [projectCategoryFilter, setProjectCategoryFilter] = useState('');
    const [projectStatusFilter, setProjectStatusFilter] = useState('');

    // Product Data State
    const [productData, setProductData] = useState([]);
    const [productLoading, setProductLoading] = useState(false);
    const [productError, setProductError] = useState(null);
    const [filters, setFilters] = useState({});
    const [activeFilter, setActiveFilter] = useState(null);
    const [globalSearch, setGlobalSearch] = useState('');
    const [categoryFilter, setCategoryFilter] = useState('');
    const [sortConfig, setSortConfig] = useState({ key: null, dir: 'asc' });

    const navigate = useNavigate();

    // Fetch ALL Project Overview Data
    useEffect(() => {
        if (activeTab === 'project' && projectData.length === 0) {
            setProjectLoading(true);
            fetch('/api/projects/overview')
                .then(res => {
                    if (!res.ok) throw new Error('Network response was not ok');
                    return res.json();
                })
                .then(data => {
                    setProjectData(data.projects || []);
                    setProjectLoading(false);
                })
                .catch(err => {
                    setProjectError(err.message);
                    setProjectLoading(false);
                });
        }
    }, [activeTab]);

    // Fetch Product Log Data
    // Fetch Product Log Data
    useEffect(() => {
        if (activeTab === 'product') {
            setProductLoading(true);
            setProductData([]);
            // Fetch all products since project selector is removed
            const url = '/api/projects/details';
            fetch(url)
                .then(res => {
                    if (!res.ok) throw new Error('Network response was not ok');
                    return res.json();
                })
                .then(json => {
                    setProductData(json);
                    setProductLoading(false);
                })
                .catch(err => {
                    setProductError(err.message);
                    setProductLoading(false);
                });
        }
    }, [activeTab]);

    // Close filter dropdown when clicking outside
    useEffect(() => {
        const handleClick = () => setActiveFilter(null);
        document.addEventListener('click', handleClick);
        return () => document.removeEventListener('click', handleClick);
    }, []);

    // Helper to safely access nested data from a project object
    const getVal = (proj, path, defaultVal = '-') => {
        if (!proj) return defaultVal;
        return path.split('.').reduce((acc, part) => acc && acc[part], proj) ?? defaultVal;
    };

    // % color helper
    const pctClass = (val) => {
        const n = parseFloat(val);
        if (isNaN(n) || n === 0) return '';
        if (n > 0 && n < 100) return 'bg-red-600/80 text-white';
        if (n === 100) return 'bg-blue-600/80 text-white';
        if (n > 100) return 'bg-orange-500/80 text-white';
        return '';
    };

    // Filter project data (search only; status filter is applied per-row in rendering)
    const filteredProjectData = useMemo(() => {
        if (!projectData.length) return [];
        let filtered = projectData;
        if (projectSearch.trim()) {
            const q = projectSearch.trim().toLowerCase();
            filtered = filtered.filter(p => (p.contract_id || '').toLowerCase().includes(q));
        }
        return filtered;
    }, [projectData, projectSearch]);

    // Helper: check if a single row passes the status filter
    const rowPassesStatusFilter = (pctVal, dkVal) => {
        if (!projectStatusFilter) return true;
        const dk = parseFloat(dkVal);
        const pct = parseFloat(pctVal ?? 0);
        if (isNaN(dk) || dk <= 0) {
            // N/A category (no planned volume) → only show in "0%" filter
            return projectStatusFilter === '0';
        }
        switch (projectStatusFilter) {
            case '0': return pct === 0;
            case '1-99': return pct > 0 && pct < 100;
            case '100': return pct >= 100 && pct <= 100;
            case '>100': return pct > 100;
            default: return true;
        }
    };

    // Filter Product Data
    const filteredProductData = productData.filter(row => {
        // Global search (supports multiple values separated by comma)
        if (globalSearch) {
            const terms = globalSearch.split(',').map(t => t.trim().toLowerCase()).filter(t => t);
            if (terms.length > 0) {
                const rowText = Object.values(row).map(v => String(v).toLowerCase()).join(' ');
                const match = terms.some(term => rowText.includes(term));
                if (!match) return false;
            }
        }

        // Category Filter
        if (categoryFilter) {
            const cat = String(row.category || '').toUpperCase();
            if (categoryFilter === 'Shop' && !cat.includes('SHOP')) return false;
            if (categoryFilter === 'Vật tư' && !cat.includes('VT')) return false;
            if (categoryFilter === 'Ván' && !cat.includes('VAN')) return false;
            if (categoryFilter === 'CNC' && !cat.includes('NESTING') && !cat.includes('CAT')) return false;
        }

        // Column filters
        for (const [key, value] of Object.entries(filters)) {
            if (value && !String(row[key]).toLowerCase().includes(value.toLowerCase())) {
                return false;
            }
        }
        return true;
    });

    // Group Product Data
    const groupedProductData = useMemo(() => {
        const groups = {};

        filteredProductData.forEach(row => {
            // Create unique key based on grouping criteria
            const key = `${row.id}|${row.sp}|${row.name}|${row.mahieu}|${row.size}`;

            if (!groups[key]) {
                groups[key] = {
                    ...row,
                    qty_nhap: 0,
                    qty_xuat: 0,
                    time_nhap: new Set(),
                    time_xuat: new Set(),
                    notes: new Set()
                };
            }

            // Classification Logic
            const cat = String(row.category || '').toUpperCase();
            const isNhap = cat.includes('NHAP') || cat.includes('SHOP') || cat.includes('NESTING');
            const isXuat = cat.includes('XUAT') || cat.includes('CAT');

            // Aggregate Qty
            const qty = parseFloat(row.qty) || 0;
            if (isNhap) groups[key].qty_nhap += qty;
            if (isXuat) groups[key].qty_xuat += qty;

            // Aggregate Time
            if (row.time) {
                if (isNhap) groups[key].time_nhap.add(row.time);
                if (isXuat) groups[key].time_xuat.add(row.time);
            }

            // Aggregate Notes
            if (row.note) groups[key].notes.add(row.note);
        });

        // Convert back to array
        return Object.values(groups).map(g => ({
            ...g,
            time_nhap: Array.from(g.time_nhap).join('\n'),
            time_xuat: Array.from(g.time_xuat).join('\n'),
            note: Array.from(g.notes).join('\n')
        }));
    }, [filteredProductData]);

    // Sort Product Data
    const sortedProductData = [...groupedProductData].sort((a, b) => {
        if (!sortConfig.key) return 0;
        const aVal = String(a[sortConfig.key]).toLowerCase();
        const bVal = String(b[sortConfig.key]).toLowerCase();
        if (aVal < bVal) return sortConfig.dir === 'asc' ? -1 : 1;
        if (aVal > bVal) return sortConfig.dir === 'asc' ? 1 : -1;
        return 0;
    });

    const handleSort = (key) => {
        setSortConfig(prev => ({
            key,
            dir: prev.key === key && prev.dir === 'asc' ? 'desc' : 'asc'
        }));
    };

    const activeFilterCount = Object.values(filters).filter(v => v && v.length > 0).length;

    if (projectLoading && activeTab === 'project' && projectData.length === 0) return <div className="flex-1 ml-64 flex items-center justify-center text-white">Loading Project Data...</div>;

    return (
        <div className={`flex-1 flex flex-col min-h-screen bg-pure-black transition-[margin] duration-300 ease-in-out overflow-x-hidden overflow-y-scroll ${sidebarOpen ? 'ml-64' : 'ml-0'}`}>
            <header className="sticky top-0 z-40 bg-pure-black/90 backdrop-blur-md border-b border-slate-800 px-8 py-4 flex items-center justify-between">
                <div className="flex items-center gap-6">
                    {!sidebarOpen && (
                        <button className="text-slate-400 hover:text-white mr-2" onClick={onToggleSidebar}>
                            <span className="material-symbols-outlined">menu</span>
                        </button>
                    )}
                    <h2 className="text-xl font-bold tracking-tight text-white whitespace-nowrap uppercase">
                        {activeTab === 'project' ? 'Thống kê dự án' : (activeTab === 'product' ? 'Thống kê chi tiết' : 'System Health')}
                    </h2>
                </div>
                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                        <span className="size-2 bg-green-500 rounded-full animate-pulse"></span>
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">HỆ THỐNG TRỰC TUYẾN</span>
                    </div>
                </div>
            </header>

            {/* Sticky Tabs & Controls Bar */}
            <div className="px-8 mt-6 sticky top-0 z-10 max-w-full overflow-hidden border-b border-slate-800 h-[60px] flex items-end justify-between">
                <div className="flex gap-8 h-full items-end">
                    <button
                        onClick={() => setActiveTab('project')}
                        className={`pb-4 text-[11px] font-bold uppercase tracking-widest transition-colors ${activeTab === 'project' ? 'border-b-2 border-primary text-primary' : 'text-slate-500 hover:text-slate-300'}`}>
                        DỰ ÁN
                    </button>
                    <button
                        onClick={() => setActiveTab('product')}
                        className={`pb-4 text-[11px] font-bold uppercase tracking-widest transition-colors ${activeTab === 'product' ? 'border-b-2 border-primary text-primary' : 'text-slate-500 hover:text-slate-300'}`}>
                        SẢN PHẨM
                    </button>
                    <button
                        onClick={() => setActiveTab('health')}
                        className={`pb-4 text-[11px] font-bold uppercase tracking-widest transition-colors ${activeTab === 'health' ? 'border-b-2 border-primary text-primary' : 'text-slate-500 hover:text-slate-300'}`}>
                        SYSTEM HEALTH
                    </button>
                </div>

                {/* Product Controls (Only visible when Product tab is active) */}
                {activeTab === 'product' && (
                    <div className="flex items-center gap-3 pb-3 animate-in fade-in slide-in-from-right-4 duration-300">
                        {activeFilterCount > 0 && (
                            <button
                                className="p-1.5 hover:bg-slate-800 rounded text-red-400 flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest"
                                onClick={() => setFilters({})}
                            >
                                <span className="material-symbols-outlined text-base">close</span>
                                Xóa {activeFilterCount} bộ lọc
                            </button>
                        )}
                        <div className="relative">
                            <select
                                className="bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-3 pr-8 text-xs focus:ring-1 focus:ring-primary text-slate-200 outline-none appearance-none cursor-pointer hover:bg-slate-800/50 transition-colors"
                                value={categoryFilter}
                                onChange={(e) => setCategoryFilter(e.target.value)}
                            >
                                <option value="">Tất cả danh mục</option>
                                <option value="Shop">Shop</option>
                                <option value="Vật tư">Vật tư</option>
                                <option value="Ván">Ván</option>
                                <option value="CNC">CNC</option>
                            </select>
                            <span className="material-symbols-outlined absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 text-sm pointer-events-none">expand_more</span>
                        </div>
                        <div className="relative">
                            <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">search</span>
                            <input
                                className="w-64 bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-10 pr-4 text-xs focus:ring-1 focus:ring-primary text-slate-200 transition-all placeholder:text-slate-600"
                                placeholder="Tìm kiếm (dùng , để tìm nhiều)..."
                                type="text"
                                value={globalSearch}
                                onChange={(e) => setGlobalSearch(e.target.value)}
                            />
                        </div>
                        <button className="p-1.5 hover:bg-slate-800 rounded text-slate-400 flex items-center gap-1">
                            <span className="material-symbols-outlined text-xl">filter_list</span>
                        </button>
                    </div>
                )}
            </div>
            {/* Content Area */}
            <div className="p-8">

                {/* PROJECT VIEW */}
                {activeTab === 'project' && (
                    <>
                        {/* Project Controls */}
                        <div className="flex items-center gap-3 mb-4">
                            <div className="relative">
                                <select
                                    className="bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-3 pr-8 text-xs focus:ring-1 focus:ring-primary text-slate-200 outline-none appearance-none cursor-pointer hover:bg-slate-800/50 transition-colors"
                                    value={projectCategoryFilter}
                                    onChange={(e) => setProjectCategoryFilter(e.target.value)}
                                >
                                    <option value="">Tất cả danh mục</option>
                                    <option value="CAD">CAD</option>
                                    <option value="CNC">CNC</option>
                                    <option value="VAN">VÁN</option>
                                    <option value="VT">VẬT TƯ</option>
                                </select>
                                <span className="material-symbols-outlined absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 text-sm pointer-events-none">expand_more</span>
                            </div>
                            <div className="relative">
                                <select
                                    className="bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-3 pr-8 text-xs focus:ring-1 focus:ring-primary text-slate-200 outline-none appearance-none cursor-pointer hover:bg-slate-800/50 transition-colors"
                                    value={projectStatusFilter}
                                    onChange={(e) => setProjectStatusFilter(e.target.value)}
                                >
                                    <option value="">Tất cả trạng thái</option>
                                    <option value="0">Chưa bắt đầu (0%)</option>
                                    <option value="1-99">Đang thực hiện (1-99%)</option>
                                    <option value="100">Hoàn thành (100%)</option>
                                    <option value=">100">Vượt khối lượng (&gt;100%)</option>
                                </select>
                                <span className="material-symbols-outlined absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 text-sm pointer-events-none">expand_more</span>
                            </div>
                            <div className="relative">
                                <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">search</span>
                                <input
                                    className="w-64 bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-10 pr-4 text-xs focus:ring-1 focus:ring-primary text-slate-200 transition-all placeholder:text-slate-600"
                                    placeholder="Tìm kiếm dự án..."
                                    type="text"
                                    value={projectSearch}
                                    onChange={(e) => setProjectSearch(e.target.value)}
                                />
                            </div>
                        </div>
                        {projectError && <div className="text-red-500 mb-4">Error loading data: {projectError}</div>}
                        {filteredProjectData.length > 0 && (
                            <div className="overflow-auto max-h-[80vh] rounded-sm border border-table-border">
                                <table className="refined-table">
                                    <thead>
                                        <tr>
                                            <th className="w-[280px] text-left sticky left-0 top-0 z-30 bg-[#0a0f1e]" rowSpan="2">MÃ HỢP ĐỒNG_TÊN KHÁCH HÀNG</th>
                                            <th className="w-[120px] text-center sticky left-[280px] top-0 z-30 bg-[#0a0f1e]" colSpan="2" rowSpan="2">DANH MỤC</th>
                                            <th className="text-center sticky top-0 z-20 bg-[#0a0f1e]" colSpan="5">KHỐI LƯỢNG</th>
                                            <th className="text-center w-[120px] sticky top-0 z-20 bg-[#0a0f1e]" rowSpan="2">HOÀN THÀNH</th>
                                            <th className="text-center w-[100px] font-black sticky top-0 z-20 bg-[#0a0f1e]" rowSpan="2">%</th>
                                            <th className="text-center w-[150px] sticky top-0 z-20 bg-[#0a0f1e]" rowSpan="2">GHI CHÚ</th>
                                        </tr>
                                        <tr>
                                            <th className="sub-header w-[100px] sticky top-[31px] z-20 bg-[#0a0f1e]">Shop</th>
                                            <th className="sub-header w-[80px] sticky top-[31px] z-20 bg-[#0a0f1e]">Sản xuất</th>
                                            <th className="sub-header w-[80px] sticky top-[31px] z-20 bg-[#0a0f1e]">Đặt hàng</th>
                                            <th className="sub-header w-[80px] sticky top-[31px] z-20 bg-[#0a0f1e]">Phát sinh</th>
                                            <th className="sub-header w-[100px] sticky top-[31px] z-20 bg-[#0a0f1e]">Phát sinh giảm</th>
                                        </tr>
                                    </thead>
                                    <tbody className="text-center">
                                        {filteredProjectData.map((proj, pIdx) => {
                                            const cats = proj.categories || {};
                                            const showCAD = !projectCategoryFilter || projectCategoryFilter === 'CAD';
                                            const showCNC = !projectCategoryFilter || projectCategoryFilter === 'CNC';
                                            const showVAN = !projectCategoryFilter || projectCategoryFilter === 'VAN';
                                            const showVT = !projectCategoryFilter || projectCategoryFilter === 'VT';

                                            // Build row configs with their pct/dk for per-row status filtering
                                            const allPotentialRows = [];
                                            if (showCAD) allPotentialRows.push({ type: 'CAD', pct: cats.CAD?.percent, dk: cats.CAD?.dk });
                                            if (showCNC) {
                                                allPotentialRows.push({ type: 'CNC_SP', pct: cats.CNC?.percent_sp, dk: cats.CNC?.sp_dk });
                                                allPotentialRows.push({ type: 'CNC_DT', pct: cats.CNC?.percent, dk: cats.CNC?.dk });
                                            }
                                            if (showVAN) allPotentialRows.push({ type: 'VAN', pct: cats.VAN?.percent, dk: cats.VAN?.dk });
                                            if (showVT) {
                                                allPotentialRows.push({ type: 'VT_ITEM', pct: cats.VT?.percent_items, dk: cats.VT?.items_dk });
                                                allPotentialRows.push({ type: 'VT_QTY', pct: cats.VT?.percent_qty, dk: cats.VT?.qty_dk });
                                            }

                                            // Apply per-row status filter
                                            const visibleRows = allPotentialRows.filter(r => rowPassesStatusFilter(r.pct, r.dk)).map(r => r.type);
                                            const rowSpan = visibleRows.length;
                                            if (rowSpan === 0) return null;

                                            // Calculate sub-group spans for CNC and VT labels
                                            const cncVisible = visibleRows.filter(t => t === 'CNC_SP' || t === 'CNC_DT');
                                            const vtVisible = visibleRows.filter(t => t === 'VT_ITEM' || t === 'VT_QTY');
                                            const cncSpan = cncVisible.length;
                                            const vtSpan = vtVisible.length;

                                            // Helper to render pct cell with background on td
                                            const pctCell = (pctVal, dkVal) => {
                                                const dk = parseFloat(dkVal);
                                                if (isNaN(dk) || dk <= 0) return <td>-</td>;
                                                return <td className={pctClass(pctVal)}>{pctVal}%</td>;
                                            };

                                            return (
                                                <React.Fragment key={pIdx}>
                                                    {visibleRows.map((rowType, rIdx) => (
                                                        <tr key={`${pIdx}-${rowType}`}>
                                                            {rIdx === 0 && (
                                                                <td className="text-left font-bold align-middle bg-pure-black border-r border-table-border sticky left-0 z-10" rowSpan={rowSpan}>
                                                                    {proj.index || pIdx + 1}. {proj.contract_id}
                                                                </td>
                                                            )}

                                                            {rowType === 'CAD' && (
                                                                <>
                                                                    <td className="text-center font-bold bg-slate-900/20 sticky left-[280px] z-10" colSpan="2">CAD</td>
                                                                    <td className="text-blue-400 font-bold">{getVal(proj, 'categories.CAD.dk')}</td>
                                                                    <td>{getVal(proj, 'categories.CAD.tt')}</td>
                                                                    <td>{getVal(proj, 'categories.CAD.ordered')}</td>
                                                                    <td>{getVal(proj, 'categories.CAD.extra')}</td>
                                                                    <td>{getVal(proj, 'categories.CAD.reduced')}</td>
                                                                    <td>{getVal(proj, 'categories.CAD.done')}</td>
                                                                    {pctCell(getVal(proj, 'categories.CAD.percent'), cats.CAD?.dk)}
                                                                    <td className="text-red-400 text-[10px] text-left">{(() => {
                                                                        const errors = getVal(proj, 'categories.CAD.errors');
                                                                        return Array.isArray(errors) && errors.length > 0 ? errors.join(', ') : '';
                                                                    })()}</td>
                                                                </>
                                                            )}

                                                            {rowType === 'CNC_SP' && (
                                                                <>
                                                                    {cncVisible[0] === 'CNC_SP' && (
                                                                        <td className="text-center align-middle font-bold bg-slate-900/20 sticky left-[280px] z-10" rowSpan={cncSpan}>CNC</td>
                                                                    )}
                                                                    <td className="text-center bg-slate-950 sticky left-[340px] z-10">Sản phẩm</td>
                                                                    <td colSpan="5">{getVal(proj, 'categories.CNC.sp_dk')}</td>
                                                                    <td>{getVal(proj, 'categories.CNC.sp_tt')}</td>
                                                                    {pctCell(getVal(proj, 'categories.CNC.percent_sp'), cats.CNC?.sp_dk)}
                                                                    <td></td>
                                                                </>
                                                            )}

                                                            {rowType === 'CNC_DT' && (
                                                                <>
                                                                    {cncVisible[0] === 'CNC_DT' && (
                                                                        <td className="text-center align-middle font-bold bg-slate-900/20 sticky left-[280px] z-10" rowSpan={cncSpan}>CNC</td>
                                                                    )}
                                                                    <td className="text-center bg-slate-950 sticky left-[340px] z-10">Chi tiết</td>
                                                                    <td colSpan="5">{getVal(proj, 'categories.CNC.dk')}</td>
                                                                    <td>{getVal(proj, 'categories.CNC.tt')}</td>
                                                                    {pctCell(getVal(proj, 'categories.CNC.percent'), cats.CNC?.dk)}
                                                                    <td></td>
                                                                </>
                                                            )}

                                                            {rowType === 'VAN' && (
                                                                <>
                                                                    <td className="text-center font-bold bg-slate-900/20 sticky left-[280px] z-10" colSpan="2">VÁN</td>
                                                                    <td colSpan="5">{getVal(proj, 'categories.VAN.dk')}</td>
                                                                    <td>{getVal(proj, 'categories.VAN.tt')}</td>
                                                                    {pctCell(getVal(proj, 'categories.VAN.percent'), cats.VAN?.dk)}
                                                                    <td></td>
                                                                </>
                                                            )}

                                                            {rowType === 'VT_ITEM' && (
                                                                <>
                                                                    {vtVisible[0] === 'VT_ITEM' && (
                                                                        <td className="text-center align-middle font-bold bg-slate-900/40 sticky left-[280px] z-10" rowSpan={vtSpan}>VẬT TƯ</td>
                                                                    )}
                                                                    <td className="text-center bg-slate-950 sticky left-[340px] z-10">Nhóm hàng</td>
                                                                    <td colSpan="5">{getVal(proj, 'categories.VT.items_dk')}</td>
                                                                    <td>{getVal(proj, 'categories.VT.items_tt')}</td>
                                                                    {pctCell(getVal(proj, 'categories.VT.percent_items'), cats.VT?.items_dk)}
                                                                    <td></td>
                                                                </>
                                                            )}

                                                            {rowType === 'VT_QTY' && (
                                                                <>
                                                                    {vtVisible[0] === 'VT_QTY' && (
                                                                        <td className="text-center align-middle font-bold bg-slate-900/40 sticky left-[280px] z-10" rowSpan={vtSpan}>VẬT TƯ</td>
                                                                    )}
                                                                    <td className="text-center bg-slate-950 sticky left-[340px] z-10">Số lượng</td>
                                                                    <td colSpan="5">{getVal(proj, 'categories.VT.qty_dk')}</td>
                                                                    <td>{getVal(proj, 'categories.VT.qty_tt')}</td>
                                                                    {pctCell(getVal(proj, 'categories.VT.percent_qty'), cats.VT?.qty_dk)}
                                                                    <td></td>
                                                                </>
                                                            )}
                                                        </tr>
                                                    ))}
                                                </React.Fragment>
                                            );
                                        })}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </>
                )}

                {/* PRODUCT VIEW */}
                {activeTab === 'product' && (
                    <>
                        {productLoading && productData.length === 0 && <div className="text-slate-400">Loading product details...</div>}
                        {productError && <div className="text-red-500 mb-4">Error loading product data: {productError}</div>}

                        <div className="overflow-x-auto rounded-sm border border-table-border">
                            <table className="refined-table" style={{ whiteSpace: 'nowrap' }}>
                                <thead>
                                    <tr>
                                        {COLUMNS.map(col => {
                                            // Handle 'Số lượng' Group
                                            if (col.key === 'qty') {
                                                return [
                                                    <th key="qty_group" colSpan="2" className="text-center text-[10px] font-black uppercase tracking-wider text-slate-300 px-3 py-2 border-b border-table-border bg-pure-black">Số lượng</th>
                                                ];
                                            }
                                            // Handle 'Thời gian' Group
                                            if (col.key === 'time') {
                                                return [
                                                    <th key="time_group" colSpan="2" className="text-center text-[10px] font-black uppercase tracking-wider text-slate-300 px-3 py-2 border-b border-table-border bg-pure-black">Thời gian</th>
                                                ];
                                            }
                                            return <FilterHeader key={col.key} col={col} filters={filters} setFilters={setFilters} activeFilter={activeFilter} setActiveFilter={setActiveFilter} sortConfig={sortConfig} onSort={handleSort} rowSpan={2} />;
                                        })}
                                    </tr>
                                    <tr>
                                        {/* Unit col has rowSpan=2, so next are Qty sub-cols */}
                                        <th className="text-center text-[9px] font-bold uppercase tracking-wider text-green-400 px-2 py-1 border-b border-table-border bg-pure-black w-[60px]">Nhập</th>
                                        <th className="text-center text-[9px] font-bold uppercase tracking-wider text-orange-400 px-2 py-1 border-b border-table-border bg-pure-black w-[60px]">Xuất</th>
                                        {/* Time sub-cols */}
                                        <th className="text-center text-[9px] font-bold uppercase tracking-wider text-green-400 px-2 py-1 border-b border-table-border bg-pure-black w-[120px]">Nhập</th>
                                        <th className="text-center text-[9px] font-bold uppercase tracking-wider text-orange-400 px-2 py-1 border-b border-table-border bg-pure-black w-[120px]">Xuất</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {sortedProductData.length === 0 ? (
                                        <tr>
                                            <td colSpan={COLUMNS.length} className="text-center py-8 text-slate-500">
                                                <span className="material-symbols-outlined text-3xl mb-2 block">search_off</span>
                                                {productLoading ? 'Đang tải dữ liệu...' : 'Không tìm thấy bản ghi nào'}
                                            </td>
                                        </tr>
                                    ) : (
                                        sortedProductData.map((row, idx) => (
                                            <tr key={idx} className="hover:bg-slate-900/30 transition-colors">
                                                <td className="font-bold border-r border-b border-table-border">{row.id}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.sp}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.name}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.item}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.mahieu}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.size}</td>
                                                <td className="border-r border-b border-table-border text-slate-400">{row.unit}</td>

                                                {/* QTY */}
                                                <td className="border-r border-b border-table-border text-green-400 text-center font-bold">
                                                    {row.qty_nhap > 0 ? row.qty_nhap : ''}
                                                </td>
                                                <td className="border-r border-b border-table-border text-orange-400 text-center font-bold">
                                                    {row.qty_xuat > 0 ? row.qty_xuat : ''}
                                                </td>

                                                {/* TIME */}
                                                <td className="text-slate-400 font-mono border-r border-b border-table-border text-[10px] whitespace-pre-line min-w-[120px] p-1 align-top">
                                                    {row.time_nhap}
                                                </td>
                                                <td className="text-slate-400 font-mono border-r border-b border-table-border text-[10px] whitespace-pre-line min-w-[120px] p-1 align-top">
                                                    {row.time_xuat}
                                                </td>

                                                <td className="text-slate-300 border-r border-b border-table-border whitespace-pre-line min-w-[150px] p-1 align-top">{row.note}</td>
                                            </tr>
                                        ))
                                    )}
                                </tbody>
                            </table>
                        </div>
                        {sortedProductData.length > 0 && (
                            <div className="mt-2 text-right text-[10px] text-slate-600 uppercase tracking-wider">
                                Hiển thị {sortedProductData.length} / {productData.length} bản ghi
                            </div>
                        )}
                    </>
                )}
            </div>
            <Footer />
        </div >
    );
};





const App = () => {
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const toggleSidebar = () => setSidebarOpen(prev => !prev);

    return (
        <MemoryRouter>
            <div className="flex min-h-screen">
                <Sidebar isOpen={sidebarOpen} onToggle={toggleSidebar} />
                <Routes>
                    <Route path="/" element={<DashboardOverview sidebarOpen={sidebarOpen} onToggleSidebar={toggleSidebar} />} />

                    <Route path="/timeline" element={<DashboardOverview sidebarOpen={sidebarOpen} onToggleSidebar={toggleSidebar} />} />
                    <Route path="/settings" element={<DashboardOverview sidebarOpen={sidebarOpen} onToggleSidebar={toggleSidebar} />} />
                </Routes>
            </div>
        </MemoryRouter>
    );
};

export default App;
