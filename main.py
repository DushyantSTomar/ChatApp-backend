from fastapi import FastAPI
from database import engine, Base
from routers import conversation, message

# Create tables if not exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chat App Backend")

app.include_router(conversation.router)
app.include_router(message.router)

@app.get("/")
def read_root():
    return {"message": "Chat App Backend Running"}
