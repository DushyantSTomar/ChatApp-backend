from sqlalchemy.orm import Session
from database import SessionLocal
from models.message import Message
from models.user import User
from models.conversation import Conversation
from schemas.message import MessageCreate
from services.message import create_message

def debug_create_message():
    db = SessionLocal()
    try:
        print("Testing create_message with conversation_id=1, sender_id=1...")
        
        # Verify user exists
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            print("ERROR: User 1 not found!")
            return

        # Verify conversation exists
        conv = db.query(Conversation).filter(Conversation.id == 1).first()
        if not conv:
            print("ERROR: Conversation 1 not found!")
            return

        message_data = MessageCreate(
            conversation_id=1,
            sender_id=1,
            content="Debug message from script"
        )
        
        result = create_message(db, message_data)
        
        print("Success!")
        print(f"Details: ID={result.id}, Content={result.content}, Sender={result.user_name}")

    except Exception as e:
        print(f"CRASHED: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    debug_create_message()
