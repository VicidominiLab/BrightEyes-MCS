# Flare acquisition performance investigation plan

Keep BrightEyes-MCS responsive during Flare normal and DFD acquisition while
preserving every recorded sample, exposure and completion check. Measure the
current pipeline first, compare SharedBox during those measurements, then change
the stages responsible for the measured bottleneck.

Created: 2026-11-26. Baseline checkpoint: `4cc2b8a` on
`feature/pispad-libs`. The checkpoint includes the existing Flare count-width,
timing-validation and GUI changes. No push is part of this work.

## Scope and current status

Execution is in progress. See [measurements and live status](flare-performance-status.md)
for measured results, implemented changes and outstanding acceptance checks.
The user will leave brighteyes-flare ready for acquisition during testing.
Use the configured device address and discover its deployed capabilities rather
than assuming that the local firmware source matches the running board.

- [x] P00 Commit the current project state before performance changes.
- [x] P01 Save the investigation, SharedBox evaluation and acquisition matrix.
- [x] P02 Capture the environment and clarify standard DFD timing with the user.
- [x] P03 Add stage measurements and a reproducible acquisition/replay harness.
- [ ] P04 Measure the unchanged data path and isolate its expensive stages.
- [x] P05 Compare current preview IPC, SharedBox and standard shared memory.
- [ ] P06 Apply preview scheduling and computation changes supported by results.
- [x] P07 Add and validate opt-in SharedBox preview array transfer.
- [ ] P08 Separate capture and preview processes if processing remains limiting.
- [ ] P09 Repeat the hardware matrix, interaction tests and correctness checks.
- [ ] P10 Record results, limits and the selected architecture.

Next tasks: P08 processing isolation for faster DFD rates, followed by the remaining
P04/P09 fault and interaction checks. Full-frame recording and RAW/HDF5
verification passed. Preview improvements and hardware results are recorded in
the status document; unchecked tasks are still open.
Do not mark hardware
acceptance complete using synthetic replay alone. Preserve baseline failures in
the results: the previous focused run passed 352 tests with
`test_native_flare_service_imports_with_ni_packages_forbidden` excluded after its
NI import failure. Rerun relevant tests at execution time; do not silently exclude
this failure or attribute it to the performance work.

## Working hypotheses

The current acquisition worker decodes records, writes HDF5, accumulates
histograms and calculates lifetime in one processing loop. The receiver and
preview publisher have separate threads, but the processing stages share a
process. The GUI polls a Manager-backed snapshot queue; a nonblocking queue read
still involves synchronous IPC and deserialization.

Snapshots already replace obsolete queued updates and have a size-dependent
refresh interval. Nevertheless, intensity, three float64 lifetime planes and
three uint64 RGB planes total approximately 56 MB at 1000 by 1000 pixels, before
traces and metadata. Lifetime calculation also runs for incoming DFD batches
when the selected display is ordinary intensity. These are candidates to measure,
not established causes of the observed flooding.

Relevant implementation: [acquisition loop](../brighteyes_mcs/acquisition/flare.py),
[worker and publisher](../brighteyes_mcs/acquisition/flare_worker.py),
[GUI polling](../brighteyes_mcs/ui/controllers/flare_job.py),
[DFD preview](../brighteyes_mcs/acquisition/detectors/flare/dfd.py),
[recording](../brighteyes_mcs/storage/flare.py) and
[GUI rendering](../brighteyes_mcs/ui/controllers/flare.py).

## Environment and acquisition definitions

Record the commit, Python and dependency versions, CPU/core count, RAM, process
tree, NIC link speed, disk destination and available space. Save device discovery,
firmware/build identity, fabric clock, DMA capabilities, negotiated layout,
record size, packet settings, counter widths and all requested/accepted settings.

Use one frame, one repetition and circular scanning off for the first comparison.
Run 25 detector channels with 32-bit counters first; repeat the limiting cases
with 49 channels and advertised 16/8-bit widths. Keep detector masks, reference
decimation, laser settings, lifetime estimator, packet sizing and voltage geometry
identical between baseline and candidate runs. Separate dummy-data results from
real-detector results. Start with fixed DAC positions to isolate transport and
CPU load, then repeat representative cases with the actual scan geometry.

Time resolution means the duration of one ordinary time bin. Pixel exposure is
resolution multiplied by bins per pixel, with circular visits included when
enabled. DFD emits a histogram record per configured scope, not one record per
ordinary time bin. Calculate rates from accepted timing and record metadata.
Keep the current dwell validation in place during this investigation.

The user clarified "standard DFD" as 91 phase bins and approximately 2 us per
pixel. Test this as 2 us times one ordinary bin, preserving 91 phase bins, and
record any deployed firmware rejection. Keep the requested timing sweep too.

## Required acquisition matrix

The following normal-mode estimates assume 25 channels, 32-bit counts, 120 bytes
per record and exact requested timing. MB and GB are decimal. Scan setup and
draining add to the exposure time. Verify the estimates against negotiation.

| Case | Mode | Pixels | Resolution | Bins per pixel | Pixel exposure | Exposure per frame | Required stream rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N01 | Normal intensity | 1000 x 1000 | 0.5 us | 1 | 0.5 us | 0.5 s | 240 MB/s |
| N02 | Normal intensity | 1000 x 1000 | 1 us | 1 | 1 us | 1 s | 120 MB/s |
| N03 | Normal intensity | 1000 x 1000 | 10 us | 1 | 10 us | 10 s | 12 MB/s |
| N04 | Normal intensity | 1000 x 1000 | 100 us | 1 | 100 us | 100 s | 1.2 MB/s |
| N05 | Normal intensity | 200 x 200 | 2 us | 10 | 20 us | 0.8 s | 60 MB/s |
| D01 | DFD | 1000 x 1000 | Saved standard profile | Saved standard profile | Measure | Measure | Derive from accepted record size |
| D02 | DFD | 1000 x 1000 | 0.5, 1, 10, 100 us | 1 | Same as resolution | 0.5, 1, 10, 100 s | Capacity stress sweep |
| D03 | DFD | 1000 x 1000 | 0.5, 1, 10, 100 us | 10 | 5, 10, 100, 1000 us | 5, 10, 100, 1000 s | Capacity stress sweep |
| D04 | DFD | 200 x 200 | 2 us | 10 | 20 us | 0.8 s | About 518.4 MB/s for DFD3/25/32-bit |

One million normal records occupy about 120 MB at 25 channels or 216 MB at 49
channels. N05 contains 400,000 records and about 48 MB at 25 channels.

For the current scoped 32-bit DFD3 layout, 25 channels use 10,368 bytes per
record and 49 channels use 19,104 bytes. Thus a 1000 by 1000 DFD frame contains
about 10.368 GB or 19.104 GB of raw data respectively, independent of exposure.
Raw plus HDF5 needs roughly twice that space, plus window metadata and overhead.
At 25 channels, one record every 0.5 us requests about 20.736 GB/s; this is a
deliberate overload case, not a promised operating point. Smaller count widths
change the negotiated sizes; calculate their estimates separately.

Classify each test as supported and completed, rejected before start, explicitly
aborted/incomplete, or failed with a recorded reason. Compare requested rate with
measured NIC, DMA, disk and processing capacity before starting. For rates beyond
capacity, first run a short diagnostic capture and test responsive termination;
do not interpret that partial capture as a successful full frame. Complete at
least one full frame for feasible cases. Never reduce an overload case silently
and report it as the requested acquisition.

## Measurements and isolation

Use monotonic timestamps, lightweight aggregated counters and approximately one
metrics report per second. Avoid per-record logging. Capture p50/p95/p99 and
maximum delay for stages where latency matters, together with throughput.

| Stage | Measurements |
| --- | --- |
| TCP reception and raw saving | Bytes/s, socket inactivity, raw-write duration, dispatch delay, queue occupancy and receiver errors |
| Decode and validation | Records/s, time per batch, received-minus-validated bytes, record identities and final validation |
| HDF5 | Append duration, write rate, window metadata overhead, flush/finalize duration and file size |
| DFD processing | Histogram/gate reduction, lifetime estimation, fingerprint/saturation and trace time separately |
| Preview publication | Snapshot construction/copies, bytes per update, serialization/publication time and replaced snapshots |
| GUI | Queue read/deserialization duration, image/fingerprint/trace rendering, autoscale cost and displayed snapshot age |
| Responsiveness | QTimer event-loop lateness, control interaction latency, Stop acknowledgement and board-stop latency separately |
| System | CPU per process, total CPU, RSS/private memory, shared allocations, disk and network throughput |

Compare the following configurations using identical data and settings. Change
one factor at a time; include measurements of instrumentation overhead.

1. The unchanged baseline with its existing preview cadence.
2. A diagnostic receive/raw-only path, then decode/validation added separately.
3. Decode plus HDF5 with preview computation disabled.
4. Preview computation enabled with GUI publication disabled.
5. Publication and GUI display enabled, comparing intensity and lifetime views.
6. The same workload with SharedBox preview transfer, then standard shared memory.

Implement explicit diagnostic switches for these comparisons. The current GUI
raw-only checkbox suppresses HDF5 writing but still decodes and calculates
previews, so it does not isolate reception by itself.

Use recorded raw streams for repeatable CPU/IPC comparisons, with both unpaced
replay and replay paced at the original input rate. Replay cannot establish real
DMA, network or Stop behavior. Measure GUI latency in the actual Qt application;
headless throughput alone does not address the reported symptom.

## SharedBox evaluation during measurement

The [SharedBox package description](https://pypi.org/project/sharedbox/) documents
typed shared-memory boxes and streams without a Manager server or pickling. It
requires Python 3.11 or newer and describes the package as a work in progress.
Verify the selected release's API and Windows support at execution time, record
and pin its version for comparison, and install it in an isolated benchmark
environment before changing production dependencies. BrightEyes currently
declares Python 3.10 support; retain a fallback or make that compatibility decision
explicit rather than accidentally breaking startup.

- [ ] S01 Verify fixed NumPy dtypes/shapes, shared views versus copies, array
  assignment costs, multi-array consistency and lock behavior.
- [ ] S02 Exercise Windows spawn, explicit unique segment names, multiple app
  instances, resize between acquisitions and reader/writer attachment.
- [ ] S03 Compare Manager queues, SharedBox and standard shared-memory buffers
  with identical 200 x 200, 500 x 500 and 1000 x 1000 snapshot payloads.
- [ ] S04 Measure updates at 0.5, 2 and 5 Hz, slow GUI consumers and acquisition
  running concurrently. Record frame age, CPU, copies, memory and event-loop delay.
- [ ] S05 Test stop/restart, normal close, producer/consumer failure, final-frame
  delivery and cleanup without leaked segments or permanently held locks.

Prototype explicit ownership of two or three fixed display buffers. Publish the
generation, shape, mode and active buffer only after all arrays are consistent.
Prevent the producer from reusing a buffer while the GUI/plotting library retains
it; take a measured local display copy when needed. Never hold a writer lock
through rendering. The GUI should skip a busy update rather than block its event
loop. Treat SharedBox streams and boxes according to their verified semantics;
do not assume that a stream automatically provides newest-frame behavior.

Choose SharedBox if it meets correctness and lifecycle checks and improves the
measured transfer bottleneck. If direct array sharing is unsuitable, evaluate it
for small control/status records while using standard shared memory for images.
Keep the first prototype confined to preview transport. Recording must not depend
on a GUI callback or SharedBox event subscriber consuming every update.

## Implementation sequence after measurements

1. Limit GUI rendering to a configurable timer budget, initially targeting 2 Hz
   and adapting to measured render time. Read only completed, newer generations.
   Keep the final snapshot even when intermediate display updates are replaced.
2. Separate histogram/gate accumulation from lifetime display calculation. Retain
   all required scientific sums/exposures, calculate lifetime for dirty pixels at
   refresh cadence, and avoid calculating or transferring unused display arrays.
   Preserve the final image and correct estimator/channel changes.
3. Adopt the selected shared-memory transport and measure again with real Flare
   acquisition. Carry only compact control/status notifications through IPC.
4. If preview CPU remains a bottleneck, move preview/lifetime computation into a
   dedicated process. Capture, validation and lossless recording remain
   independent of preview scheduling. Use bounded buffers and explicit ownership;
   do not move full histogram arrays through pickled queues.
5. Split HDF5 writing further only if its measured cost requires it. Define queue
   capacity, ordering, drain/flush and completion acknowledgement before moving it.

Skipping display frames must not discard recorded data, accumulated counts,
exposure or trace statistics. A slow display can show fewer images. If capture
cannot sustain the source, terminate with an explicit incomplete result and
preserve diagnostic metadata instead of silently losing samples or growing RAM.

## Hardware execution and stress procedure

Begin with read-only discovery/status. If an acquisition is already active, report
its state instead of taking over. For the dedicated test runs, use normal managed
start/stop and the configured scan outputs; avoid changing firmware, calibration,
laser enables or reference settings merely to improve benchmark numbers. Reset
only when required by the existing lifecycle or recovery, and record it.

Reserve output space from negotiated sizes before each run. Write each capture
to a new test directory with a unique name; preserve profiles and existing files.
Record available space throughout large DFD runs. Keep raw correctness evidence
and machine-readable metrics; define retention of large captures explicitly.

Run N04, N03, N02, N01 and N05, followed by D04 and the standard DFD profile,
then the large DFD sweeps from slow to fast. Do a reduced-size feasibility check
before the first large DFD case, without replacing its full-size matrix entry.
Use three complete runs for feasible short cases and at least one full-frame
run for long cases, with bounded repeated/soak runs for memory behavior.

At representative and limiting rates, test intensity versus lifetime views,
autoscale on/off, trace visibility, channel/estimator changes, window movement,
Stop during receipt and draining, immediate restart, and application close.
Exercise slow rendering, a slowed disk writer and network interruption in the
controlled harness. Require explicit partial status for interrupted recordings.
Keep board completion and host draining separate: a completed FPGA scan alone
does not prove that all data has reached and been saved by the host.

## Acceptance and deliverables

Initial responsiveness targets are GUI event-loop lateness p95 below 50 ms and
p99 below 100 ms, no application-caused stalls over 500 ms, and visual Stop
acknowledgement within 200 ms. Measure hardware-stop and recording-finalization
times separately against their configured timeouts. Adapt preview frequency to
stay responsive; report actual display rate and snapshot age.

For feasible operating points, require stable bounded backlog, no unexplained
record loss/duplication, memory reaching a plateau during repetition, no leaked
workers/segments after restart, and exact expected record/byte counts. Verify
ordinal/coordinate order, exposure windows, channel roles/dtypes, histogram sums,
reference handling and decoded RAW/HDF5 agreement. Compare scientific results
before and after the change, including lifetime tolerances and final snapshots.
For overload cases, require responsive, bounded and explicitly reported failure.

Deliver a results table per case and candidate implementation, with accepted
settings, calculated/observed rate, CPU/memory, stage timings, GUI percentiles,
peak backlog, completion status and links to logs. Record which stage limits each
case and why SharedBox was adopted or rejected. Commit instrumentation,
performance changes and result documentation separately; do not push.

Run relevant Flare protocol/storage/process/trace/UI regressions and non-Flare
isolation checks after affected code changes. Follow
[the existing integration checklist](flare-integration-plan.md) and
[firmware integration status](flare-1.9-status.md). Validate documentation with
`python scripts/check_docs.py`.
