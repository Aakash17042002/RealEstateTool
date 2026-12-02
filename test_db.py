
from app.database.connection import SessionLocal
from app.database.models import Conversation

# Create a database session
db = SessionLocal()

try:
    # Create a sample conversation
    new_conversation = Conversation(
        question="What is RAG?",
        answer="RAG stands for Retrieval-Augmented Generation.",
        sources="https://example.com"
    )

    # Insert into database
    db.add(new_conversation)
    db.commit()
    db.refresh(new_conversation)

    print("Conversation inserted successfully!")
    print("Inserted ID:", new_conversation.id)

    # Retrieve conversations
    conversations = db.query(Conversation).all()

    print("\nSaved conversations:")

    for conversation in conversations:
        print("ID:", conversation.id)
        print("Question:", conversation.question)
        print("Answer:", conversation.answer)
        print("Sources:", conversation.sources)
        print("Created at:", conversation.created_at)

finally:
    db.close()
