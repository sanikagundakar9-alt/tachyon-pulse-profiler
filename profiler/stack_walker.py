import asyncio
import sys
import traceback
from collections import Counter
from typing import Dict, List, Any


class AsyncStackWalker:
    """
    Captures Python thread stack frames and asyncio coroutine await chains,
    aggregating them into folded stack format for Flamegraph visualization.
    """

    def __init__(self):
        self.stack_counts: Counter = Counter()

    def capture_thread_stacks(self) -> List[str]:
        """Captures current call stacks for all active Python threads."""
        folded_stacks = []
        frames = sys._current_frames()

        for thread_id, frame in frames.items():
            stack_parts = []
            # Walk back up the frame stack
            for f, _ in traceback.walk_stack(frame):
                func_name = f.f_code.co_name
                file_name = f.f_code.co_filename.split("\\")[-1].split("/")[-1]
                stack_parts.append(f"{func_name} ({file_name})")

            # Reverse so root caller is first: root;caller;callee
            stack_parts.reverse()
            if stack_parts:
                folded = ";".join(stack_parts)
                self.stack_counts[folded] += 1
                folded_stacks.append(folded)

        return folded_stacks

    def capture_async_tasks(self) -> List[Dict[str, Any]]:
        """Inspects active asyncio tasks and reconstructs their await chains."""
        tasks_info = []
        try:
            loop = asyncio.get_running_loop()
            all_tasks = asyncio.all_tasks(loop)
        except RuntimeError:
            return tasks_info

        for task in all_tasks:
            stack = task.get_stack()
            chain = [
                f"{frame.f_code.co_name} ({frame.f_code.co_filename.split('\\')[-1].split('/')[-1]})"
                for frame in stack
            ]
            if chain:
                folded_coro = f"asyncio_task:{task.get_name()};" + ";".join(chain)
                self.stack_counts[folded_coro] += 1

            tasks_info.append({
                "task_name": task.get_name(),
                "done": task.done(),
                "call_chain": chain
            })

        return tasks_info

    def get_folded_report(self) -> List[Dict[str, Any]]:
        """Returns aggregated stack samples sorted by frequency (top hotspots first)."""
        return [
            {"stack": stack, "samples": count}
            for stack, count in self.stack_counts.most_common()
        ]

    def export_folded_text(self, output_path: str = "stacks.folded") -> str:
        """Exports stacks in standard Flamegraph folded text format."""
        lines = [f"{stack} {count}" for stack, count in self.stack_counts.most_common()]
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return output_path