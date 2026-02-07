from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.conversation import ConversationResponse
from services.conversation import get_user_conversations

router = APIRouter(
    prefix="/conversations",
    tags=["conversations"]
)

@router.get("/", response_model=List[ConversationResponse])
def read_conversations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    # Dummy user_id as per constraints
    user_id = 1
    return get_user_conversations(db, user_id, page, limit)
