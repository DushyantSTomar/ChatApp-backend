from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.message import Message
from models.user import User
from schemas.message import MessageResponse

def get_conversation_messages(db: Session, conversation_id: int, page: int = 1, limit: int = 50):
    offset = (page - 1) * limit

    query = (
        db.query(
            Message.id,
            Message.conversation_id,
            Message.content,
            Message.created_at,
            User.id.label("user_id"),
            User.name.label("user_name"),
            User.avatar_url.label("user_avatar_url")
        )
        .join(User, User.id == Message.sender_id)
        .filter(Message.conversation_id == conversation_id)
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )

    results = query.all()

    messages = []
    for row in results:
        messages.append(
            MessageResponse(
                id=row.id,
                conversation_id=row.conversation_id,
                sender={
                    "id": row.user_id,
                    "name": row.user_name,
                    "avatar_url": row.user_avatar_url
                },
                content=row.content,
                created_at=row.created_at
            )
        )

    return messages

def create_message(db: Session, message_data):
    # 1. Create message
    db_message = Message(
        conversation_id=message_data.conversation_id,
        sender_id=message_data.sender_id,
        content=message_data.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)

    # 2. Update conversation last_message and updated_at
    from models.conversation import Conversation
    from sqlalchemy import func
    
    conversation = db.query(Conversation).filter(Conversation.id == message_data.conversation_id).first()
    if conversation:
        conversation.last_message = message_data.content
        conversation.updated_at = func.now()
        db.add(conversation)

    # 3. Increment unread_count for other members
    from models.conversation_member import ConversationMember
    
    db.query(ConversationMember).filter(
        ConversationMember.conversation_id == message_data.conversation_id,
        ConversationMember.user_id != message_data.sender_id
    ).update(
        {ConversationMember.unread_count: ConversationMember.unread_count + 1},
        synchronize_session=False
    )
    
    db.commit()

    # 4. Return response with sender info
    # Re-fetch with sender relationship loaded
    return db.query(Message).filter(Message.id == db_message.id).join(User).add_columns(
        User.id.label("user_id"),
        User.name.label("user_name"),
        User.avatar_url.label("user_avatar_url")
    ).with_entities(
        Message.id,
        Message.conversation_id,
        Message.content,
        Message.created_at,
        User.id.label("user_id"),
        User.name.label("user_name"),
        User.avatar_url.label("user_avatar_url")
    ).first()
