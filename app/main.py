from fastapi import FastAPI
from app.routes.webhook import router
from rich.console import Console

console = Console()

app = FastAPI(title="SIM Swap Detector", version="1.0.0")
app.include_router(router)

@app.on_event("startup")
async def startup():
    console.print("[bold green]SIM Swap Detector running...[/bold green]")
    console.print("[dim]Listening on http://localhost:8000[/dim]")
    console.print("[dim]Webhook endpoint: POST /webhook/mpesa[/dim]\n")

@app.get("/health")
async def health():
    return {"status": "ok"}
