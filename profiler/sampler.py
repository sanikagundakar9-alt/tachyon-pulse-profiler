import time
import psutil
from datetime import datetime
from typing import Dict, List, Any


class TachyonSampler:
    """
    External Low-Overhead PID Sampler Engine.
    Attaches to a live target process ID without modifying or pausing target code.
    """

    def __init__(self, pid: int, interval_ms: int = 50):
        self.pid = pid
        self.interval_sec = interval_ms / 1000.0
        try:
            self.process = psutil.Process(pid)
        except psutil.NoSuchProcess:
            raise ValueError(f"Target process with PID {pid} not found.")

    def capture_samples(self, duration_sec: int = 10) -> Dict[str, Any]:
        """Samples CPU, threads, and memory metrics over the given duration."""
        samples: List[Dict[str, Any]] = []
        start_time = time.perf_counter()
        end_time = start_time + duration_sec

        # Prime cpu_percent measurement
        self.process.cpu_percent(interval=None)

        while time.perf_counter() < end_time:
            try:
                with self.process.oneshot():
                    cpu = self.process.cpu_percent(interval=None)
                    mem_mb = round(self.process.memory_info().rss / (1024 * 1024), 2)
                    num_threads = self.process.num_threads()
                    status = self.process.status()

                samples.append({
                    "timestamp": datetime.now().isoformat(),
                    "cpu_percent": cpu,
                    "memory_mb": mem_mb,
                    "threads": num_threads,
                    "status": status
                })
            except psutil.NoSuchProcess:
                break

            time.sleep(self.interval_sec)

        elapsed = round(time.perf_counter() - start_time, 2)
        avg_cpu = round(sum(s["cpu_percent"] for s in samples) / max(len(samples), 1), 2)
        peak_mem = max((s["memory_mb"] for s in samples), default=0.0)

        return {
            "pid": self.pid,
            "process_name": self.process.name(),
            "duration_sec": elapsed,
            "total_samples": len(samples),
            "avg_cpu_percent": avg_cpu,
                    "peak_memory_mb": peak_mem,
            "samples": samples
        }