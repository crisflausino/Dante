from fastapi import APIRouter, HTTPException
from api.schemas.chat_schema import ChatRequest, ChatResponse
from core.orchestrator import Orchestrator

# Router isolado para o domínio de chat
# O Orchestrator é instanciado uma vez por módulo (padrão Singleton leve)
router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

# Instância compartilhada do Orchestrator para esta rota
# Em uma versão com banco de sessões, teríamos um por user_id
_orchestrator = Orchestrator()

@router.post(
    "/",
    response_model=ChatResponse,
    summary="Enviar mensagem para o Dante",
    description="Recebe a mensagem do usuário, processa via Orchestrator e retorna a resposta."
)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Endpoint principal de chat com o Dante.
    
    Fluxo:
    1. Recebe ChatRequest validado pelo Pydantic
    2. Repassa ao Orchestrator (que aciona ContextBuilder + DecisionEngine + Agent)
    3. Retorna ChatResponse estruturado

    Futuro: cada user_id terá seu próprio Orchestrator com memória isolada.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="A mensagem não pode estar vazia.")

    try:
        response_text = _orchestrator.handle_user_input(request.message)
        
        # Recupera a última decisão para expor na resposta (para debug/observabilidade)
        last_decision = _orchestrator.state.context.get("last_decision", {})
        
        return ChatResponse(
            response=response_text,
            agent_used=last_decision.get("name", "mentor_agent"),
            confidence=last_decision.get("confidence", 1.0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do Dante: {str(e)}")
