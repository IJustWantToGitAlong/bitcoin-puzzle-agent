# Multi-computer hardware inventory and workload governor

## Goal
Support friends' Windows and Linux computers with a common read-only hardware check first, then a worker that adapts to each machine without monopolizing it.

## Current first milestone
`python -m scripts.hardware_check` inventories the host CPU/RAM and NVIDIA GPUs visible through `nvidia-smi`. It emits JSON and conservative initial CPU-worker guidance. It does not launch work, access wallets, request a range, or scan Puzzle #71.

## Required worker policy before real compute is enabled
- Default to **Paused / benchmark-only** until the user explicitly opts in.
- CPU: begin at no more than half the estimated physical cores; expose a lower slider and a one-click pause.
- Memory: reserve at least 2 GiB or 35% of installed RAM, whichever is larger; cap per-worker allocations to the remaining headroom.
- NVIDIA GPU: read temperature, utilization, power, and free VRAM; pause GPU work at 80 C, resume only below 72 C after a cooldown, and stop new batches if free VRAM falls below 10%.
- Respect OS power-saver/battery state where detectable; default to pause on battery for laptops.
- Yield when the user is active or system load exceeds configured limits; never change clocks, voltage, fan curves, or power limits.
- Watchdog: heartbeat, bounded work batches, graceful checkpoint, restart backoff, and no duplicate work leases.
- Multi-GPU: independently budget each adapter. Never assume VRAM is pooled across cards.
- All limits must be configurable downward by the owner. No automatic overclocking or thermal-limit override.

## Fleet architecture
- A coordinator issues short-lived, unique work leases to authenticated workers.
- Each worker reports device inventory, software version, benchmark result, lease progress, and health telemetry.
- Leases are idempotent and expire/requeue after missed heartbeats. The server rejects overlapping assignments.
- Results are verified independently before being marked complete.
- Worker identity is a random installation ID; do not collect account passwords, wallet seeds, private keys, or personal receiving addresses.
- Transport must use TLS; worker tokens are scoped, revocable, and stored using the OS credential store. Never place tokens in command-line arguments or logs.
- Dashboard shows each host's status, temperature, utilization, pause reason, completed work, and last heartbeat.

## Safety and honesty
The current repository does not yet contain a production CUDA Puzzle #71 search kernel or an operational distributed coordinator. This inventory script is not a miner. GPU address-generation benchmarks from other projects are not interchangeable with this project's candidate-check rate. Do not advertise a completion-time estimate until the exact worker has been benchmarked and independently verified.

The Puzzle #71 search interval is (2^{70}) candidates. Adding computers increases throughput but does not make a solution likely or guarantee a result. Any future reward-sharing arrangement is a separate agreement among participants and is not enforced by this software.
