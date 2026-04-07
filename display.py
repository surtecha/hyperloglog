from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, BarColumn, MofNCompleteColumn, TimeElapsedColumn, TextColumn
from rich.columns import Columns
from rich.align import Align
from rich import box


console = Console()


def _banner():
    lines = [
        "",
        "  [bold cyan]HyperLogLog[/bold cyan] [yellow]— probabilistic cardinality estimation[/yellow]",
        "",
        "  Counts [bold]unique elements[/bold] in a massive stream of data.",
        "  Instead of remembering every element (expensive), it uses",
        "  clever math to [bold]estimate[/bold] the count using tiny fixed memory.",
        "",
    ]
    console.print(Panel("\n".join(lines), border_style="cyan", padding=(0, 2)))
    console.print()


def _precision_hint():
    table = Table(box=box.SIMPLE, show_header=True, header_style="bold")
    table.add_column("b", style="cyan", justify="center")
    table.add_column("buckets", justify="right")
    table.add_column("memory used", justify="right")
    table.add_column("typical error", justify="right")
    table.add_column("", justify="left")

    rows = [
        ("8",  "256",   "256 B", "~3.25%", ""),
        ("10", "1024",  "1 KB",  "~1.63%", "[cyan]← default, good balance[/cyan]"),
        ("12", "4096",  "4 KB",  "~0.81%", ""),
        ("14", "16384", "16 KB", "~0.41%", ""),
    ]
    for r in rows:
        table.add_row(*r)

    console.print("  [bold]Precision parameter [cyan]b[/cyan][/bold]")
    console.print("  Higher [cyan]b[/cyan] = more accurate, but uses more memory.")
    console.print("  The memory stays fixed no matter how large your dataset is.\n")
    console.print(table)


def _ask_int(prompt, default, lo=None, hi=None):
    while True:
        raw = console.input(f"  {prompt} [yellow](default: {default})[/yellow]: ")
        raw = raw.strip()
        if not raw:
            return default
        try:
            value = int(raw)
            if lo is not None and value < lo:
                console.print(f"  [red]Please enter a value of at least {lo}.[/red]")
                continue
            if hi is not None and value > hi:
                console.print(f"  [red]Please enter a value of at most {hi}.[/red]")
                continue
            return value
        except ValueError:
            console.print("  [red]That doesn't look like a number — try again.[/red]")


def prompt_inputs():
    _banner()

    console.print("  [bold]Step 1 — Dataset size[/bold]")
    console.print("  How many elements should we stream through HyperLogLog?")
    console.print("  A portion will be duplicates, so true unique count will be lower.")
    console.print("  [yellow]Tip: try 500000 to start, or go up to 5000000 for a dramatic memory contrast.[/yellow]\n")

    size = _ask_int("Elements to stream", default=500000, lo=1000)

    console.print()
    console.print("  [bold]Step 2 — Precision[/bold]")
    _precision_hint()

    b = _ask_int("Precision b", default=10, lo=4, hi=16)

    console.print()
    return size, b


def _format_bytes(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n / 1024:.1f} KB"
    return f"{n / 1024 ** 2:.2f} MB"


def _stats_table(data):
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("label", no_wrap=True)
    table.add_column("value", justify="right", no_wrap=True)

    error_color = "green" if data["error_pct"] < 2 else "yellow" if data["error_pct"] < 5 else "red"
    ratio = data["set_bytes"] / data["hll_bytes"]

    table.add_row("[bold]True cardinality[/bold]", f"[white]{data['true_count']:,}[/white]")
    table.add_row("[bold]HLL estimate[/bold]",     f"[cyan]{data['estimated']:,}[/cyan]")
    table.add_row("[bold]Error[/bold]",            f"[{error_color}]{data['error_pct']:.4f}%[/{error_color}]")
    table.add_row("", "")
    table.add_row("Exact set memory",              f"[white]{_format_bytes(data['set_bytes'])}[/white]")
    table.add_row("HLL memory",                    f"[cyan]{_format_bytes(data['hll_bytes'])}[/cyan]")
    table.add_row("[bold]HLL is[/bold]",           f"[green]{ratio:.0f}× smaller[/green]")
    table.add_row("", "")
    table.add_row("Elapsed",                       f"[white]{data['elapsed']:.2f}s[/white]")

    return table


def run_display(runner_gen, total):
    progress = Progress(
        TextColumn("  [cyan]Ingesting[/cyan]"),
        BarColumn(bar_width=40),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=False,
    )

    task = progress.add_task("", total=total)

    with Live(console=console, refresh_per_second=20) as live:
        last_data = {}
        for data in runner_gen:
            last_data = data
            progress.update(task, completed=data["processed"])

            stats = _stats_table(data)
            live.update(
                Panel(
                    Columns([progress, stats], equal=False, expand=True),
                    title="[bold cyan]Streaming live[/bold cyan]",
                    subtitle="[yellow]HLL uses fixed memory — watch the ratio grow[/yellow]",
                    border_style="cyan",
                    padding=(1, 2),
                )
            )

    console.print()
    return last_data


def show_summary(data):
    table = Table(
        title="Final Report",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_style="bold",
        padding=(0, 2),
    )

    table.add_column("Metric")
    table.add_column("Value", justify="right")

    error_color = "green" if data["error_pct"] < 2 else "yellow" if data["error_pct"] < 5 else "red"
    ratio = data["set_bytes"] / data["hll_bytes"]

    table.add_row("Elements processed", f"{data['total']:,}")
    table.add_row("True cardinality",   f"{data['true_count']:,}")
    table.add_row("HLL estimate",       f"[cyan]{data['estimated']:,}[/cyan]")
    table.add_row("Absolute error",     f"[{error_color}]{abs(data['estimated'] - data['true_count']):,}[/{error_color}]")
    table.add_row("Error %",            f"[{error_color}]{data['error_pct']:.4f}%[/{error_color}]")
    table.add_row("", "")
    table.add_row("Exact set memory",   f"[white]{_format_bytes(data['set_bytes'])}[/white]")
    table.add_row("HLL memory",         f"[cyan]{_format_bytes(data['hll_bytes'])}[/cyan]")
    table.add_row("HLL is",             f"[green]{ratio:.0f}× smaller[/green]")
    table.add_row("Total time",         f"{data['elapsed']:.3f}s")

    console.print()
    console.print(Align.center(table))
    console.print()
    console.print(Align.center(
        Panel(
            f"  HyperLogLog estimated [bold]{data['total']:,}[/bold] streamed elements\n"
            f"  with only [cyan]{_format_bytes(data['hll_bytes'])}[/cyan] of memory — "
            f"[green]{ratio:.0f}×[/green] less than storing them exactly.\n"
            f"  Error was [bold][{error_color}]{data['error_pct']:.4f}%[/{error_color}][/bold].",
            border_style="green",
            padding=(0, 2),
        )
    ))
    console.print()