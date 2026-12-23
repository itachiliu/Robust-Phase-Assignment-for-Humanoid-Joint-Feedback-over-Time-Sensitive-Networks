# Robust phase assignment for humanoid joint feedback

This repository contains the experiments for a fixed TSN gate schedule. Each acquisition task releases several joint reports. The scripts compare consecutive and cyclic assignments of reporting phases under shared task delays.

## Check the published results

Run the following command from the repository root with Python 3.10 or later. It uses the standard library, including lzma. Leave assertions enabled.

    python reproduce.py

The check extracts reference.tar.xz into a temporary directory. It checks 146,880 scheduling decisions, replays all 64 subsets for 248 sampled cases, and compares the cyclic formula against 73,440 cases. It also checks the single-schedule example and the 32-schedule event simulation separately. No simulator or switch hardware is required for this step.

| Experiment | Expected result |
| --- | --- |
| Two late groups, 12 µs extra delay | 3,255 block and 9,332 cyclic schedules pass |
| Single-schedule replay | 3,072 completion timestamps match |
| Stratified replay | 16,384 cycles, 393,216 timestamps, 0 ns maximum absolute difference |
| Unequal groups | Rotation raises the failure threshold on 18 schedules, ties on 12 and lowers it on 2 |

The 32 schedules were sampled equally from four strata. Of the 393,216 frame completions, 356,794 met the deadline and 36,422 occurred in the logging drain. The timestamp comparison checks departure order. The sample does not estimate field reliability.

## Rebuild the numerical results

Run these commands in order. Generated tables are written to the working directory of the corresponding script. The exhaustive sweep takes longer than the reference check.

    python certify.py
    python cyclic.py
    python checks.py
    python robustness.py
    python margin.py
    python batch/assess.py

- Table I uses results.csv at budget 2. In audit.csv, first_fail is the smallest number of delayed groups that can cause a miss. The value 7 means all six groups can be delayed together. The label striped denotes cyclic assignment.
- Table II uses comparison.csv and allocations.csv. Each shuffle method uses seeds 2027 through 3026. The last column counts ties in the number of certified schedules. The stronger comparison at every cut is in batch/cut_compare.csv.
- Table III uses runtime.csv. Times are medians of seven calls and depend on the host. Empty cells indicate skipped enumerations.
- margins.csv records additional enqueue tolerance in nanoseconds. The boundary check tests all pairs at the computed margin and looks for a failure one nanosecond later.
- batch/unequal.csv compares two assignments for group sizes 6, 6, 4, 4, 2, 2 and corresponding delays of 8, 12, 16, 20, 8, 12 µs. Schedule 4881 is the worked counterexample.

## Run OMNeT++ and INET

On Linux, load the OMNeT++ 6.2.0 environment and set INET_ROOT to the root of a compiled INET 4.6.0 tree with queueing and clock support. The build uses opp_makemake, make, a C++ compiler and python3. Run the numerical steps above first to generate allocations.csv.

    export INET_ROOT=/path/to/inet4.6
    bash inet/run.sh
    bash batch/rebuild.sh
    python batch/assess.py
    python batch/summary.py

The single-schedule model uses 128 cycles. The batch runner uses 512 cycles for each schedule in batch/selected.csv. Within each schedule the loop order is delay (8, 12, 16, 20 µs), assignment (block, cyclic), then subset mask (0 to 63). Bits 0 to 5 denote groups A to F.

Each log contains 24 absolute completion times per cycle in nanoseconds. The gate and server charge 148 byte times at 1 Gbit/s for each frame. The deadline is 50 µs and the drain opens from 100 to 140 µs. The per-cycle comparison is in batch/batch_results.csv and the delay breakdown is in batch/by_delay.csv.
