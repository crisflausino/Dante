import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.chat_route import router as chat_router

# Carrega variáveis de ambiente (.env)
load_dotenv()

# Instância principal da aplicação FastAPI
app = FastAPI(
    title="Dante AI API",
    description="Backend do sistema de IA pessoal Dante. Mentor técnico, assistente e segundo cérebro.",
    version="1.0.0",
    docs_url="/docs",     # Swagger UI acessível em http://localhost:8000/docs
    redoc_url="/redoc",   # ReDoc acessível em http://localhost:8000/redoc
)

# --- CORS (Necessário para o frontend acessar) ---
# Em produção, substitua "*" pelo domínio real do frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Registro de Routers ---
# Cada feature tem seu próprio router, mantendo o código modular.
app.include_router(chat_router, prefix="/api/v1")

# --- Endpoint de Saúde ---
@app.get("/", tags=["System"], summary="Health Check")
async def root():
    """Verifica se a API está no ar e retorna informações básicas."""
    return {
        "status": "online",
        "system": "Dante AI",
        "version": "1.0.0",
        "docs": "/docs"
    }
