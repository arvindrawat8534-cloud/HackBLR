import os
from langchain.chains import LLMChain
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from qdrant_client_helper import search_codebase

class VoiceAgent:
    def __init__(self):
        # We check if a Groq API key is provided
        groq_api_key = os.getenv("GROQ_API_KEY")
        self.mock = not bool(groq_api_key)

        if not self.mock:
            # Connect using OpenAI's wrapper to Groq's lightning fast endpoint
            self.llm = ChatOpenAI(
                temperature=0.0, 
                model_name="llama-3.1-8b-instant", 
                openai_api_base="https://api.groq.com/openai/v1",
                openai_api_key=groq_api_key
            )
        
        self.prompt = PromptTemplate(
            input_variables=["context", "query"],
            template="""You are a brilliant, friendly AI Assistant with an audio voice.
While you specialize in software engineering, you must be able to answer any generic question the user asks.
Respond in a highly conversational, natural tone. Keep your responses concise since they will be spoken aloud! DO NOT output markdown formatting like asterisks or backticks—just natural spoken words.

Optional Code Context (if empty, ignore it completely):
---------------------
{context}
---------------------

User asks: {query}
Agent response:"""
        )
        if not self.mock:
            self.chain = LLMChain(llm=self.llm, prompt=self.prompt)
    
    def process_query(self, query: str) -> str:
        if self.mock:
            q = query.lower()
            if "hello" in q or "hi " in q or "how are you" in q:
                return "Hello! I am doing great! Since you didn't give me an API key, I've connected myself directly to Wikipedia so I can answer your questions for free. Ask me about any topic!"
            elif "architecture" in q or "stack" in q or "built" in q:
                return "This system is built using Python FastAPI, Vite React, and Qdrant for semantic search."
            
            try:
                import wikipedia
                summary = wikipedia.summary(query, sentences=2)
                return summary
            except Exception as e:
                short_q = ' '.join(query.split()[:4])
                return f"I couldn't find a direct answer for '{short_q}'. Try asking me about a famous person, place, or computing topic!"
                
        # 1. Retrieve context from Qdrant
        context_docs = search_codebase(query)
        if context_docs:
            context_text = "\n".join([f"File: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in context_docs])
        else:
            context_text = ""
            
        try:
            # 2. Run LLM
            response = self.chain.run(context=context_text, query=query)
            return response
        except Exception as e:
            return f"I encountered an error trying to process that online: {str(e)[:50]}... Please check my API key configuration."

agent = VoiceAgent()
