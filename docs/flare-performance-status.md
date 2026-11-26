# Flare performance measurements and status

Updated 2026-11-26. Execution of the
[performance plan](flare-performance-plan.md) is in progress. Baseline commit:
`4cc2b8a`. No pushes have been made.

## Implemented changes

- Opt-in stage profiling with `MCS_FLARE_PROFILE=1`: bounded recent latency samples
  and cumulative count/time totals for decode, HDF5 append, preview computation,
  snapshot publication, GUI transfer, rendering and event-loop lateness.
- Manager snapshot reads/deserialization now run in a background reader. Qt
  consumes one newest local snapshot. Completion waits for the final remote read
  and delivers the final frame before the result.
- DFD gate/count accumulation still processes every record. Lifetime conversion
  is deferred until snapshot publication and applies to pixels changed since the
  previous snapshot. Final snapshots flush outstanding lifetime work.
- The acquisition loop now coalesces already-received chunks into bounded
  approximately 4 MiB batches under load, without waiting to fill a batch at low
  rates. Scoped HDF5 chunks group complete histograms into approximately 256 KiB.
- Experimental SharedBox DFD image transport uses two named slots with explicit
  ownership, coherent image/lifetime/RGB updates and caller-owned read snapshots.
  Small descriptors remain on Manager queues. Enable with
  `MCS_FLARE_SHARED_BOX=1` after installing the `flare-performance` extra on Python
  3.11 or newer. The default path remains available without SharedBox.
  This uses the `SharedBox` class; `SharedStream` is not yet used. Evaluate a
  typed stream for decoded batches when separating capture and preview processes.
- Reproducible read-only discovery, acquisition, IPC and synthetic Qt benchmarks
  are saved under `scripts` with the `flare_` prefix.

## Environment

Measured host: Windows 11, CPython 3.13.0, 36 logical CPUs, approximately 128 GiB
RAM. Physical Ethernet reports 1000 Mbit/s. Device `mmskria3:8081` advertises
board firmware 1.10.0, 100 MHz fabric clock, multi-DMA ABI 3, DFD3/DFD4, and
8/16/32-bit counters. SharedBox 0.11.1 and its dependencies were installed only
in an ignored benchmark directory, leaving the application's environment intact.

Initial discovery found no active stream and a retained intensity DMA error 5.
Subsequent managed normal acquisitions completed without a manual reset. Settings
use 25 physical channels, 32-bit counters, fixed DAC positions, one frame and one
repetition. These measure transport and host processing, not optical scan quality.
The deployed laser mask and sequence are zero; no illumination was enabled.

## Baseline hardware results

These are real board acquisitions with raw recording, decoding and preview
computation enabled, with no GUI subscriber and no HDF5 writing. They establish
data-path behavior, not actual application rendering performance.

| Case | Received | Complete | Result |
| --- | --- | --- | --- |
| 200 x 200, 2 us x 10 bins, normal | 48 MB | Yes | All 400,000 records validated, 1.14 s wall time |
| 1000 x 1000, 100 us x 1, normal | 120 MB | Yes | All 1,000,000 records validated, 100.58 s |
| 1000 x 1000, 10 us x 1, normal | 120 MB | Yes | All 1,000,000 records validated, 10.38 s |
| 1000 x 1000, 1 us x 1, normal | 17.147 MB | No | EOF/byte-count validation failure |
| 1000 x 1000, 0.5 us x 1, normal | 0.460 MB | No | Board stream/acquisition error; explicit incomplete result |
| 200 x 200, 2 us x 10 bins, DFD | 0.829 MB | No | Board delivery failure at requested 518.4 MB/s |
| 1000 x 1000, 100 us x 1, DFD | 98.702 MB | No | Stream error 105, DMA acquisition error 5 |
| 1000 x 1000, 0.5/1/10 us x 1, DFD | 0 | No | Rejected before start: minimum DFD window 1328 scan ticks |

For the tested 25-channel 32-bit layout, the server's DFD window limit is
13.28 us at 100 MHz. It is distinct from
the ordinary 32-cycle time-bin minimum discussed earlier. The user's clarified
standard DFD case is 91 phase bins and approximately 2 us pixel exposure; its
explicit hardware request was rejected before start with this 1328-tick minimum.

Normal mode at 0.5 us requests 240 MB/s, above even the theoretical 125 MB/s
Ethernet ceiling. At 1 us it requests 120 MB/s before network overhead. DFD at
100 us requests 103.68 MB/s; this also failed in the measured baseline. Do not
attribute all such failures to Qt or claim that faster IPC fixes link capacity.

## IPC comparison

Ten coherent producer/consumer round trips per payload, using Windows spawn.
Each test includes writing the shared/queued array, copying it into caller-owned
receiver memory and checking its values. This is a microbenchmark, not an
end-to-end acquisition or a zero-copy claim. Runs overlap the long hardware test,
so scheduling/disk load may affect timings.

| Snapshot size | Manager median | Shared memory median | SharedBox median |
| --- | --- | --- | --- |
| 2.24 MB | 22.10 ms | 0.98 ms | 1.45 ms |
| 14 MB | 91.16 ms | 8.06 ms | 7.15 ms |
| 56 MB | 281.26 ms | 22.79 ms | 22.08 ms |

SharedBox's installed array API exposes `writing` for filling shared arrays under
a lock and `read_into` for copying a coherent field into preallocated local
memory. The prototype uses coherent multi-field updates and snapshots. Lock
waits and copies remain off Qt's event loop. Basic Windows spawn, frame replacement,
final delivery and idempotent cleanup are tested. A producer was forced to exit
while holding a write lock; cleanup and a new spawned acquisition succeeded.
Multiple real application instances remain pending.

## Synthetic Qt responsiveness

An offscreen QApplication receives eight 56 MB DFD-shaped snapshots at 2 Hz.
A separate 10 ms QTimer measures event-loop lateness. All variants deliver final
generation 7. This excludes actual image painting, user interaction and live
Flare data, so full application acceptance remains open.

| Transport and reader | p99 lateness | Maximum lateness |
| --- | --- | --- |
| Manager, original direct Qt read | 163.13 ms | 186.97 ms |
| Manager, background reader | 8.82 ms | 29.65 ms |
| SharedBox, background reader | 1.79 ms | 5.93 ms |

## Validation and remaining work

Before the final SharedBox integration, 274 focused Flare tests passed. After
lifetime deferral, 179 focused tests and all 138 Flare UI tests passed. A new
deferred-lifetime equivalence check passed with the DFD suite (86 tests). SharedBox
testing initially hit a temporary-directory permission error in an unrelated
process test; rerun uses a workspace-owned temporary directory.

Raw captures, discovery, stage logs and machine-readable benchmark results are
kept in ignored `data/performance` directories. Do not commit large captures.

The full 1000 x 1000 DFD case at 100 us x 10 bins completed RAW plus HDF5 in
1000.51 s: all 1,000,000 records and 10.368 GB raw were validated. Separate
streaming verification compared every count and every exposure-window field
against HDF5 without differences. Input was 10.4 MB/s, maximum observed backlog
approximately 1.3 MB. A late 50-second memory sample remained flat at 191,451,136
resident bytes. HDF5 append consumed 336.87 s total versus 49.86 s for preview
processing. The 200 x 200 normal case with HDF5 also validated all 48 MB.

The broader regression run passed 523 tests with the known NI-import case
explicitly deselected. After batching/chunk changes, 353 acquisition/storage
tests passed with that same single deselection. The optional SharedBox/process
run passed 15 tests, including forced writer failure and restart. Lint and local
documentation checks pass.

## Actual application comparison

The actual MainWindow ran against the board with isolated configuration/output
directories, offscreen Qt rendering, 1000 x 1000 DFD at 100 us x 10 bins, HDF5
recording and lifetime display. Each 20-second run was deliberately stopped;
these recordings correctly report cancellation/incomplete, not full-frame success.

| Preview path | Steady p95 lateness | Steady p99 lateness | Steady maximum | Stop call | Stop to result |
| --- | --- | --- | --- | --- | --- |
| Original direct Manager read | 26.66 ms | 224.91 ms | 280.91 ms | 0.34 ms | 0.39 s |
| Default background Manager reader | 31.50 ms | 91.24 ms | 160.41 ms | 0.40 ms | 0.47 s |
| Opt-in SharedBox and background reader | 22.03 ms | 52.80 ms | 65.34 ms | 0.34 ms | 0.50 s |

Steady measurements start after the first snapshot and two seconds of acquisition.
Startup is separate: the default background run had a 647 ms maximum across the
full initialization window, exceeding the initial 500 ms target. Steady p99 meets
the 100 ms target in both improved paths. Offscreen tests exercise the application
and plotting code; manual desktop interaction and optical validation remain open.

## Rate and storage comparisons

Three unpaced replays of the preserved partial DFD sample measured decode alone
at 341-446 MB/s, eager preview at 56-59 MB/s and deferred preview at 206-215 MB/s.
Count/image, RGB and accumulated histogram checksums matched. The source was
incomplete, so these are CPU comparisons, not acquisition acceptance. Synthetic
fixtures additionally check lifetime numerical equivalence and nonzero counts.

HDF5 replay of 9519 decoded records took 1.35 s with 26-record appends and
one-record chunks, 0.42 s with 256-record appends, and 0.23 s with 1024-record
appends plus 26-record chunks. Counts and ordinals matched on readback. This
supports batching and chunk grouping before adding a writer process.

| Normal mode case | Channels | Counter bits | Result |
| --- | --- | --- | --- |
| 1000 x 1000 at 0.5 us | 25 | 8 | Complete, 48 MB |
| 1000 x 1000 at 0.5 us | 25 | 16 | Delivery failure/incomplete |
| 1000 x 1000 at 1 us | 25 | 8/16 | Complete, 48/72 MB |
| 1000 x 1000 at 1 us | 49 | 8 | Complete, 72 MB |
| 1000 x 1000 at 1 us | 49 | 16/32 | EOF/byte-count failure/incomplete |
| 1000 x 1000 at 10 us | 49 | 8/32 | Complete, 72/216 MB |

These counter-width runs used raw recording with decoding/preview. They do not
guarantee counts fit narrower counters at other photon fluxes. Overflow checks
remain enabled. A repeated 32-bit raw DFD run at 100 us exposure received 5.922 GB
after lifetime deferral, versus 98.7 MB in the baseline, but still failed before
full-frame completion. Do not claim sustained 103.68 MB/s support.

The final 16-bit DFD RAW/HDF5 stress run at 100 us per pixel (52.72 MB/s)
received 2.491 GB before delivery failed after 48.14 s. Host backlog reached
18.6 MB and the queue filled. Measured processing capacity was only 54.1 MB/s,
leaving insufficient margin for scheduling, publication and I/O jitter. Decode,
HDF5 and preview consumed 19.52, 10.98 and 14.04 s respectively. This is evidence
for process separation at these faster rates; batching alone is insufficient.

After the final batching/chunk change, a complete 200 x 200 DFD recording at
100 us x 10 bins passed: all 40,000 records and 414,720,000 raw bytes. Streaming
comparison verified every RAW/HDF5 count and all exposure-window fields. Testing
ended with a complete 200 x 200 normal acquisition at 2 us x 10 bins, 25 channels
and 32-bit counters. Final discovery confirms completed/drained streams and zero
DMA, stream, position and count-overflow errors. Reference decimation is 101;
lasers remain disabled. No test or benchmark processes remain running.

## Remaining work

The requested timing matrix, clarified standard DFD request, selected 25/49
channel/count-width cases and actual application Stop comparisons have run.
Remaining acceptance includes dedicated receive-only isolation, continuous
CPU/memory sampling for every workload, disk/network failure injection, manual
desktop interaction, multiple application instances and optical/lifetime data.
Next implementation task: separate preview processing from capture/recording for
the faster DFD rates, with bounded shared buffers and explicit ownership. Keep
unchecked tasks open until their stated evidence exists.
