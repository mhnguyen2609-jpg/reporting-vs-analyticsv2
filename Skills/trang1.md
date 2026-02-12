<!DOCTYPE html>
<html lang="vi" class="dark">
<head>
    <meta charset="utf-8"/>
    <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
    <title>PMS CORE - Admin Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&amp;display=swap" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&amp;display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/history@5/umd/history.development.js"></script>
    <script src="https://unpkg.com/react-router@6.3.0/umd/react-router.development.js"></script>
    <script src="https://unpkg.com/react-router-dom@6.3.0/umd/react-router-dom.development.js"></script>
    <script src="https://unpkg.com/babel-standalone@6/babel.min.js"></script>

    <script id="tailwind-config">
        tailwind.config = {
            darkMode: "class",
            theme: {
                extend: {
                    colors: {
                        "primary": "#135bec",
                        "sidebar-bg": "#000000",
                        "pure-black": "#000000",
                        "table-border": "#334155",
                        "brand-blue": "#0ea5e9",
                        "active-highlight": "rgba(14, 165, 233, 0.1)",
                    },
                    fontFamily: {
                        "display": ["Inter", "sans-serif"]
                    },
                },
            },
        }
    </script>
    <style type="text/tailwindcss">
        @layer base {
            body {
                @apply font-display bg-pure-black text-slate-100 min-h-screen;
            }
        }
        .material-symbols-outlined {
            font-variation-settings: 'FILL' 0, 'wght' 300, 'GRAD' 0, 'opsz' 24;
        }
        .active-nav {
            background-color: var(--active-highlight);
            color: #0ea5e9;
            position: relative;
        }
        .active-nav::after {
            content: '';
            position: absolute; right: 0; top: 0; bottom: 0;
            width: 3px;
            background-color: #0ea5e9;
        }
        .refined-table {
            border-collapse: collapse;
            width: 100%;
        }
        .refined-table th, .refined-table td {
            border: 1px solid #334155;
            padding: 8px 10px;
            font-size: 11px;
            color: white;
        }
        .refined-table thead th {
            background-color: #000000;
            color: #94a3b8;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .highlight-blue {
            background-color: #135bec !important;
            color: white !important;
            font-weight: 600;
        }
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #000000;
        }
        ::-webkit-scrollbar-thumb {
            background: #334155;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #475569;
        }
        .sidebar-transition {
            transition: width 0.3s ease;
        }
        .sub-header {
            font-size: 9px;
            color: #64748b;
        }
        .header-filter-icon {
            font-size: 14px !important;
            opacity: 0.4;
            cursor: pointer;
        }
        .header-filter-icon:hover {
            opacity: 1;
        }
    </style>
</head>
<body class="font-display bg-pure-black text-slate-100 min-h-screen">
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useEffect } = React;
        const { createRoot } = ReactDOM;
        const { MemoryRouter, Routes, Route, Link, useNavigate, useLocation } = ReactRouterDOM;

        // --- Components ---

        const Sidebar = () => {
            const location = useLocation();
            
            const navItems = [
                { path: '/', icon: 'home', label: 'Tổng quan' },
                { path: '/details', icon: 'analytics', label: 'Chi tiết' },
                { path: '/timeline', icon: 'factory', label: 'Timeline' },
                { path: '/settings', icon: 'settings', label: 'Cài đặt' },
            ];

            return (
                <aside className="fixed inset-y-0 left-0 w-64 bg-sidebar-bg border-r border-brand-blue/30 text-white flex flex-col z-50 sidebar-transition">
                    <div className="px-6 py-6 flex items-center gap-4">
                        <button className="text-slate-400 hover:text-white">
                            <span className="material-symbols-outlined">menu</span>
                        </button>
                        <div className="flex items-center gap-2">
                            <span className="material-symbols-outlined text-brand-blue text-2xl" style={{fontVariationSettings: "'FILL' 1"}}>shield</span>
                            <h1 className="text-brand-blue text-base font-bold tracking-wider uppercase">PMS CORE</h1>
                        </div>
                    </div>
                    <div className="flex-1 py-4 overflow-y-auto">
                        <nav className="space-y-1">
                            {navItems.map((item) => (
                                <Link 
                                    key={item.path}
                                    to={item.path} 
                                    className={`flex items-center gap-4 px-6 py-4 transition-colors ${location.pathname === item.path ? 'active-nav' : 'text-slate-400 hover:bg-slate-900/50 hover:text-white'}`}
                                >
                                    <span className="material-symbols-outlined text-[24px]">{item.icon}</span>
                                    <span className="text-sm font-medium">{item.label}</span>
                                </Link>
                            ))}
                        </nav>
                    </div>
                    <div className="mt-auto border-t border-slate-800">
                        <div className="p-4 space-y-4">
                            <div className="px-2">
                                <button className="w-full py-2.5 bg-primary text-white text-[11px] font-bold uppercase tracking-widest rounded hover:bg-blue-600 transition-colors flex items-center justify-center gap-2">
                                    <span className="material-symbols-outlined text-base">refresh</span>
                                    LÀM MỚI DỮ LIỆU
                                </button>
                            </div>
                            <div className="flex items-center gap-3 px-2">
                                <div className="size-10 rounded-full bg-cover bg-center border border-slate-700 shrink-0" style={{backgroundImage: "url('https://lh3.googleusercontent.com/aida-public/AB6AXuD070OVt-YCOsWSXc2miqQvmO0_yCGP8B1X3Pps_Gu9pQtHwnUnM4cblucYq_-xboiy1gma6BMa3rc8-lHpvVNzAurW_aF4yzp2jCqP3gI0eTETdvhsldEcqFwCayExV1Y5CWY3TJFDiRW3WNqrTfVsZ1c5e_RVL5f6O7W5i71IDzG1NwKUPkG_fJrxqUMFEsUmtY3MYffe-e3Vj005Ut_VtiX4iswieCdUph2QaVvexdQ2He_8uhU2vAA-GE5CTfdvXegD0M4ZWds')"}}></div>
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
            );
        };

        const Footer = () => (
            <footer className="mt-auto p-8 border-t border-slate-900 text-center">
                <p className="text-[10px] text-slate-600 uppercase tracking-[0.2em]">Internal Enterprise Production Control • PMS CORE v2.4.1</p>
            </footer>
        );

        const Tabs = ({ activeTab, setActiveTab }) => (
            <div className="px-8 mt-6">
                <div className="flex border-b border-slate-800 gap-8">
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
            </div>
        );

        // --- Pages ---

        const DashboardOverview = () => {
            const [activeTab, setActiveTab] = useState('project');
            const navigate = useNavigate();

            // When tab changes, if it's "product", navigate to product view 
            // This replicates the flow between the two screens provided.
            useEffect(() => {
                if (activeTab === 'product') {
                    navigate('/products');
                }
            }, [activeTab]);

            return (
                <div className="flex-1 ml-64 flex flex-col min-h-screen bg-pure-black">
                    <header className="sticky top-0 z-40 bg-pure-black/90 backdrop-blur-md border-b border-slate-800 px-8 py-4 flex items-center justify-between">
                        <div className="flex items-center gap-6">
                            <h2 className="text-xl font-bold tracking-tight text-white whitespace-nowrap uppercase">Admin Dashboard Overview</h2>
                        </div>
                        <div className="flex-1 max-w-xl px-8">
                            <div className="relative w-full">
                                <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">search</span>
                                <input className="w-full bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-10 pr-4 text-sm focus:ring-1 focus:ring-primary text-slate-200 transition-all placeholder:text-slate-600" placeholder="Tìm kiếm vận hành..." type="text"/>
                            </div>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="flex items-center gap-2">
                                <span className="size-2 bg-green-500 rounded-full animate-pulse"></span>
                                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">HỆ THỐNG TRỰC TUYẾN</span>
                            </div>
                        </div>
                    </header>

                    <Tabs activeTab={activeTab} setActiveTab={setActiveTab} />

                    <div className="p-8">
                        <div className="overflow-hidden rounded-sm border border-table-border">
                            <table className="refined-table">
                                <thead>
                                    <tr>
                                        <th className="w-[280px] text-left" rowSpan="2">MÃ HỢP ĐỒNG_TÊN KHÁCH HÀNG</th>
                                        <th className="w-[120px] text-center" rowSpan="2">DANH MỤC</th>
                                        <th className="w-[120px] text-center" rowSpan="2">CHI TIẾT</th>
                                        <th className="text-center" colSpan="4">KHỐI LƯỢNG</th>
                                        <th className="text-center w-[120px]" rowSpan="2">HOÀN THÀNH</th>
                                        <th className="text-center w-[100px] font-black" rowSpan="2">%</th>
                                    </tr>
                                    <tr>
                                        <th className="sub-header w-[80px]">Sản xuất</th>
                                        <th className="sub-header w-[80px]">Đặt hàng</th>
                                        <th className="sub-header w-[80px]">Phát sinh</th>
                                        <th className="sub-header w-[100px]">Phát sinh giảm</th>
                                    </tr>
                                </thead>
                                <tbody className="text-center">
                                    {/* Project 1 */}
                                    <tr>
                                        <td className="text-left font-bold align-middle bg-pure-black border-r border-table-border" rowSpan="7">1. TC251230_NAM_Ô_T2_S03</td>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">CAD</td>
                                        <td className="text-blue-400">4</td>
                                        <td>0</td>
                                        <td>0</td>
                                        <td>0</td>
                                        <td>4</td>
                                        <td className="highlight-blue">100.0%</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">CNC</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">VÁN</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center align-middle font-bold bg-slate-900/40" rowSpan="2">VẬT TƯ</td>
                                        <td className="text-center bg-slate-950">Nhóm hàng</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center bg-slate-950">Số lượng</td>
                                        <td colSpan="4">35</td>
                                        <td>35</td>
                                        <td className="highlight-blue">100.0%</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center align-middle font-bold bg-slate-900/40" rowSpan="2">VẬT TƯ ƯU TIÊN</td>
                                        <td className="text-center bg-slate-950">Nhóm hàng</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center bg-slate-950">Số lượng</td>
                                        <td colSpan="4">3</td>
                                        <td>3</td>
                                        <td className="highlight-blue">100.0%</td>
                                    </tr>
                                    <tr className="h-2 bg-slate-900/10">
                                        <td className="p-0 border-x-0" colSpan="9"></td>
                                    </tr>
                                    {/* Project 2 */}
                                    <tr>
                                        <td className="text-left font-bold align-middle bg-pure-black border-r border-table-border" rowSpan="7">2. TC251205_NAM_Ô_TẦNG HẦM S01 - S03 - S05</td>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">CAD</td>
                                        <td className="text-blue-400">10</td>
                                        <td>0</td>
                                        <td>0</td>
                                        <td>0</td>
                                        <td>10</td>
                                        <td className="highlight-blue">100.0%</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">CNC</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center font-bold bg-slate-900/20" colSpan="2">VÁN</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center align-middle font-bold bg-slate-900/40" rowSpan="2">VẬT TƯ</td>
                                        <td className="text-center bg-slate-950">Nhóm hàng</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center bg-slate-950">Số lượng</td>
                                        <td colSpan="4">128</td>
                                        <td>128</td>
                                        <td className="highlight-blue">100.0%</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center align-middle font-bold bg-slate-900/40" rowSpan="2">VẬT TƯ ƯU TIÊN</td>
                                        <td className="text-center bg-slate-950">Nhóm hàng</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                    <tr>
                                        <td className="text-center bg-slate-950">Số lượng</td>
                                        <td colSpan="4">-</td>
                                        <td>-</td>
                                        <td>-</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                    <Footer />
                </div>
            );
        };

        const ProductLog = () => {
            const [activeTab, setActiveTab] = useState('product');
            const navigate = useNavigate();

            useEffect(() => {
                if (activeTab === 'project') {
                    navigate('/');
                }
            }, [activeTab]);

            return (
                <div className="flex-1 ml-64 flex flex-col min-h-screen bg-pure-black">
                    <header className="sticky top-0 z-40 bg-pure-black/90 backdrop-blur-md border-b border-slate-800 px-8 py-4 flex flex-col gap-4">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center gap-6">
                                <h2 className="text-xl font-bold tracking-tight text-white whitespace-nowrap uppercase">Nhật ký sản phẩm</h2>
                            </div>
                            <div className="flex items-center gap-4">
                                <div className="flex items-center gap-2">
                                    <span className="size-2 bg-green-500 rounded-full animate-pulse"></span>
                                    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Hệ thống đang chạy</span>
                                </div>
                            </div>
                        </div>
                        <div className="flex items-center justify-between gap-4">
                            <div className="flex-1 max-w-md">
                                <div className="relative w-full">
                                    <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">search</span>
                                    <input className="w-full bg-slate-900/50 border border-slate-800 rounded-lg py-1.5 pl-10 pr-4 text-xs focus:ring-1 focus:ring-primary text-slate-200 transition-all placeholder:text-slate-600" placeholder="Tìm kiếm mã hợp đồng, người thực hiện..." type="text"/>
                                </div>
                            </div>
                            <div className="flex items-center gap-2">
                                <button className="p-1.5 hover:bg-slate-800 rounded text-slate-400 flex items-center gap-2">
                                    <span className="material-symbols-outlined text-xl">filter_list</span>
                                    <span className="text-[10px] font-bold uppercase tracking-widest">Bộ lọc nâng cao</span>
                                </button>
                            </div>
                        </div>
                    </header>

                    <Tabs activeTab={activeTab} setActiveTab={setActiveTab} />

                    <div className="p-8">
                        <div className="overflow-hidden rounded-sm border border-table-border">
                            <table className="refined-table">
                                <thead>
                                    <tr>
                                        <th className="w-[220px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Mã hợp đồng - Tên khách hàng</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="w-[80px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Mã SP</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="w-[100px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Tên SP</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="w-[120px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Tên hàng</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="w-[80px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Số lượng</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="w-[150px] text-left py-2 px-4 border-r border-table-border">
                                            <div className="flex items-center justify-between">
                                                <span>Thời gian</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                        <th className="text-left py-2 px-4">
                                            <div className="flex items-center justify-between">
                                                <span>Ghi chú</span>
                                                <span className="material-symbols-outlined header-filter-icon">filter_alt</span>
                                            </div>
                                        </th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {[
                                        { id: 'TC251205_NAM_Ô_TH', sp: '', name: '', item: '', qty: '', time: '2023-10-27 12:10:05', note: 'Thêm ghi chú: Chờ vật tư ưu tiên về kho' },
                                        { id: 'TC251175_QUẬN_7_L01', sp: '', name: '', item: '', qty: '', time: '2023-10-27 11:45:30', note: 'Phê duyệt bản vẽ CAD tầng 1' },
                                        { id: 'TC251230_NAM_Ô_T2', sp: 'SP-001', name: 'Tủ Áo', item: '', qty: '1', time: '2023-10-27 14:32:15', note: 'Thay đổi trạng thái CAD từ 3 lên 4' },
                                        { id: 'TC251205_NAM_Ô_TH', sp: 'SP-005', name: 'Bàn Ăn', item: '', qty: '6', time: '2023-10-27 14:28:44', note: 'Hoàn thành khối lượng vật tư nhóm hàng S01' }
                                    ].map((row, idx) => (
                                        <tr key={idx} className="hover:bg-slate-900/30 transition-colors">
                                            <td className="font-bold border-r border-table-border">{row.id}</td>
                                            <td className="border-r border-table-border text-slate-400">{row.sp}</td>
                                            <td className="border-r border-table-border text-slate-400">{row.name}</td>
                                            <td className="border-r border-table-border text-slate-400">{row.item}</td>
                                            <td className="border-r border-table-border text-slate-400">{row.qty}</td>
                                            <td className="text-slate-400 font-mono border-r border-table-border text-[10px]">{row.time}</td>
                                            <td className="text-slate-300">{row.note}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                    <Footer />
                </div>
            );
        };

        const App = () => {
            return (
                <MemoryRouter>
                    <div className="flex min-h-screen">
                        <Sidebar />
                        <Routes>
                            <Route path="/" element={<DashboardOverview />} />
                            <Route path="/details" element={<ProductLog />} />
                            <Route path="/products" element={<ProductLog />} />
                            <Route path="/timeline" element={<DashboardOverview />} />
                            <Route path="/settings" element={<DashboardOverview />} />
                        </Routes>
                    </div>
                </MemoryRouter>
            );
        };

        const root = createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>