from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from api.deps import get_current_user
from services.groq_agent import run_agent_turn, AgentError

router = APIRouter(prefix="/agent", tags=["AI Assistant"])
_security = HTTPBearer(auto_error=False)


class ChatTurn(BaseModel):
    role: str  # "user" or "model"
    text: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatTurn] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    requires_confirmation: bool = False


# POST /agent/chat -> one turn of the AI assistant, scoped to the logged-in
# user's own role and identity (admin sees admin tools; a customer only
# ever sees/affects their own orders and reviews). The agent's tools call
# the API back over HTTP using this SAME token, so it can never do more
# than the logged-in user could already do by clicking through the site.
@router.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    user: dict = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(_security),
):
    role = user.get("role", "customer")
    sub = user.get("sub", "")
    token = credentials.credentials if credentials else ""

    try:
        result = run_agent_turn(
            role=role,
            token=token,
            sub=sub,
            history=[t.model_dump() for t in body.history],
            message=body.message,
        )
    except AgentError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    return result
