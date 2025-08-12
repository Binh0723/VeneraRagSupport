from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pinecone import Pinecone as PineconeClient
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
# Get API keys
google_api_key = os.getenv("GOOGLE_API_KEY")
pinecone_api_key = os.getenv("PINECONE_API_KEY")

# Initialize Pinecone client
pc = PineconeClient(api_key=pinecone_api_key)

# Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-exp-03-07",
    google_api_key=google_api_key
)

# Initialize LLM for answer generation
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=google_api_key,
    temperature=0.1
)

def generate_llm_answer(query, chunks, use_llm=True):
    """Generate a coherent answer using LLM based on retrieved chunks"""
    if not use_llm or not chunks:
        return None
    
    try:
        # Prepare context from chunks
        context = ""
        for i, chunk in enumerate(chunks, 1):
            context += f"Chunk {i}:\n"
            context += f"Question: {chunk.metadata['question']}\n"
            context += f"Answer: {chunk.metadata['answer']}\n\n"
        
        # Create prompt for the LLM
        prompt = f"""Based on the following context from a knowledge base about Venera AI, please provide a clear and accurate answer to the user's question.

User Question: {query}

Context Information:
{context}

Instructions:
1. Use only the information provided in the context above
2. If the context doesn't contain enough information to answer the question, say so
3. Provide a clear, coherent, and well-structured answer
4. Be concise but comprehensive
5. If there are multiple relevant pieces of information, synthesize them logically
6. IMPORTANT: Respond in the same language as the user's question. If the question is in a non-English language, provide your answer in that same language.

Answer:"""

        # Generate answer using LLM
        response = llm.invoke(prompt)
        return response.content
        
    except Exception as e:
        print(f"Error generating LLM answer: {e}")
        return None

def query_qa_pinecone(query, index_name="venera-ai-qa", k=2, use_llm=True):
    """Query Q&A database in Pinecone"""
    try:
        # Get the existing index
        index = pc.Index(index_name)
        
        # Generate query embedding
        query_embedding = embeddings.embed_query(query)
        
        print(f"\nQuery: {query}")
        print(f"Query embedding dimension: {len(query_embedding)}")
        
        # Search for similar chunks in the default namespace
        results = index.query(
            vector=query_embedding,
            top_k=k,
            include_metadata=True,
            namespace="default"
        )
        
        print(f"Found {len(results.matches)} relevant chunks:")
        print("-" * 50)
        
        if len(results.matches) == 0:
            print("No matches found.")
            return results
        
        # Show raw chunks first
        print(f"📚 RETRIEVED CHUNKS FROM PINECONE:")
        print("-" * 50)
        for i, match in enumerate(results.matches, 1):
            print(f"Chunk {i} (Score: {match.score:.3f}):")
            print(f"Question: {match.metadata['question']}")
            print(f"Answer: {match.metadata['answer']}")
            print(f"Chunk: {match.metadata.get('chunk_index', 'N/A')}/{match.metadata.get('total_chunks', 'N/A')}")
            print("-" * 30)
        
        # Generate LLM answer based on the retrieved chunks
        if use_llm:
            print("\n🤖 GENERATING ANSWER BASED ON RETRIEVED CHUNKS...")
            llm_answer = generate_llm_answer(query, results.matches)
            if llm_answer:
                print("\n" + "="*60)
                print("LLM GENERATED ANSWER:")
                print("="*60)
                print(llm_answer)
                print("="*60)
        
        return llm_answer
        
    except Exception as e:
        print(f"Error querying Pinecone: {e}")
        return None


app = FastAPI()

# Add CORS middleware to allow requests from Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins - you can restrict this to specific origins if needed
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

class QueryRequest(BaseModel):
    query: str

@app.post("/query")
async def query(request: QueryRequest):
    llm_answer = query_qa_pinecone(request.query)
    
    if llm_answer:
        return {
            "query": request.query,
            "answer": llm_answer
        }
    
    return {"error": "No answer generated"}



@app.get("/")
async def root():
    return {"message": "Hello World"}