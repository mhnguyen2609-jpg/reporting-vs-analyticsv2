"""Debug script to analyze project filter classifications."""
import requests
import json

resp = requests.get("http://localhost:8000/api/projects/overview")
data = resp.json()

for p in data["projects"]:
    cats = p["categories"]
    items = [
        {"label": "CAD", "pct": cats["CAD"]["percent"], "dk": cats["CAD"]["dk"]},
        {"label": "CNC_SP", "pct": cats["CNC"]["percent_sp"], "dk": cats["CNC"]["sp_dk"]},
        {"label": "CNC_DT", "pct": cats["CNC"]["percent"], "dk": cats["CNC"]["dk"]},
        {"label": "VAN", "pct": cats["VAN"]["percent"], "dk": cats["VAN"]["dk"]},
        {"label": "VT_I", "pct": cats["VT"]["percent_items"], "dk": cats["VT"]["items_dk"]},
        {"label": "VT_Q", "pct": cats["VT"]["percent_qty"], "dk": cats["VT"]["qty_dk"]},
    ]
    
    active = [(i["label"], i["pct"]) for i in items if i["dk"] is not None and float(i["dk"]) > 0]
    active_vals = [float(pct) for _, pct in active]
    
    if not active_vals:
        status = "0(empty)"
    else:
        has_over = any(v > 100 for v in active_vals)
        all_done = all(v >= 100 for v in active_vals)
        all_zero = all(v == 0 for v in active_vals)
        
        if has_over:
            status = ">100"
        elif all_done:
            status = "100"
        elif all_zero:
            status = "0"
        else:
            status = "1-99"
    
    active_str = ", ".join(f"{l}={p}" for l, p in active)
    print(f"{p['index']}. {p['contract_id'][:40]:40s} => {status:8s} | Active: [{active_str}]")
