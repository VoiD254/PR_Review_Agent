import os
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from app.api_routes import router as api_router
from app.core.diff_parser import parse_diff_to_filediffs
from app.agents.unified_reviewer import UnifiedReviewer

load_dotenv()

app = FastAPI(
    title="PR Reviewer",
    description="Fast Mode + Deep Mode (LangGraph Orchestration) PR reviewer",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"status": "ok", "message": "PR Review Agent API running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))
    }

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"error": str(exc)}
    )


@app.exception_handler(RuntimeError)
async def runtime_error_handler(request: Request, exc: RuntimeError):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc)}
    )

# @app.get("/test-fast")
# async def test_fast():
#     SAMPLE_DIFF = """\
# diff --git a/app/demo.py b/app/demo.py
# index 1111111..2222222 100644
# --- a/app/demo.py
# +++ b/app/demo.py
# @@ -1,2 +1,2 @@
# -def add(a,b):
# -    return a + b
# +def add(a, b):
# +    return a + b + 1   # maybe a logic bug?
# """


#     file_diffs = parse_diff_to_filediffs(SAMPLE_DIFF)

#     reviewer = UnifiedReviewer(provider="gemini", model="gemini-2.5-pro",mode="fast")
    
#     response = await reviewer.review(
#         file_diffs=file_diffs,
#         source="manual"
#     )

#     # Return the whole ReviewResponse
#     return response.model_dump()

app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))