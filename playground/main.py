"""
Observability Playground — CLI

Usage:
  python main.py create --template healthcare
  python main.py create --describe "A fintech startup with MongoDB transactions and Postgres user accounts"
  python main.py teardown
  python main.py templates
"""

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from generator import generate, list_templates
from orchestrator import start, wait_healthy, teardown as do_teardown, connection_strings
from populator import populate

console = Console()


def cmd_create(args: argparse.Namespace) -> None:
    if not args.template and not args.describe:
        console.print("[red]Provide --template <name> or --describe \"<description>\"[/red]")
        sys.exit(1)

    # 1. Generate spec
    with console.status("[bold cyan]Generating enterprise schema...[/bold cyan]"):
        spec = generate(template=args.template, description=args.describe)

    console.print(Panel(
        f"[bold]{spec.enterprise}[/bold]\n{spec.description}\n\n"
        + "\n".join(f"  [cyan]{s.type}[/cyan]  {s.name}  :{s.port}" for s in spec.services),
        title="[green]Playground Spec[/green]",
        expand=False,
    ))

    # 2. Start containers
    with console.status("[bold cyan]Starting Docker containers...[/bold cyan]"):
        start(spec)

    # 3. Wait for health
    with console.status("[bold cyan]Waiting for containers to be healthy...[/bold cyan]"):
        wait_healthy(spec)

    console.print("[green]All containers healthy.[/green]")

    # 4. Populate
    conns = connection_strings(spec)
    with console.status("[bold cyan]Populating databases with synthetic data...[/bold cyan]"):
        populate(spec, conns)

    console.print("[green]Databases populated.[/green]")

    # 5. Print connection strings
    table = Table(title="Connection Strings", show_header=True, header_style="bold magenta")
    table.add_column("Service", style="cyan")
    table.add_column("Type", style="yellow")
    table.add_column("Connection String", style="white")

    for s in spec.services:
        conn = conns.get(s.name, "—")
        table.add_row(s.name, s.type, conn)

    console.print(table)
    console.print("\n[bold green]Playground ready.[/bold green] The observer can now connect to these systems.")
    console.print("Run [bold]python main.py teardown[/bold] when done.\n")


def cmd_teardown(_args: argparse.Namespace) -> None:
    with console.status("[bold red]Tearing down playground...[/bold red]"):
        do_teardown()
    console.print("[green]Playground torn down. All containers and volumes removed.[/green]")


def cmd_templates(_args: argparse.Namespace) -> None:
    templates = list_templates()
    if not templates:
        console.print("[yellow]No templates found.[/yellow]")
        return
    console.print("\n[bold]Available templates:[/bold]")
    for t in templates:
        console.print(f"  [cyan]{t}[/cyan]")
    console.print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Observability Playground — synthetic enterprise generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="command")

    # create
    create_p = sub.add_parser("create", help="Spin up a synthetic enterprise")
    create_p.add_argument("--template", metavar="NAME", help="Use a named template")
    create_p.add_argument("--describe", metavar="TEXT", help="Describe an enterprise in natural language")

    # teardown
    sub.add_parser("teardown", help="Stop and remove all playground containers")

    # templates
    sub.add_parser("templates", help="List available templates")

    args = parser.parse_args()

    if args.command == "create":
        cmd_create(args)
    elif args.command == "teardown":
        cmd_teardown(args)
    elif args.command == "templates":
        cmd_templates(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
