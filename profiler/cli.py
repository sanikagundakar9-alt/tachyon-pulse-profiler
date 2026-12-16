import argparse
import json
import sys
from profiler.sampler import TachyonSampler


def main():
    parser = argparse.ArgumentParser(
        prog="tachyon-pulse",
        description="TachyonPulse: Zero-Overhead Production Async & Thread Profiler"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 'attach' subcommand
    attach_parser = subparsers.add_parser("attach", help="Attach profiler to a live Python PID")
    attach_parser.add_argument("--pid", type=int, required=True, help="Target Process ID (PID)")
    attach_parser.add_argument("--duration", type=int, default=10, help="Profiling duration in seconds")
    attach_parser.add_argument("--interval", type=int, default=50, help="Sampling interval in milliseconds")
    attach_parser.add_argument("--out", type=str, default="profile_output.json", help="Output JSON file")

    args = parser.parse_args()

    if args.command == "attach":
        print(f"[TachyonPulse] Attaching externally to PID {args.pid} for {args.duration}s...")
        try:
            sampler = TachyonSampler(pid=args.pid, interval_ms=args.interval)
            report = sampler.capture_samples(duration_sec=args.duration)

            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)

            print(f"[TachyonPulse] Capture complete! Collected {report['total_samples']} samples.")
            print(f"  -> Avg CPU: {report['avg_cpu_percent']}% | Peak Memory: {report['peak_memory_mb']} MB")
            print(f"  -> Report saved to: {args.out}")
        except ValueError as e:
            print(f"[Error] {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()