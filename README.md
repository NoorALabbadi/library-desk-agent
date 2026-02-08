# Library Desk Agent (Local) — Chat UI + Tools + SQLite

A local Library Desk Agent that stores chat sessions and can call tools that read/write an SQLite database.

## Project Structure

- `/app`  
  Frontend chat UI (served by FastAPI as static files)
- `/server`  
  Backend (agent, tools, REST endpoints)
- `/db`  
  SQLite database file: `db/library.db`
- `/prompts`  
  `system.txt` system prompt
- `.env.example`  
  Environment variables template

---

## Requirements

- Python 3.10+ (recommended)
- SQLite (comes with most OS; or use built-in Python sqlite)
- Recommended: conda environment

## Setup (Step-by-step)

### Create & activate environment
**conda:**
conda create -n mlproj python=3.11 -y
conda activate mlproj

Install dependencies:
pip install -r requirements.txt

**Environment Variables:**
Create a .env file at the project root


## Database Initialization & Seed

Initialize the database and insert seed data:
`python -m server.init_db`
This creates db/library.db and seeds:
10 books
6 customers
4 orders
Related order items
Chat tables (messages, tool_calls)

## Running the Server
Start the FastAPI server:
`python -m uvicorn server.main:app --reload --port 8000`

The application will be available at:
Chat UI:
http://127.0.0.1:8000/
API documentation (Swagger):
http://127.0.0.1:8000/docs
Health check:
http://127.0.0.1:8000/health

## Chat UI
The Chat UI consists of:

- Left panel
    Create new chat session

    Refresh and select existing sessions

- Center panel
    Chat conversation

    Message input

- How to test the UI

    Open the Chat UI in the browser

    Click New session

    Send a message

    Messages are stored locally in SQLite

    Sessions can be reloaded from the left panel


## Backend Tools
The agent can call the following tools:
- find_books — search by title or author
- create_order — create order and reduce stock
- restock_book — increase stock
- update_price — update book price
- order_status — view order summary
- inventory_summary — view low-stock items
