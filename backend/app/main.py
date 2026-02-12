
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.endpoints import projects
from .api.endpoints import products

app = FastAPI(title="Project Report Backend")

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(products.router, prefix="/api/projects", tags=["products"])

@app.get("/")
def read_root():
    if os.path.exists(os.path.join(frontend_dist, "index.html")):
        return FileResponse(os.path.join(frontend_dist, "index.html"))
    return {"status": "online", "message": "Backend is running (Frontend build not found)"}
    
# Force reload token: 2

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# Define path to frontend build
# Adjust path based on where main.py is: backend/app/main.py -> .../frontend/dist
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
frontend_dist = os.path.join(BASE_DIR, "frontend", "dist")

# Mount assets if they exist
if os.path.exists(os.path.join(frontend_dist, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    # Allow API calls to pass through (handled by routers above)
    if full_path.startswith("api"):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="API endpoint not found")

    # Serve index.html for any other path (SPA routing)
    if os.path.exists(os.path.join(frontend_dist, "index.html")):
        return FileResponse(os.path.join(frontend_dist, "index.html"))
    return {"error": "Frontend build not found. Run 'npm run build' in frontend directory."}
