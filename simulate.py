import requests
import time
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()
BASE = "http://localhost:8000/webhook/mpesa"

scenarios = [
    {
        "label": "Normal transaction — Nairobi, Samsung",
        "payload": {
            "phone": "254711000001",
            "device_fingerprint": "samsung-galaxy-s23",
            "region": "Nairobi",
            "status": "success",
            "amount": 2500,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "Same phone, same device — looks fine",
        "payload": {
            "phone": "254711000001",
            "device_fingerprint": "samsung-galaxy-s23",
            "region": "Nairobi",
            "status": "success",
            "amount": 1000,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "SIM SWAP — device changed, region jumped to Mombasa",
        "payload": {
            "phone": "254711000001",
            "device_fingerprint": "iphone-15-pro",
            "region": "Mombasa",
            "status": "success",
            "amount": 45000,
            "transaction_type": "B2C"
        }
    },
    {
        "label": "Attacker hammering auth — failure 1",
        "payload": {
            "phone": "254722000002",
            "device_fingerprint": "unknown-device",
            "region": "Nakuru",
            "status": "failed",
            "amount": 0,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "Attacker hammering auth — failure 2",
        "payload": {
            "phone": "254722000002",
            "device_fingerprint": "unknown-device",
            "region": "Nakuru",
            "status": "failed",
            "amount": 0,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "Attacker hammering auth — failure 3",
        "payload": {
            "phone": "254722000002",
            "device_fingerprint": "unknown-device",
            "region": "Nakuru",
            "status": "failed",
            "amount": 0,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "Attacker hammering auth — failure 4 (burst triggered)",
        "payload": {
            "phone": "254722000002",
            "device_fingerprint": "unknown-device",
            "region": "Nakuru",
            "status": "failed",
            "amount": 0,
            "transaction_type": "STK_PUSH"
        }
    },
    {
        "label": "Velocity attack — rapid fire same number",
        "payload": {
            "phone": "254733000003",
            "device_fingerprint": "tecno-camon-20",
            "region": "Eldoret",
            "status": "success",
            "amount": 500,
            "transaction_type": "STK_PUSH"
        },
        "repeat": 5
    },
]

def risk_color(risk: str) -> str:
    return {"LOW": "green", "MEDIUM": "yellow", "HIGH": "bold red"}[risk]

def run():
    console.rule("[bold cyan]SIM Swap Detector — Live Simulation[/bold cyan]")
    console.print()

    table = Table(box=box.ROUNDED, show_lines=True, header_style="bold cyan")
    table.add_column("Event", style="dim", width=42)
    table.add_column("Phone", width=16)
    table.add_column("Score", justify="center", width=7)
    table.add_column("Risk", justify="center", width=8)
    table.add_column("Reasons", width=40)

    for scenario in scenarios:
        repeat = scenario.get("repeat", 1)
        for i in range(repeat):
            label = scenario["label"] if repeat == 1 else f"{scenario['label']} [{i+1}/{repeat}]"
            console.print(f"[dim]→ {label}[/dim]")

            try:
                res = requests.post(BASE, json=scenario["payload"], timeout=5)
                data = res.json()

                score = data["score"]
                risk = data["risk"]
                reasons = "\n".join(data["reasons"]) if data["reasons"] else "—"
                color = risk_color(risk)

                table.add_row(
                    label,
                    data["phone"],
                    f"[{color}]{score}[/{color}]",
                    f"[{color}]{risk}[/{color}]",
                    reasons
                )
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")

            time.sleep(0.3)

    console.print()
    console.print(table)
    console.rule("[bold green]Simulation complete[/bold green]")

if __name__ == "__main__":
    run()
