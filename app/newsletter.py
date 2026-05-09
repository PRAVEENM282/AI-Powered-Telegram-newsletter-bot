import os
from jinja2 import Environment, FileSystemLoader
from .tools import execute_tool
from .llm import generate_text

# Set up Jinja2 environment
current_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(os.path.dirname(current_dir), "templates")
env = Environment(loader=FileSystemLoader(template_dir))

def escape_markdown_v2(text: str) -> str:
    """Escape special characters for Telegram MarkdownV2."""
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    # Only escape if not already formatted appropriately or blindly escape
    # For simplicity, we can do a naive replace, but we need to ensure we don't break markdown headers we're adding.
    # A safer approach for LLM output is to escape all problematic chars, but we want the headers to work.
    # We will format the headers separately in generate_newsletter.
    res = ""
    for char in text:
        if char in escape_chars:
            res += f"\\{char}"
        else:
            res += char
    return res

async def generate_newsletter(user) -> str:
    """Generate a full newsletter for a specific user."""
    
    # 1. Fetch data using MCP tools
    events_data = execute_tool("get_campus_events", {})
    courses_data = execute_tool("get_course_reminders", {"program": user.program})
    weather_data = execute_tool("get_weather_forecast", {"location": os.getenv("WEATHER_LOCATION")})
    dining_data = execute_tool("get_dining_specials", {})
    
    # 2. Render templates to create prompts
    events_template = env.get_template("events.jinja2")
    courses_template = env.get_template("courses.jinja2")
    weather_template = env.get_template("weather.jinja2")
    dining_template = env.get_template("dining.jinja2")
    
    events_prompt = events_template.render(events=events_data)
    courses_prompt = courses_template.render(courses=courses_data, program=user.program)
    weather_prompt = weather_template.render(forecast=weather_data.get("forecast", []), location=weather_data.get("location", ""))
    dining_prompt = dining_template.render(specials=dining_data)
    
    # 3. Generate content via LLM
    events_summary = await generate_text(events_prompt)
    courses_summary = await generate_text(courses_prompt)
    weather_summary = await generate_text(weather_prompt)
    dining_summary = await generate_text(dining_prompt)
    
    # 4. Format the final message in MarkdownV2
    message = (
        f"*Events This Week*\n"
        f"{escape_markdown_v2(events_summary)}\n\n"
        f"*Course Reminders*\n"
        f"{escape_markdown_v2(courses_summary)}\n\n"
        f"*Weather Outlook*\n"
        f"{escape_markdown_v2(weather_summary)}\n\n"
        f"*Campus Dining Specials*\n"
        f"{escape_markdown_v2(dining_summary)}"
    )
    
    return message
