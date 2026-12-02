from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables from .env
load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    max_tokens=500
)

# Send a test message
response = llm.invoke("Explain RAG in two simple sentences.")

# Print the response
print(response.content)