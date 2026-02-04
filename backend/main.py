from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.models import (
    DebateRequest, DebateResponse, Argument,
    SummaryRequest, SummaryResponse, HealthResponse
)
from backend.services.llm_service import LLMService
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Debate Platform API",
    description="Backend API for multi-agent AI debate system",
    version="1.0.0"
)

# Add CORS middleware to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint"""
    return HealthResponse(
        status="healthy",
        message="AI Debate Platform API is running"
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="All systems operational"
    )

@app.post("/api/debate/start", response_model=DebateResponse)
async def start_debate(request: DebateRequest):
    """
    Start a new debate between two AI agents
    
    - **topic**: The debate topic
    - **position1**: First agent's position
    - **position2**: Second agent's position
    - **rounds**: Number of debate rounds (1-5)
    - **api_key**: Groq API key
    """
    try:
        # Validate rounds
        if request.rounds < 1 or request.rounds > 5:
            raise HTTPException(status_code=400, detail="Rounds must be between 1 and 5")
        
        # Initialize LLM service
        llm_service = LLMService(api_key=request.api_key)
        
        history = []
        context = ""
        
        for round_num in range(1, request.rounds + 1):
            # Agent 1 argues
            if round_num == 1:
                prompt1 = llm_service.create_debate_prompt(
                    topic=request.topic,
                    position=request.position1,
                    round_num=round_num
                )
            else:
                prompt1 = llm_service.create_debate_prompt(
                    topic=request.topic,
                    position=request.position1,
                    round_num=round_num,
                    context=context
                )
            
            arg1 = llm_service.generate_response(prompt1)
            
            if not arg1:
                raise HTTPException(status_code=500, detail="Failed to generate Agent 1 response")
            
            history.append(Argument(
                agent=request.position1,
                text=arg1,
                round=round_num
            ))
            
            # Agent 2 responds
            prompt2 = llm_service.create_debate_prompt(
                topic=request.topic,
                position=request.position2,
                round_num=round_num,
                opponent_arg=arg1
            )
            
            arg2 = llm_service.generate_response(prompt2)
            
            if not arg2:
                raise HTTPException(status_code=500, detail="Failed to generate Agent 2 response")
            
            history.append(Argument(
                agent=request.position2,
                text=arg2,
                round=round_num
            ))
            
            # Update context with last 4 arguments
            recent_history = history[-4:]
            context = "\n".join([f"{h.agent}: {h.text}" for h in recent_history])
        
        return DebateResponse(
            history=history,
            status="success",
            total_rounds=request.rounds
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/api/debate/summary", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    Generate a summary and declare winner of the debate
    
    - **topic**: The debate topic
    - **position1**: First agent's position
    - **position2**: Second agent's position
    - **transcript**: Full debate transcript
    - **api_key**: Groq API key
    """
    try:
        llm_service = LLMService(api_key=request.api_key)
        
        prompt = llm_service.create_summary_prompt(
            topic=request.topic,
            position1=request.position1,
            position2=request.position2,
            transcript=request.transcript
        )
        
        summary = llm_service.generate_response(prompt, max_tokens=500)
        
        if not summary:
            raise HTTPException(status_code=500, detail="Failed to generate summary")
        
        return SummaryResponse(
            summary=summary,
            status="success"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)