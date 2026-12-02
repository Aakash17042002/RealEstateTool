
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from pydantic import BaseModel, HttpUrl
from typing import List

from rag import process_urls, generate_answer

# PostgreSQL imports
from app.database.connection import SessionLocal
from app.database.models import Conversation

import traceback


app = FastAPI(
    title="Real Estate Research Tool",
    description="AI-powered Real Estate RAG Application",
    version="1.0.0"
)


# Frontend configuration
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


# Request model for processing URLs
class URLRequest(BaseModel):
    urls: List[HttpUrl]


# Request model for asking questions
class QuestionRequest(BaseModel):
    query: str


# Home page - Serve frontend

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )



# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "Application is running"
    }


# Process URLs endpoint
@app.post("/process-urls")
def process_websites(request: URLRequest):

    try:
        urls = [str(url) for url in request.urls]

        if not urls:
            raise HTTPException(
                status_code=400,
                detail="Please provide at least one URL"
            )

        statuses = list(process_urls(urls))

        return {
            "message": "URLs processed successfully",
            "status": statuses
        }

    except HTTPException:
        raise

    except Exception as e:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Ask question endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    db = SessionLocal()

    try:
        if not request.query.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        # Generate answer using RAG
        answer, sources = generate_answer(request.query)

        # Create conversation record
        new_conversation = Conversation(
            question=request.query,
            answer=answer,
            sources=sources
        )

        # Save conversation in PostgreSQL
        db.add(new_conversation)
        db.commit()
        db.refresh(new_conversation)

        return {
            "conversation_id": new_conversation.id,
            "question": request.query,
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()
