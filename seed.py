from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models.user import User
from models.conversation import Conversation
from models.conversation_member import ConversationMember
from models.message import Message
from datetime import datetime, timedelta
import random

def seed_data():
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if users already exist to avoid duplicates
        existing_user = db.query(User).first()
        if existing_user:
            print("Database already seeded.")
            return

        # 1. Create Users
        user1 = User(name="Alice", avatar_url="https://i.pravatar.cc/150?u=alice")
        user2 = User(name="Bob", avatar_url="https://i.pravatar.cc/150?u=bob")
        
        db.add(user1)
        db.add(user2)
        db.commit()
        db.refresh(user1)
        db.refresh(user2)
        
        print(f"Created Users: {user1.name} (ID: {user1.id}), {user2.name} (ID: {user2.id})")

        # 2. Create Conversation
        conversation = Conversation(is_group=False)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        print(f"Created Conversation ID: {conversation.id}")

        # 3. Add Members
        member1 = ConversationMember(conversation_id=conversation.id, user_id=user1.id, unread_count=0)
        member2 = ConversationMember(conversation_id=conversation.id, user_id=user2.id, unread_count=2) # Bob has unread messages
        
        db.add(member1)
        db.add(member2)
        db.commit()
        
        print("Added users to conversation.")

        # 4. Create Messages
        messages = []
        base_time = datetime.now() - timedelta(days=1)
        
        for i in range(25):
            sender_id = user1.id if i % 2 == 0 else user2.id
            content = f"Message {i+1} from {'Alice' if sender_id == user1.id else 'Bob'}"
            timestamp = base_time + timedelta(minutes=i*10)
            
            msg = Message(
                conversation_id=conversation.id, 
                sender_id=sender_id, 
                content=content,
                created_at=timestamp
            )
            messages.append(msg)
            
        db.add_all(messages)
        
        # Update conversation last message and updated_at
        last_msg = messages[-1]
        conversation.last_message = last_msg.content
        conversation.updated_at = last_msg.created_at
        
        db.commit()
        
        print(f"Created {len(messages)} messages.")
        print("Seed completed successfully!")

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
