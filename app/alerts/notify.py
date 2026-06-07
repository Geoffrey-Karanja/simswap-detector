import subprocess
from rich.console import Console

console = Console()

def send_alert(phone: str, score: int, reasons: list[str]):
    reason_text = " | ".join(reasons)
    message = f"SIMSWAP ALERT: {phone} | Risk Score: {score} | {reason_text}"
    
    # desktop notification
    subprocess.run([
        "notify-send",
        "--urgency=critical",
        "--icon=dialog-warning",
        "SIM Swap Detected!",
        message
    ])
    
    # also print to terminal in red
    console.print(f"\n[bold red]ALERT![/bold red] {message}\n")
