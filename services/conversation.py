from sqlalchemy.orm import Session, aliased
from sqlalchemy import desc
from models.conversation import Conversation
from models.conversation_member import ConversationMember
from models.user import User
from schemas.conversation import ConversationResponse

def get_user_conversations(db: Session, user_id: int, page: int = 1, limit: int = 20):
    offset = (page - 1) * limit

    # Alias for the other member join
    OtherMember = aliased(ConversationMember)

    query = (
        db.query(
            Conversation.id.label("conversation_id"),
            Conversation.last_message,
            Conversation.updated_at,
            ConversationMember.unread_count,
            User.id.label("user_id"),
            User.name.label("user_name"),
            User.avatar_url.label("user_avatar_url")
        )
        .join(ConversationMember, ConversationMember.conversation_id == Conversation.id)
        .join(OtherMember, OtherMember.conversation_id == Conversation.id)
        .join(User, User.id == OtherMember.user_id)
        .filter(
            ConversationMember.user_id == user_id,
            OtherMember.user_id != user_id
        )
        .order_by(desc(Conversation.updated_at))
        .offset(offset)
        .limit(limit)
    )

    results = query.all()

    conversations = []
    for row in results:
        conversations.append(
            ConversationResponse(
                conversation_id=row.conversation_id,
                user={
                    "id": row.user_id,
                    "name": row.user_name,
                    "avatar_url": row.user_avatar_url
                },
                last_message=row.last_message,
                unread_count=row.unread_count,
                updated_at=row.updated_at
            )
        )

    return conversations
