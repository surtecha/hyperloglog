from estimator import HyperLogLog
from generator import generate_stream
from display import prompt_inputs, run_display, show_summary, console
from runner import run


def main():
    try:
        size, b = prompt_inputs()

        console.print("  [dim]Generating dataset...[/dim]")
        stream, true_unique = generate_stream(size)
        console.print(f"  [dim]Stream ready — {size:,} elements, {true_unique:,} unique.[/dim]\n")

        hll = HyperLogLog(b=b)
        runner_gen = run(stream, hll)
        last = run_display(runner_gen, total=size)

        show_summary(last)

    except KeyboardInterrupt:
        console.print("\n\n  [dim]Interrupted.[/dim]\n")


if __name__ == "__main__":
    main()