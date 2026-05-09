import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from telegram.ext import Application
from .database import init_db, SessionLocal, User
from .bot import get_bot_handlers
from .tools import execute_tool
from .newsletter import generate_newsletter

# Fast MCP test endpoint model
class MCPTestRequest(BaseModel):
    tool_name: str
    tool_args: dict = {}

# Global Telegram application
telegram_app = None

async def send_weekly_newsletters(context):
    """Scheduled job to send newsletters to all active users."""
    print("Running weekly newsletter job...")
    db = SessionLocal()
    try:
        active_users = db.query(User).filter(User.is_active == True).all()
        for user in active_users:
            try:
                newsletter_content = await generate_newsletter(user)
                await context.bot.send_message(
                    chat_id=user.chat_id, 
                    text=newsletter_content, 
                    parse_mode='MarkdownV2'
                )
            except Exception as e:
                print(f"Failed to send weekly newsletter to user {user.chat_id}: {e}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("Initializing Database...")
    init_db()
    
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token or "your_" in token:
        print("WARNING: TELEGRAM_BOT_TOKEN not set properly. Bot will not start.")
        yield
        return
        
    global telegram_app
    telegram_app = Application.builder().token(token).build()
    
    # Add handlers
    for handler in get_bot_handlers():
        telegram_app.add_handler(handler)
        
    # Setup scheduler for weekly job (runs every Sunday at 18:00, or every minute for testing)
    # Using python-telegram-bot's JobQueue which uses APScheduler underneath
    job_queue = telegram_app.job_queue
    # We add a job that runs on an interval to satisfy "weekly" schedule
    # 604800 seconds = 1 week
    interval_seconds = int(os.getenv("SCHEDULER_INTERVAL_SECONDS", 604800))
    job_queue.run_repeating(send_weekly_newsletters, interval=interval_seconds, first=10)
    
    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()
    
    yield
    
    # Shutdown logic
    if telegram_app:
        await telegram_app.updater.stop()
        await telegram_app.stop()
        await telegram_app.shutdown()

app = FastAPI(lifespan=lifespan)

@app.post("/test-mcp-tool")
async def test_mcp_tool(request: MCPTestRequest):
    """Endpoint for evaluating MCP tools in isolation."""
    try:
        result = execute_tool(request.tool_name, request.tool_args)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
