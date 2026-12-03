# Acquisition transport and ownership

The application uses SharedBox for process-owned state and SharedStream for
numerical blocks, startup configuration, commands, replies and preview products.
Python multiprocessing launches processes; it does not carry acquisition payloads
through Manager dictionaries, queues, Values, Arrays, Events or sharedctypes.
Threading queues and locks remain local to a process where device I/O, decoding
and display work run concurrently.

The native NI backend requires `nifpga-fast-fifo-recv[streambox]>=0.103.0,<0.104`
and SharedBox `>=0.12.0,<0.13`. Restart the application after upgrading native
packages or changing IPC schemas. Installed applications must use matching
schemas in every process; live upgrades of running workers are unsupported.

## Process and channel inventory

| Boundary | Owner and transport | Capacity and lifetime |
| --- | --- | --- |
| GUI to NI controller | GUI-owned `NiRequest`, initial `ConfigurationStream`, directed register request/reply streams | One persistent NI controller; register replies belong to their requesting endpoint |
| NI controller to GUI | Controller-owned `NiStatus` | Readiness, actual depth, FIFO epoch and terminal errors |
| NI DMA to preprocessing or RAW writer | Native StreamBox sender writes directly into the active `FifoSession` WordStreams | One sender and one lossless consumer per FIFO; fresh streams each acquisition |
| Preprocessing to scientific worker | Numerical WordStreams | 16 slots of at most 131072 U64 words per FIFO; packet-aligned splitting |
| GUI to scientific worker | Immutable startup configuration stream and GUI-owned `ProcessingRequest` | Configuration document at most 64 KiB; live selection, mask, trace/FCS reset generations and processing flags in typed fields |
| GUI to preprocessing/scientific workers | GUI-owned `AcquisitionRequest` | Sticky cancellation; a new acquisition creates fresh records |
| Preprocessing to GUI | `PreprocessProgress`, written only by the preprocessing process | Received/forwarded word counts, last block lengths, readiness, completion and error |
| Scientific worker to GUI | `ScientificProgress`, written only by the scientific process | Sample counts, positions, trigger acknowledgements, trace position, backlog and terminal observations |
| NI/PI scientific worker to GUI preview | `ScientificPreview` | Two typed slots containing complete array products and a generation; GUI uses a latest reader and keeps owned local arrays |
| GUI to PI Python worker | Configuration streams and PI control record | Library settings, startup geometry/saving settings, heartbeat and cancellation |
| PI Python worker to GUI | PI worker progress plus scientific preview/progress records | Native statistics and terminal recording outcome are retained after worker exit |
| Scientific/PI/control producer to HDF5 writer | Separate role-owned command/reply streams and typed bulk fragments | 4 MiB bulk fragments; eight request slots and four reply slots per role |
| HDF5 writer to GUI | Writer-owned `StorageState` | Completed command/write counts, file-close acknowledgement and sticky failure |
| GUI to Flare device service | Explicit command stream and GUI-owned desired-control record | Commands fragmented into 4 MiB blocks, two stream slots, at most 256 MiB per document |
| Flare device service to GUI | Result stream, desired/applied observations, log stream | Results use the same bounded fragment protocol; 256 log slots of at most 16 KiB, latest-reader diagnostics |
| Flare acquisition to GUI preview | `SnapshotStream` | Two typed image slots with bounded metadata and a latest reader; final snapshot is flushed before the task completes |
| GUI to external TTM application | Existing documented TCP protocol | Separate external application; see the boundary audit below |

The `shared_objects` dictionaries used during worker construction contain native
resource bindings and small descriptors. They are local bootstrap manifests,
not remotely mutable dictionaries. `McsManager.startup_settings` is a local
configuration builder. A worker receives its configuration over a native stream;
progress never returns through that dictionary.

## Scientific arrays and GUI access

Scientific image accumulators, frame buffers, fingerprints, correlations and
traces belong to their processing worker. They are allocated after startup in
that process. The old shared-array and circular-buffer implementations have been
removed. `PreviewArrays` allocates ordinary local NumPy arrays.
The former allocator import shim has been removed; callers use `PreviewArrays`
from `acquisition.preview_arrays` directly.

The scientific process owns startup, cancellation and progress publication.
Its processing stages live in `acquisition/workers/scientific_processing.py`,
coordinate and aggregation kernels in `scientific_coordinates.py`, preview
accumulation in `scientific_images.py`, and frame persistence/trace updates in
`scientific_frames.py`. These functions operate on the worker's arrays without
adding copies at the extraction boundaries. Final preview publication, stream
consumption acknowledgement, writer close/shutdown and terminal progress retain
their existing order.

`ScientificPreview` derives a fixed typed layout from the acquisition geometry.
The worker publishes XY/XZ/ZY, RGB/HCL, fingerprint, correlation and trace arrays
and the matching trace cursor as one generation at processing boundaries. The GUI
uses that cursor rather than the independently advancing progress record; a
skipped preview cannot expose the zero-filled tail of an older trace array.
`PreviewRepository` receives owned
arrays and updates GUI-local caches. Renderers can retain their returned copies
after a stream slot is reused or a worker exits. GUI mask edits update the
processing request record; they never mutate a worker accumulator.

## Startup, completion and failure

Consumers register before capture is enabled. The preprocessing worker waits for
the scientific consumer; the native NI producer starts only after its downstream
reader exists. The controller publishes readiness for the matching FIFO epoch.
Completion acknowledges consumed input, publishes the final preview, waits for
HDF5 close/shutdown acknowledgements, and only then publishes scientific
completion. RAW completion remains the durable writer-owned recording outcome.

Cancellation changes coordinator-owned request records. Workers observe those
records at bounded waits and processing boundaries. Stopping numerical streams
also interrupts blocked publication. A failed worker records its error when
possible; the coordinator additionally observes abnormal process exits and the
GUI reports transport failures. Restart creates fresh records and stream names,
including after crashes and cancellation.

The Flare device service owns local task execution and the device-I/O lock.
Concurrent acquisition, diagnostics and live requests share that local owner.
The GUI submits explicit actions rather than Python callables through a process
pool. A local transmission thread encodes and sends large command documents so
Qt does not wait for stream capacity. Partial-command failure invalidates the
service; a fresh service is required. Live control requests are GUI-owned;
application and event history belong to the device service. Per-run event
history is retained in acquisition metadata.

Latest preview subscribers can skip generations. Lossless numerical and storage
channels use backpressure and bounded failure rather than silently dropping
scientific records. Reservation, driver and storage latency still depend on the
hardware and filesystem; process termination is the bounded shutdown fallback.

## Native and external boundary audit

The NI package owns its native worker and driver session. Its direct stream
reader reserves a validated slot, reads the FIFO into that payload and commits
the item. The legacy Crossbeam reader remains a separate package API; MCS's Rust
backend does not use it. NI runtime buffers and the FPGA FIFOs remain NI-owned.

PI's `brighteyes-pispad-libs` package owns `pispad-worker` and its mapped
microimage ring. The reviewed `AcquisitionSession`/`ProcessSession` implementation
creates the native process and mapping, returns independent NumPy batches,
checks sequence/overflow, requests stop, and waits for recording closure. The
native worker monitors parent death and a GUI-renewed watchdog. Its process
session destructor stops/reaps the worker before releasing the mapped directory.
This package-owned protocol is retained at the dependency boundary; the MCS
Python worker bridges returned batches into its owned processing state and
SharedStream preview. The vendor TCP and native recording paths are not claimed
to have been converted into SharedStream internally.

`hardware/ttm.py` optionally launches the configured external TTM executable or
accepts a remote one. Its existing TCP commands include READY/START/STOP and
FILE notifications. Thread-local lists coordinate its socket thread inside MCS.
The configured executable's implementation is not present in this repository,
so its internal transport, recording durability and native buffers cannot be
declared migrated. MCS preserves the external protocol. This is an explicit
external boundary, not an application-owned Manager transport.

## Verification and limits

Run the Windows application suite with `python -m pytest -q`. Qt/Jupyter tests
marked `qt_isolated` run separately, as described in the contributing guide.
The scientific transport tests exercise real spawn boundaries, exact values
above 2**53, single-writer ownership, coherent retained snapshots and sticky
cancellation. Flare tests cover explicit service requests, failure/restart and
GUI responsiveness; PI tests use the native worker against software emulators.

For controlled physical NI checks, use
`scripts/verify_scientific_migration.py --bitfile PATH --output FRESH_DIRECTORY`.
It uses dummy data, zero scan span and disabled lasers, verifies readbacks,
checks exact numerical counts and HDF5/RAW results, and repeats each normal/DFD
mode with a fresh epoch on the persistent controller. Output files are never
overwritten. The report records active/inactive FIFO overflow flags, sampled process CPU,
summed process RSS, backlog and stop time. Summed RSS includes shared mapped
pages in multiple processes; it is not unique physical memory.

Software/simulator checks and digital-FIFO NI dummy-data acceptance do not
establish physical NI analog-channel or PI/Flare detector performance, real-photon scientific calibration, or unlimited
throughput. Linux execution remains deferred. Keep measured limits and current
acceptance evidence in [the migration plan](sharedstream-fresh-plan.md).
