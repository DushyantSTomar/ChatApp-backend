from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.message import MessageResponse
from services.message import get_conversation_messages

router = APIRouter(
    prefix="/messages",
    tags=["messages"]
)

@router.get("/", response_model=List[MessageResponse])
def read_messages(
    conversation_id: int = Query(..., ge=1),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return get_conversation_messages(db, conversation_id, page, limit)

from schemas.message import MessageCreate, MessageResponse
from services.message import create_message

@router.post("/", response_model=MessageResponse)
def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    print(f"DEBUG: Received message payload: {message.dict()}")
    try:
        result = create_message(db, message)
        
        return MessageResponse(
            id=result.id,
            conversation_id=result.conversation_id,
            sender={
                "id": result.user_id,
                "name": result.user_name,
                "avatar_url": result.user_avatar_url
            },
            content=result.content,
            created_at=result.created_at
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Backend Error: {str(e)}")
