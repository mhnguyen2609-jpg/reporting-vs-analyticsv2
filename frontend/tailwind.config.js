/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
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
                "display": ["Inter", "sans-serif"],
            },
        },
    },
    plugins: [],
}
