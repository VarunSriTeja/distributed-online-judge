from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.problems import router as problems_router
from app.api.submissions import router as submissions_router

app = FastAPI(title="Distributed Online Judge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(problems_router)
app.include_router(admin_router)
app.include_router(submissions_router)


@app.get("/health")
def health():
    return {"status": "ok"}
