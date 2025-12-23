"""FastAPI application entry point."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.models import ChatRequest, ChatResponse, SkillResult
from app.llm_service import LLMService
from app.skill_orchestrator import SkillOrchestrator

app = FastAPI(title="BizLaunch Navigator API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
llm_service = LLMService()
skill_orchestrator = SkillOrchestrator()


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "BizLaunch Navigator API", "status": "running"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint that processes user queries and orchestrates skill calls.
    
    Args:
        request: ChatRequest with user message and optional conversation history
        
    Returns:
        ChatResponse with results from skill executions
    """
    import time
    start_time = time.time()
    print(f"\n{'='*60}")
    print(f"[{time.strftime('%H:%M:%S')}] NEW REQUEST: {request.message[:50]}...")
    print(f"{'='*60}")
    
    try:
        # Extract parameters using LLM
        print(f"[{time.strftime('%H:%M:%S')}] Step 1: Extracting parameters with LLM...")
        llm_start = time.time()
        extracted = llm_service.extract_parameters(
            request.message,
            request.conversation_history
        )
        llm_time = time.time() - llm_start
        print(f"[{time.strftime('%H:%M:%S')}] ✓ LLM extraction completed in {llm_time:.2f}s")
        print(f"   Skills to call: {extracted.skills_to_call}")
        print(f"   Parameters: {extracted.parameters}")
        
        # If critical information is missing, return follow-up questions as chat message
        if extracted.missing_info and not extracted.skills_to_call:
            print(f"[{time.strftime('%H:%M:%S')}] Missing info, returning follow-up questions")
            # Format follow-up questions as a conversational message
            # Join with single newline since LLM generates empty strings for spacing
            follow_up_message = "\n".join(extracted.missing_info)
            return ChatResponse(
                message=follow_up_message,
                skills_executed=[],
                results={},
                follow_up_questions=[]  # Empty so it doesn't show in separate section
            )
        
        # Execute skills
        results_dict = {}
        if extracted.skills_to_call:
            print(f"[{time.strftime('%H:%M:%S')}] Step 2: Executing {len(extracted.skills_to_call)} skill(s)...")
            skills_start = time.time()
            results_dict = await skill_orchestrator.execute_skills(
                extracted.skills_to_call,
                extracted.parameters
            )
            skills_time = time.time() - skills_start
            print(f"[{time.strftime('%H:%M:%S')}] ✓ Skills executed in {skills_time:.2f}s")
        
        # Convert SkillResult objects to dict for response
        results_response = {
            skill_name: {
                "skill_name": result.skill_name,
                "success": result.success,
                "data": result.data,
                "error": result.error
            }
            for skill_name, result in results_dict.items()
        }
        
        # Generate summary message
        print(f"[{time.strftime('%H:%M:%S')}] Step 3: Generating summary...")
        summary = llm_service.generate_summary(results_response)
        
        # Check if we still need follow-up questions
        follow_ups = extracted.missing_info.copy()
        
        # Add follow-ups if any skills failed due to missing parameters
        for skill_name, result in results_dict.items():
            if not result.success and "required" in result.error.lower():
                follow_ups.append(f"Could you provide more details for {skill_name.replace('_', ' ')}?")
        
        total_time = time.time() - start_time
        print(f"[{time.strftime('%H:%M:%S')}] ✓ REQUEST COMPLETED in {total_time:.2f}s")
        print(f"{'='*60}\n")
        
        return ChatResponse(
            message=summary,
            skills_executed=extracted.skills_to_call,
            results=results_response,
            follow_up_questions=follow_ups
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
    except Exception as e:
        import traceback
        print(f"Error in chat endpoint: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

