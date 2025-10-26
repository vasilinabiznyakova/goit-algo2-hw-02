from typing import List, Dict
from dataclasses import dataclass, field

# Develop a program to optimize the 3D printing job queue, taking into account priorities and technical limitations of the printer, using a greedy algorithm.

#Complexity
# Time: O(n log n) due to sorting + O(n) for batch packing → dominated by O(n log n) ).
# Space: O(n) for the job list + O(k) for the current batch.


@dataclass(order=True)
class PrintJob:
    # order=True allows automatic sorting (we sort mainly by priority)
    priority: int
    idx: int = field(compare=False)  # preserve original input order
    id: str = field(compare=False)
    volume: float = field(compare=False)
    print_time: int = field(compare=False)


@dataclass
class PrinterConstraints:
    max_volume: float
    max_items: int


def optimize_printing(print_jobs: List[Dict], constraints: Dict) -> Dict:
    """
    Optimizes the 3D printer job queue according to priorities and printer constraints.
    Greedy strategy:
      - Process higher-priority jobs first.
      - Fill each print batch until volume or item limits are reached.
      - The print time of a batch equals the longest print time among its models.
      - Batches are printed sequentially.
    """
    # Validate printer constraints
    pc = PrinterConstraints(**constraints)
    if pc.max_volume <= 0 or pc.max_items <= 0:
        raise ValueError(
            "Invalid printer constraints: max_volume and max_items must be > 0."
        )

    # Convert dict jobs to dataclass objects
    jobs: List[PrintJob] = []
    for i, j in enumerate(print_jobs):
        if j["volume"] <= 0 or j["print_time"] <= 0:
            raise ValueError(f"Job {j['id']}: volume and print_time must be > 0.")
        if j["priority"] not in (1, 2, 3):
            raise ValueError(f"Job {j['id']}: priority must be 1, 2, or 3.")
        jobs.append(
            PrintJob(
                id=j["id"],
                volume=float(j["volume"]),
                priority=int(j["priority"]),
                print_time=int(j["print_time"]),
                idx=i,
            )
        )

    # Sort by priority (1 → 3), keeping the original order within each priority
    jobs.sort()  # dataclass(order=True) handles this automatically

    print_order: List[str] = []
    total_time = 0

    # Temporary storage for the current print batch
    batch: List[PrintJob] = []
    batch_volume = 0.0

    # Helper to finalize a batch (add its time and clear it)
    def flush_batch():
        nonlocal total_time, print_order, batch, batch_volume
        if not batch:
            return
        # The batch print time equals the longest job in the batch
        batch_time = max(job.print_time for job in batch)
        total_time += batch_time
        # Add all job IDs from this batch to the final print order
        print_order.extend([job.id for job in batch])
        # Reset batch state
        batch = []
        batch_volume = 0.0

    # Greedy packing into batches
    for job in jobs:
        # If the current job doesn’t fit, print the current batch first
        if batch and (
            batch_volume + job.volume > pc.max_volume or len(batch) + 1 > pc.max_items
        ):
            flush_batch()

        # If job is too large to fit even alone → print it as a separate single-item batch
        if not batch and (job.volume > pc.max_volume):
            print_order.append(job.id)
            total_time += job.print_time
            continue

        # Add job to the current batch if it fits
        if batch_volume + job.volume <= pc.max_volume and len(batch) < pc.max_items:
            batch.append(job)
            batch_volume += job.volume
        else:
            # If it still doesn’t fit, flush the batch and start a new one
            flush_batch()
            batch.append(job)
            batch_volume = job.volume

    # Print any remaining batch
    flush_batch()

    return {"print_order": print_order, "total_time": total_time}


# ----------------------- Testing -----------------------


def test_printing_optimization():
    # Test 1: Jobs with the same priority
    test1_jobs = [
        {"id": "M1", "volume": 100, "priority": 1, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 1, "print_time": 150},
    ]

    # Test 2: Jobs with different priorities
    test2_jobs = [
        {"id": "M1", "volume": 100, "priority": 2, "print_time": 120},  # lab work
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},  # thesis
        {
            "id": "M3",
            "volume": 120,
            "priority": 3,
            "print_time": 150,
        },  # personal project
    ]

    # Test 3: Jobs exceeding printer limits
    test3_jobs = [
        {"id": "M1", "volume": 250, "priority": 1, "print_time": 180},
        {"id": "M2", "volume": 200, "priority": 1, "print_time": 150},
        {"id": "M3", "volume": 180, "priority": 2, "print_time": 120},
    ]

    constraints = {"max_volume": 300, "max_items": 2}

    print("Test 1 (same priority):")
    result1 = optimize_printing(test1_jobs, constraints)
    print(f"Print order: {result1['print_order']}")
    print(f"Total time: {result1['total_time']} minutes")

    print("\nTest 2 (different priorities):")
    result2 = optimize_printing(test2_jobs, constraints)
    print(f"Print order: {result2['print_order']}")
    print(f"Total time: {result2['total_time']} minutes")

    print("\nTest 3 (constraint overflow):")
    result3 = optimize_printing(test3_jobs, constraints)
    print(f"Print order: {result3['print_order']}")
    print(f"Total time: {result3['total_time']} minutes")


if __name__ == "__main__":
    test_printing_optimization()
