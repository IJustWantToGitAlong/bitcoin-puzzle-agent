# Multi-computer hardware inventory and workload governor

## Goal
Support friends' Windows and Linux computers with a common read-only hardware check first, then a worker that adapts to each machine without monopolizing it.

## Implemented foundation
- `python -m scripts.hardware_check` inventories CPU/RAM and NVIDIA GPUs visible through `nvidia-smi`. It emits JSON and conservative initial CPU-worker guidance.
- `scripts/workload_policy.py` evaluates a telemetry snapshot and returns CPU/GPU allow-or-pause decisions. It is side-effect-free: it does not launch, kill, or control processes.
- `tests/test_workload_policy.py` exercises fail-closed behavior, battery pause, RAM reserve, CPU ceiling, independent per-GPU limits, and missing GPU temperature.

## Policy defaults
- Missing or stale host telemetry pauses all compute.
- Pause on battery by default.
- Pause CPU work at or above 80% total CPU utilization.
- Reserve at least 2 GiB or 35% of installed RAM, whichever is larger.
- Pause an individual GPU at 80 C or when free VRAM is below 10%; unavailable GPU temperature or memory telemetry pauses that GPU only.
- The documented 72 C resume target requires a stateful controller with cooldown/hysteresis; it is not yet implemented by this stateless policy function.
- Users must always have a manual pause/stop control. Limits can be reduced; software must not change clocks, voltage, fan curves, or power limits.

## Next runtime milestone
A controller still needs trusted telemetry adapters, periodic sampling, a user-visible pause/resume control, bounded work batches, checkpointing, graceful child-process control, and watchdog/backoff. Do not connect this policy to an arbitrary command runner. The next worker should initially run a synthetic benchmark only, never a private-key search.

## Fleet architecture
- A coordinator issues short-lived, unique work leases to authenticated workers.
- Each worker reports device inventory, software version, benchmark result, lease progress, and health telemetry.
- Leases are idempotent and expire/requeue after missed heartbeats. The server rejects overlapping assignments.
- Results are verified independently before being marked complete.
- Worker identity is a random installation ID; do not collect account passwords, wallet seeds, private keys, or personal receiving addresses.
- Transport must use TLS; worker tokens are scoped, revocable, and stored using the OS credential store. Never place tokens in command-line arguments or logs.
- Dashboard shows each host's status, temperature, utilization, pause reason, completed work, and last heartbeat.

## Safety and honesty
The current repository does not yet contain a production CUDA Puzzle #71 search kernel or an operational distributed coordinator. The inventory script is not a miner, and the policy module does not itself control hardware. GPU address-generation benchmarks from other projects are not interchangeable with this project's candidate-check rate. Do not advertise a completion-time estimate until the exact worker has been benchmarked and independently verified.

The Puzzle #71 search interval is 2^70 candidates. Adding computers increases throughput but does not make a solution likely or guarantee a result. Any future reward-sharing arrangement is a separate agreement among participants and is not enforced by this software.

## Read-only live monitor (new)
Run `python -m scripts.workload_governor` to print live CPU, RAM, battery, and NVIDIA telemetry with policy decisions every five seconds. Use `--once` for a single report. Ctrl+C exits. The monitor is intentionally observational: it does not start, pause, or terminate another process. It requires two CPU samples before CPU utilization is available; missing power/battery data fails closed under the default policy.

The stateful governor adds hysteresis: after CPU load reaches the ceiling, it requires load at or below 65% for the configured cool period before reopening CPU permission. A GPU that reaches 80 C remains latched until temperature is at or below 72 C for the cool period; missing temperature or invalid/low VRAM latches that GPU. Defaults use a 60-second cool period. These decisions are advisory until a separately reviewed worker controller enforces them around bounded batches.
