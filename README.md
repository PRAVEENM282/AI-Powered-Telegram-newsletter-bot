# AI-Powered Telegram Newsletter Bot

This project implements a Telegram bot that sends personalized college newsletters to users. It leverages a local Large Language Model (Ollama) and the Model Context Protocol (MCP) to dynamically fetch and summarize data regarding campus events, course reminders, and weather.

## Features
- **Local LLM**: Uses Ollama with `llama3.1:8b` for cost-effective and private natural language generation.
- **MCP Tools**: Integrates external data (Database and OpenWeatherMap API) via standard MCP tool definitions.
- **Automated Scheduling**: Uses APScheduler to send a weekly customized newsletter to all active users.
- **On-demand Delivery**: Users can request a newsletter at any time using the `/newsletter` command.

## Prerequisites
- Docker and Docker Compose
- Telegram Bot Token (from [@BotFather](https://core.telegram.org/bots#botfather))
- OpenWeatherMap API Key (free tier)

## Setup and Deployment

1. **Environment Variables**:
   Copy the example environment file and fill in your credentials.
   ```bash
   cp .env.example .env
   # Edit .env and insert your TELEGRAM_BOT_TOKEN and OPENWEATHERMAP_API_KEY
   ```

2. **Run Services**:
   The application is fully containerized. Run the following command to build and start the services:
   ```bash
   docker-compose up --build -d
   ```
   *Note: On the first run, the Ollama container will download the `llama3.1:8b` model, which might take several minutes depending on your internet connection.*

3. **Verify**:
   The `bot` container will wait for `ollama` to be healthy. Check the logs with:
   ```bash
   docker-compose logs -f
   ```

## Architecture
- **Bot/API Service**: A FastAPI application that embeds the Telegram Bot via `python-telegram-bot` and exposes an HTTP endpoint `/test-mcp-tool` for tool testing.
- **Database**: SQLite database managed via SQLAlchemy, with automated schema creation and seeding.
- **LLM Service**: An independent Ollama container exposing its API to the bot service.

## API Endpoints
- `POST /test-mcp-tool`: Executes a defined MCP tool. Provide JSON body `{"tool_name": "<name>", "tool_args": {}}`.
- `GET /health`: Returns the health status of the API server.
