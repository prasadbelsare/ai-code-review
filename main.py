import typer
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box
from agents.reviewer import review_code

app = typer.Typer()
console = Console()

def severity_color(severity: str) -> str:
    if severity == "HIGH":
        return "bold red"
    elif severity == "MEDIUM":
        return "bold yellow"
    else:
        return "bold green"

def severity_icon(severity: str) -> str:
    if severity == "HIGH":
        return "🟥"
    elif severity == "MEDIUM":
        return "🟧"
    else:
        return "✅"

@app.command()
def review(filename: str):
    path = Path(filename)

    if not path.exists():
        console.print(f"[red]Error: {filename} not found[/red]")
        raise typer.Exit()

    code = path.read_text()

    console.print(f"\n[bold]Reviewing[/bold] [cyan]{filename}[/cyan]...\n")

    result = review_code(code, filename=filename)

    # Count by severity
    high   = sum(1 for i in result.issues if i.severity == "HIGH")
    medium = sum(1 for i in result.issues if i.severity == "MEDIUM")
    low    = sum(1 for i in result.issues if i.severity == "LOW")

    # Print each issue
    for issue in result.issues:
        color = severity_color(issue.severity)
        icon  = severity_icon(issue.severity)
        console.print(f"{icon} [{color}]{issue.severity}[/{color}]  —  [cyan]{issue.filename}:{issue.line}[/cyan]")
        console.print(f"   {issue.message}")
        console.print(f"   [dim]Fix: {issue.suggestion}[/dim]\n")

    # Summary line
    console.rule()
    console.print(
        f"[bold]{len(result.issues)} issues[/bold]  ·  "
        f"[red]{high} high[/red]  ·  "
        f"[yellow]{medium} medium[/yellow]  ·  "
        f"[green]{low} low[/green]"
    )

if __name__ == "__main__":
    app()