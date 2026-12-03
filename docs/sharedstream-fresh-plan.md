# SharedBox and SharedStream acquisition architecture

Base: `bab95b6ce9b62e7000b27796c17b337e785772be`.
Branch: `feature/sharedstream-fresh`. Updated 2026-11-30.
Independent implementation: no cherry-picks or copied implementation from the
earlier migration. Scope includes all acquisition backends: Flare normal/DFD,
NI SPAD normal/DFD/RAW, and PI intensity/time-tag/microimage modes.

## Native FIFO dependency checkpoint, 2026-11-30

BrightEyes now requires `nifpga-fast-fifo-recv[streambox]>=0.103.0,<0.104`
and SharedBox `>=0.12.0,<0.13`. The application's `.venv` loads the published
PyPI 0.103.0 Windows CPython 3.13 wheel with native SharedStream support.
The Rust NI backend uses `NativeStreamFifoReader` directly; it does not relay
chunks through Python getters. Restart BrightEyes to load the updated extension.

Validation with the published wheel: 83 focused application tests and 15 native
package lifecycle/stream tests passed, including consumer readiness, exact words,
fresh-stream restart, overflow and disconnect handling. A controlled 16x16
dummy-data hardware probe was attempted with lasers disabled and zero scan span,
but NI rejected the USB7856R bitfile for `RIO0` with `DeviceTypeMismatch`
(-61024) during session opening. Hardware acceptance of this release remains
pending a matching device/bitfile; no acquisition completed in this probe.

The checkpoints below describe earlier work and its validation at that time.

## Native FIFO checkpoint ? stopped at user request, 2026-11-27

Implemented the optional native SharedStream FIFO producer and integrated NI epoch
readiness, end-to-end consumer attachment and explicit consumer completion. The
production Rust NI path now writes directly into WordStream slots; the library's
legacy Crossbeam reader remains available for compatibility. SharedBox is now
pinned to >=0.12.0,<0.13. At this checkpoint the optional native wheel was built
and installed locally; the published dependency update is recorded above.

Final focused application checks: 74 passed. Native package tests: 15 passed;
Rust feature tests: 6 passed. Earlier focused suites also passed. A full regression
was interrupted after a schema edit; it is not a completed acceptance run.

Physical NI RIO0 normal-mode tests passed with exact word counts and no active
SPAD FIFO overflow: 1000x1000 at 0.5, 1, 10 and 100 us (one bin), and 200x200 at
2 us with 10 bins. Dummy data enabled, XYZ scan spans zero, lasers off. Reports:
`data/performance/native-ni-*.json`. Inactive DFD overflow stays asserted and is
recorded; this does not validate DFD acquisition. No throughput improvement is
claimed. Additional batching was removed to retain tested behavior.

Remaining: full frozen-schema regression, DFD hardware acceptance, GUI preview
acceptance after restart, and the broader migration items listed below. Linux
execution remains deferred. Work stopped at the user's token-limit request.

## Current status ? implementation delivered, acceptance scope recorded

The remaining application-owned IPC migration is implemented in the working tree
on `feature/sharedstream-fresh`, building on `5fd9c0d`. The maintained contract and
boundary inventory is [Acquisition transport and ownership](sharedstream-architecture.md).
Earlier checkpoints below are historical evidence, not outstanding implementation
lists. The implementation is local; this migration has not been pushed.

Delivered in this continuation:

- Replaced the common Manager dictionary with coordinator-local startup settings,
  native configuration handoffs and separate scientific/preprocessing progress.
- Replaced preprocessing/scientific cancellation and progress Values/Events with
  process-owned typed records. Trigger acknowledgements publish directly from
  their owner, and complete input consumption is acknowledged explicitly.
- Moved NI/PI scientific arrays into workers. Complete typed preview generations
  feed owned GUI caches; masks travel through processing requests.
- Replaced Flare ProcessPool task/results and Manager live controls/logs with an
  explicit device service, bounded native commands/results/logs, and desired/applied
  records. Device-I/O locks are local to that service. GUI command transmission is
  off-thread; changed-key generations prevent a laser update from replaying old
  geometry requests.
- Removed the obsolete shared-array/circular-buffer modules and Crossbeam reader
  wrapper from MCS. The external NI package retains its own compatibility API.
- Removed the HDF5 pending Value; the writer publishes completion observations,
  while close/shutdown replies remain the persistence barrier. Worker imports
  no longer load Qt/pyqtgraph for storage thumbnail support.
- Documented ownership of PI's package-owned native process/mapped ring and the
  external TTM TCP boundary instead of claiming their internals were rewritten.

Validation on Windows / CPython 3.13:

- Full standard suite: **1888 passed and 47 subtests**, with 42 isolated tests
  deselected. Separate isolated runs: channel-delay **4 passed**, DAC **33 passed**,
  and console **5 passed**. A subsequent changed-key Flare regression and its
  focused service/process/UI suite passed **162 tests**. Two service integration
  tests additionally exercised a real spawned device owner, native cancel/display/
  snapshot bindings and fragmented startup arrays against a software device. Targeted native-FIFO
  checks after removing the obsolete wrapper passed **8 tests**.
- One existing NumPy matrix deprecation warning appears in the broad suite;
  isolated console tests also report upstream ipykernel warnings/teardown notices.
- Physical `RIO0` using the user-selected `MCSV2_1-PCIe7820R-40M91.lvbitx`:
  **24 successful digital-FIFO end-to-end runs**, normal/DFD and HDF5/RAW,
  at 16x16 and 200x200,
  with two fresh epochs per mode on the persistent controller. All use dummy
  data, 2 us time bins, zero scan span and disabled lasers. Counts, file sizes,
  HDF5 shapes, final preview publication and restart passed. Active-FIFO overflow
  remained false. The inactive DFD flag is retained in normal-mode reports.
- At 200x200, each normal run consumed 800000 words; each DFD run consumed
  7280000 words. HDF5 completion took approximately 0.95?0.97 s normal and
  7.96?8.16 s DFD; RAW completion took approximately 1.12?1.13 s and 7.65 s.
  These are bounded acceptance observations, not throughput guarantees.
- Local reports: `data/performance/scientific-migration-2026-11-30/report.json`
  and `data/performance/scientific-migration-200-2026-11-30/report.json`. The
  additional instrumented 200x200 runs are recorded in
  `data/performance/scientific-migration-metrics-2026-11-30/report.json`.
- Instrumented stop/join after completed capture took 0.038?0.082 s. Summed
  process RSS peaked at 411?414 MB normal HDF5, 885?893 MB DFD HDF5,
  226?227 MB normal RAW and 233?235 MB DFD RAW. These sums include shared
  mapped pages in multiple processes and are not unique physical memory.
  Sampled process CPU totaled approximately 1.1?1.6 s normal and 10.7?12.9 s DFD.
  Aggregate native input/output backlog reached its configured 32-slot HDF5
  and 16-slot RAW limits: these successful finite captures do not establish
  continuous-streaming headroom or a long-duration memory plateau.
- Documentation links and compilation checks pass. The repository lint baseline
  check still reports five existing findings in unmodified TDC-conversion code
  and tests; migration-specific new modules pass Ruff.

Remaining acceptance is explicit: physical NI analog channels and PI/Flare
detector validation, a full
supported application Python-version matrix, long-duration memory/CPU/backlog
characterization, and real-photon/lifetime calibration are not established by
these runs. Linux execution remains deferred by the earlier user instruction.
The earlier USB7856R bitfile mismatch was resolved for NI acceptance by using
the PCIe7820R bitfile specified by the user.

## Objective

Replace application-owned multiprocessing IPC with an architecture based on
**SharedBox for current state** and **SharedStream for data and commands**.
This includes Manager dictionaries/lists, queues, Value/Array, sharedctypes,
Python shared_memory, interprocess events and locks. Preview queue replacement
alone does not complete the task.

Define typed records and ownership around acquisition responsibilities. Do not
recreate a Manager API on top of SharedBox or retain the old architecture behind
dict/Queue/Value-compatible wrappers. Split `shared_dict` into configuration,
applied state, progress and lifecycle contracts with explicit writers/readers.

Worker processes remain useful. SharedBox and SharedStream provide communication,
not process launching. Isolate launch/join/terminate behind a small worker runner;
a spawn-based multiprocessing launcher may remain there, while acquisition
modules stop depending on its IPC primitives. Removing the multiprocessing
package entirely would additionally require a launcher migration, for example
to subprocess workers with explicit entry points. Track that separately.

Ordinary local dictionaries, local NumPy arrays and thread-local queues/locks/
events remain appropriate. SharedBox/SharedStream themselves use shared memory;
the goal is to remove our parallel IPC and shared-memory implementations.

**Preserve Linux and Windows compatibility in the design.** Per the user's
latest instruction, Linux tests are deferred and do not block this migration.
Execute validation on Windows. Application portability and hardware driver/native
package availability remain separate concerns; do not claim Linux was tested.

## Proposed contracts and ownership

This table describes the target contracts. Some now have production
implementations; the current-status summary and process inventory identify which
ones. It does not imply that every backend already implements each contract.

| Contract | Mechanism | Owner and readers | Contents/behavior |
| --- | --- | --- | --- |
| Session manifest | SharedBox | Coordinator writes; workers attach | Schema, session/epoch ID, geometry, stream layouts, resource names and capacities |
| Requested configuration | SharedBox | GUI/coordinator writes; device/processing workers read | Versioned channel, mask, estimator, trace and hardware settings |
| Applied device state | SharedBox | Device owner writes; coordinator/GUI reads | Applied configuration version, capabilities, actual registers, readiness and errors |
| Worker progress | One SharedBox per worker | Each worker writes its own record | Received/decoded/saved counts, backlog, heartbeat, phase and terminal error |
| Session control | SharedBox and command streams | Coordinator requests; workers acknowledge in their own state | Start/pause/cancel generations, epoch and completion acknowledgements |
| Acquisition blocks | Typed lossless SharedStream | One sender per stream; explicitly declared readers | Numerical payload, record/sample position, valid length and epoch |
| Preview products | Typed latest SharedStream | Processing owner writes; GUI/background reader consumes | Coherent images/projections, HCL/RGB, fingerprint, traces and generation |
| Commands and replies | Typed lossless SharedStreams | One request sender per channel; directed reply owner | Operation, request ID, epoch and success/error acknowledgement |
| Diagnostics | Per-worker lossy SharedStreams | Each worker owns its sender | Bounded GUI telemetry; complete diagnostics remain in log files |

Prefer single-writer records and coordinator aggregation over globally incremented
counters or multi-writer dictionaries. Specify integer widths and overflow
behavior; progress must remain exact above 2**32. Publish related state in one
native SharedBox transaction and read consistent snapshots. Keep transactions
short and outside rendering, network or disk work.

Use native typed fields for frequent values. Low-frequency extensible metadata
may use bounded CBOR with a versioned schema. Large numerical arrays belong in
typed fields/stream slots. Define dtype/shape preservation and reject unsupported
or oversized values explicitly. An ever-growing serialized shared dictionary is
not the replacement state model.

## Arrays and scientific processing

Keep accumulators and converter scratch buffers as ordinary local NumPy arrays
inside their processing worker. Publish completed preview products through
SharedStream. The GUI receives owned arrays and can retain them after slot reuse;
it does not render mutable producer buffers or hold interprocess locks while
painting.

Replace `SharedMemoryRegistry`, `MemorySharedNumpyArray`, custom Python circular
buffer IPC and direct GUI reads of writable shared arrays with session resources
and preview subscriptions. `PreviewRepository` becomes a GUI-local cache of
received generations. Publish fields that must agree together, or define an
explicit common generation and assembly rule.

Small editable array state, such as the detector mask, belongs in typed SharedBox
fields owned by configuration. Processing copies a consistent version at a
defined boundary. Borrowed writable shared views are an exception requiring a
documented native ABI need, mapping lifetime and access ownership; they are not
the default replacement for multiprocessing.Array.

Validate sample boundaries and destination capacity before native conversion.
Incoming bursts need not match configured preview depth. Bound block sizes,
split at complete samples, and grow or reject allocations before native calls.
Skipping preview frames must preserve recorded counts, exposure windows,
ordinals, trace statistics and final scientific results.

## Backend boundaries and ordering

| Boundary | Migration |
| --- | --- |
| Flare receiver/processing to GUI | Complete the typed preview contract; migrate registers, controls, cancellation and status to explicit boxes/streams |
| NI FIFO owner to preprocessing/RAW writer | Typed bounded streams, readiness before capture, explicit fresh-epoch handoff when NI stays loaded |
| NI preprocessing to acquisition loop | Typed numerical blocks are integrated; local scientific buffers and stream-based preview publication remain to finish |
| PI native receiver to Python worker | Preserve external ring ABI initially; migrate Python commands, heartbeat, state and previews |
| Workers/GUI to HDF5 writer | Per-producer request streams, directed replies, initialization barriers and persisted-completion acknowledgements |

SharedStream is single-producer. Separate producer processes require separate
channels or one command owner. Declare recording versus preview fan-out: recording
readers are lossless; preview subscribers may skip intermediate generations.
A stalled preview must not become an unintended lossless reader blocking saving.

For HDF5, define ordering per producer/dataset. Acknowledge file/dataset creation
before dependent data starts. Cross-producer dependencies need explicit barriers.
If a total order is required, assign it at a single command owner; arrival order
across streams does not provide that guarantee. Failed asynchronous writes must
prevent a later completion acknowledgement from implying successful recording.

External NI/PI/Flare native receiver rings are separate contracts. Inventory their
buffer exports, executables and platform support. Replacing those buffers needs
a coordinated change and validation in the owning package. Record retained
external rings as explicit boundaries; do not count aliases/import changes as
completion of their migration.

## Lifecycle and synchronization

1. Coordinator creates uniquely named resources and publishes a new epoch's
   manifest. Spawned workers attach using descriptors, never inherited live
   endpoints or mutable NumPy pointers.
2. Required lossless readers attach and acknowledge readiness before hardware
   publication is enabled. Preview readiness has a separate contract.
3. Producers publish bounded complete blocks. Derive capacities/timeouts from
   negotiated rates and measured startup, processing and disk latency; avoid one
   universal short send timeout for all workloads.
4. Normal completion stops production, drains expected records, waits for disk
   flush/persistence acknowledgement, delivers the final preview, then retires
   endpoints. Empty queues and FPGA completion alone do not mean saved completion.
5. Cancellation pauses upstream publication, signals downstream cancellation,
   then drains or explicitly aborts under the recording policy. Partial-message
   waits must wake. Intentional Stop must not appear as unexpected consumer loss.
6. After release acknowledgements or bounded join/termination, the owner closes/
   unlinks resources. Restart uses a fresh epoch, never an ended stream or a
   potentially abandoned write lock.

Replace interprocess event/lock semantics with owned request/status records,
commands and SharedBox native transactions. Verify native notifications before
depending on them for wakeups. Background watchers may signal local threading
events; bounded polling is an explicit measured fallback. Qt must not wait
synchronously for another process's lock or acknowledgement.

## Linux and Windows requirements

- Use spawn-compatible worker entry points and descriptors on both OSes. Linux
  correctness must not rely on fork inheritance. Keep the launcher replaceable.
- Isolate priority, executable discovery, signal handling and logging differences
  in platform adapters. FPGA/acquisition workers now use the guarded priority
  adapter; retain that portable policy as the remaining launch paths migrate.
  Correctness must not require administrator/root priority privileges.
- Use portable resource names and pathlib paths. Verify close/unlink, peer death,
  stale-resource cleanup and repeated launches on both OSes. Account for Linux
  `/dev/shm` limits; never unlink another live session's resources.
- Translate Linux termination signals and Windows shutdown into the same bounded
  acquisition lifecycle. Keep platform details outside scientific processing.
- Verify SharedBox installation/builds for the supported Python/OS matrix and
  check every native decoder/receiver package separately. Verify NI drivers and
  PI executable availability before claiming hardware support. Missing optional
  drivers must not prevent GUI startup or unrelated backends from working.
- Keep pywin32 and Windows desktop integration conditional. Configuration paths,
  log files and worker executable selection must have Linux implementations.
- Run Windows CI/software IPC, simulator and offscreen Qt checks. Linux CI and
  local Linux probes are deferred by user instruction. Adding a workflow is not
  evidence that it ran; record actual execution separately.

## Implementation milestones

**Partial** means integrated work exists but implementation or acceptance criteria
remain open. The delivered column identifies finished components within those
milestones. Only a fully satisfied milestone is marked **Complete**.

| Milestone | Status | Delivered | Remaining acceptance/work |
| --- | --- | --- | --- |
| F00 Flare snapshot prototype | Complete | Typed normal/DFD snapshots, spawn/UI tests and final delivery | None for the prototype scope |
| F01 Schemas and full inventory | Complete for application-owned edges | Typed contracts and maintained owner/capacity inventory; external TTM/native-ring audit | External internals are explicitly retained at dependency boundaries |
| F02 Native API/platform probes | Partial acceptance | Windows 3.13 spawn, ownership, cancellation and peer-death checks; NI package release wheels verified separately | Full application Python matrix; Linux deferred |
| F03 State and control migration | Complete | Native startup documents, scientific/preprocessing progress and cancellation; NI/PI/RAW state and typed live processing requests | None for application-owned state transport |
| F04 Local accumulators and previews | Complete | NI/PI worker-local arrays, coherent typed snapshots, owned GUI caches and request-owned masks | Scientific calibration remains a separate acceptance concern |
| F05 NI numerical channels | Complete for tested modes | Direct native FIFO publication, downstream readiness, explicit consumption, normal/DFD/HDF5/RAW stop/restart acceptance | Long-duration load envelope remains to characterize |
| F06 PI and remaining Flare IPC | Complete at application boundary | PI native handoffs/previews; explicit Flare command/result/log service and desired/applied controls | Physical detector acceptance and dependency-owned native internals are distinguished in the audit |
| F07 HDF5 service | Complete | Directed roles, bounded numerical fragments, writer observations, close/shutdown barriers; old pending Value removed | None for application-owned transport |
| F08 Cleanup and obsolete IPC removal | Complete for active application paths | Removed Manager/shared-array/circular-buffer/Crossbeam relay paths, isolated worker imports and bounded cancellation | Historical comparison benchmarks use old transports only as comparison sources |
| F09 Windows and physical acceptance | Partial acceptance | Full Windows software suite, isolated Qt checks and 24 successful NI normal/DFD/HDF5/RAW runs through 200x200 | Physical PI/Flare, Python matrix and extended CPU/memory/backlog characterization; Linux deferred |
| F10 Maintained docs and local commits | Documentation complete; local changes uncommitted | Maintained architecture, inventory, evidence, acceptance scripts and updated plan | Review/commit the migration alongside the pre-existing Flare working-tree edits; no push |

Delivered code checkpoints:

| Commit | Integration |
| --- | --- |
| `91a6791` | Numerical output streams and HDF5 request/reply service |
| `a5ccbdb` | NI FIFO epochs and capture readiness gating |
| `7cfb5cb` | NI state and owner-directed register streams |
| `ebc3249` | PI lifecycle and native progress records |
| `f0e92da` | Numerical preprocessing without Python integer materialization |
| `ca2be53` | Shared scientific processing requests and reset generations |
| `03747f4` | NumPy configuration/register serialization fix |
| `7ade2cd` | RAW recording records, durable completion and GUI/metadata integration |

Temporary compatibility must have a removal milestone. Each boundary must pass
its contract and existing regressions before switching the next boundary. Do not
declare completion while old application IPC remains an active fallback.

## Acceptance and measurement

Maintain an inventory: old symbol, replacement contract, owner/readers, capacity,
platform coverage and removal status. Audit active Manager, multiprocessing
Queue/Value/Array/Event/Lock, shared_memory and sharedctypes uses. Document launcher
internals and third-party implementation details separately. Update tests/plugins
and architecture names instead of retaining misleading shared_dict/shared_array
aliases indefinitely.

Test large exact counters, coherent versions, owned arrays/dtypes, empty shapes,
bursts/fragmentation, full/empty, slow consumers/disks, producer/consumer death,
cancel during partial sends, final-frame delivery, multiple instances, persistent
worker restart and cleanup. Verify native decode bounds. Run existing NI/PI/Flare
process, simulator, scientific-output, recording and GUI regressions.

Compare RAW/HDF5 records and scientific/preview totals. Preserve diagnostics for
explicit incomplete runs. Measure throughput, CPU, memory plateau, backlog,
snapshot age, Qt event-loop latency, Stop acknowledgement and finalization
separately. Measure startup too; replacing IPC does not automatically remove
synchronous initialization stalls.

Repeat 1000 x 1000 normal cases at 0.5, 1, 10 and 100 us, standard DFD with 91
phase bins and the requested 2 us setting, and 200 x 200 at 2 us x 10 bins or the
backend-equivalent profile. Record the actual hardware interpretation of DFD
timing. Use dummy data, zero or near-zero scan span and disabled illumination.
Firmware/link-rate rejection is a reported result, not something shared memory
can make physically achievable.

Future Linux software-only acceptance should run without NI/PI drivers or
connected hardware, but it is outside the current validation scope. Physical
acceptance is per OS/backend/driver combination; simulator tests cannot establish
it. Linux execution is unverified and does not block Windows completion.

## Current implementation evidence

The following sections are a chronological evidence log. For the present
completion status, use the summary and milestone table above.

### Historical F00 checkpoint

At F00, `SnapshotStream` replaced Flare's normal/DFD preview mailbox.
It commits typed image arrays and CBOR metadata together, with a latest reader
and owned received arrays. Sender completion is separate from reader retirement,
including tests executing tasks in the same process.

Windows spawn, final delivery, metadata tuples/arrays, owned output, cleanup and
Flare process/UI tests passed: **154 tests**. Documentation and new-module lint
checks pass. Python 3.11 and SharedBox are declared requirements. Revisit large
trace metadata for typed fields in the complete preview contract.

These results establish F00 only. Subsequent state/backend integrations are
recorded below and in the milestone table. Fresh-branch physical acceptance and
Linux execution have not been established. Earlier-branch results do not count
as this design's acceptance.

### Implementation progress: typed state foundation

`acquisition/ipc_records.py` now defines native typed `WorkerProgress` and
`SessionControl` records. Progress has a single publishing process, schema/epoch
checks, monotonic signed 64-bit record counts, revision, heartbeat and terminal
state/error. Control is coordinator-owned, starts with capture disabled, and
requires pausing before sticky cancellation. Invalid transactions preserve the
previous snapshot. These contracts are foundations, not a dict/Value factory;
backend integration and removal of existing IPC are still pending.

Windows spawn tests verify counts above 2**40, writer ownership, epoch rejection,
overflow/decreasing-count rejection, rollback and cancellation rules.
`worker_runtime.py` isolates optional process-priority tuning; FPGA/acquisition
workers no longer call Windows priority constants directly. A simulated POSIX
test verifies that the ordinary-priority path needs no Windows dependency.
This is not an actual Linux test: `wsl --list --quiet` reports WSL is not installed
on this host. Linux execution was subsequently deferred by the user; it is not
a prerequisite for completing F02/F09 on Windows.

The acquisition package now loads its public exports lazily, so importing typed
IPC contracts does not eagerly import HDF5/Qt or hardware dependencies. The
`sharedstream-contracts.yml` CI definition now covers Windows and Python
3.11/3.13 with only SharedBox, NumPy and pytest installed. Linux jobs are deferred.
It intentionally runs
the portable contract tests without the hardware-oriented root conftest. No CI
run has been triggered or claimed. Locally, all seven isolated contract/snapshot
tests pass; the broader state/FPGA/manager checks passed 101 tests and five
subtests. Backend integration is still in progress.

### Application process inventory and integration status

| Process boundary | Current fresh-branch integration | Still required |
| --- | --- | --- |
| GUI to Flare processing | Typed PreviewSettings SharedBox and SessionControl cancellation; SnapshotStream previews | Live register ownership/state, logs and progress |
| GUI to Flare worker pool | Existing ProcessPool task/results | Explicit command/result streams and manifest-only worker bootstrap |
| GUI to PI Python worker | ConfigurationStream; PiControl heartbeat/stop requests and PiProgress lifecycle/native counters; role-owned storage streams | Common acquisition state, scientific preview arrays and native-ring bridge |
| NI control to preprocessing/RAW | FifoSession manifest plus per-FIFO WordStream channels; NiRequest/NiStatus records and register request/reply streams | Common pipeline state migration and physical acceptance |
| RAW writer to coordinator/GUI | RawConfiguration manifest, SessionControl cancellation and writer-owned RawProgress | Wider restart/crash acceptance and common GUI lifecycle removal |
| Preprocessing to scientific processing | Typed WordStream numerical blocks | State/counter migration, local accumulators and preview publication |
| Scientific workers to HDF5 service | Explicit role-owned request/reply streams with typed bulk blocks | Remaining progress-state integration, wider validation and recording lifecycle audit |
| GUI to external TTM application | Existing subprocess/TCP integration | Document/control bridge; assess whether its separately owned executable can adopt the new protocol |
| PI/NI native receiver internals | Existing package-owned interfaces; NI dependency now has a tested native SharedStream bridge prototype | Wire NI native acquisition to the bridge, validate schema/capacity/lifecycle, align app protocol and review PI/external interfaces |

Preview settings and cancellation are now wired into the production Flare path;
these are no longer unused state foundations. The preview record has typed channel
selection, estimator, trace settings and reset generation, with GUI-only writes
and consistent worker reads. A local in-process settings source remains supported
by the standalone acquisition service. It is not used as a production Manager
fallback. Native driver imports are lazy where Flare startup would otherwise
eagerly import NI.

PI worker configuration no longer uses multiprocessing.Queue. Configuration is
published once by its coordinator and consumed through a lossless stream. The
64 KiB bound is explicit, failed encoding/overflow does not consume publication,
and creator/attached-process cleanup is separate. Windows pathlib values are
normalized to portable path text before CBOR encoding.

New spawned tests cover typed settings/ownership, coherent rollback, exact trace
generations, selection None versus empty, configuration handoff, paths and
overflow recovery. These pass all six tests. The wider backend migration remains
in progress; the inventory above deliberately distinguishes actual integration
from foundations and outstanding edges.

Integration verification: 249 Flare service/process/UI and state-contract tests
pass after fixing eager NI imports. Another 60 register-browser/import-isolation
and typed-settings tests pass. The PI library/configuration rerun passes 28
tests after correcting pathlib serialization; its earlier GUI run passed all
28 GUI cases. Portable isolated contracts passed 13 tests. These are Windows
software/simulator results; no new physical hardware acceptance is claimed.

### Numerical streams and HDF5 service integration

HDF5 now uses `StorageService`/`StorageProducer` with explicit control, processor
and PI producer roles, each owning a request/reply stream pair. Production
`h5_command_queue`/`h5_response_queue` plumbing has been removed. Bounded CBOR
headers describe operations; numerical payloads use typed byte-array stream
blocks with dtype/shape metadata rather than pickled queues or CBOR bulk arrays.
The active file has one producer owner; a different role cannot close or mutate
it. Writes preserve producer order, acknowledgements follow actual operations,
asynchronous failures poison the service and a stopped service requires a fresh
acquisition. The first storage/backend checks passed 41 tests and five subtests;
the strengthened storage checks passed 13, including a 40 MB payload larger than
the ring, exact uint64 values and write-error propagation.

NI preprocessing output now uses `WordStream` numerical channels and explicit
send/receive/readiness/cancel methods. Slots carry contiguous uint64 blocks and
word positions; receivers reject discontinuities. Blocks split on eight-word
boundaries, supporting both 25- and 49-channel samples. Reader registration
precedes sending, and cancellation wakes readiness/backpressure waits. GUI
backlog inspection does not claim the acquisition reader. Decoder scratch
capacity checks and buffered-frame draining accompany this migration. The
combined block/storage/software-trigger checks passed 40 tests and five subtests.

A broad regression run completed with **1819 tests and 47 subtests passing**;
42 isolated Qt cases were deselected as configured. Evidence is under ignored
`data/performance/fresh-full-regression.log`. Later transport guards have focused
checks and will be included in the next final regression run. Additional
multiprocessing state, NI FIFO input,
task dispatch, diagnostics and preview-array removal remain open; neither F03,
F04, F05 nor F07 is declared fully complete from these partial integrations.

### NI FIFO input and persistent-controller handoff

The NI process now publishes detector words through `FifoSession`, whose typed
SharedBox manifest names fresh main/aux WordStreams for each acquisition epoch.
Preprocessing and RAW workers attach their own readers. A persistent NI owner
observes the new manifest rather than reusing a reader/sender from the previous
acquisition. Creator processes own unlink; attached processes release handles.
Concurrent main/aux publication uses independent stream senders.

The GUI defers NI start pulses through its timer until required readers have
attached. The timer is scoped to manifest/epoch identity and abandons a cancelled
start, so readiness does not block Qt or accidentally start a later acquisition.
Teardown pauses upstream publication before downstream cancellation. RAW readers
register before acknowledging software-trigger readiness. Unexpected consumer
loss raises a transport error; NI thread errors stop the owner and are visible
through process liveness checks. Unused FIFO request/write queues and their dead
worker methods have been removed; register/control state migration remains.

Verification: initial integration checks passed 107 tests and five subtests;
subsequent cleanup checks passed 101 and five subtests. Persistent-producer and
software-trigger checks passed eight tests, including three acquisition epochs
with different consumer processes. The final FIFO/FPGA/RAW checks passed 79, and
69 readiness/FPGA tests explicitly verify that capture does not start before
reader registration and that cancelled waits issue no start pulse. All are
Windows software/spawn checks. Physical acceptance is still pending for these
new paths and the remaining broader migration stays active.

### NI requests, status and register ownership

NI no longer allocates Manager events, lists, values or an initialization-error
dictionary. `NiRequest` contains coordinator-owned run/stop requests, FIFO
selection and chunk sizes. `NiStatus` contains worker-owned readiness, connection,
VI-started/stopped observations, actual FIFO depth and the first terminal error.
Each controller launch gets fresh state. Handshakes have deadlines, inspect
worker liveness and propagate initialization errors. Stop is sticky for a launch.
Unused expected-word counters were removed from the NI controller; acquisition
progress still belongs to the common pipeline migration.

`NiRegisterService` now routes reads and acknowledged writes through bounded,
lossless request/reply SharedStreams with request IDs. Only the NI process opens
the primary and optional secondary NI sessions; the GUI no longer opens a second
primary session for registers. Register aliases and actual-name read-all behavior
are preserved in the device-owner handler. Register documents have a 1 MiB bound.
Timeout/disconnection poisons the command connection: writes are not implicitly
retried after an uncertain outcome. Initial register settings use the one-shot
ConfigurationStream and a worker-local copy; the old Manager register dictionary
was removed. Native Rust DMA receivers remain threads/library interfaces inside
the NI process, not extra Python processes.

The NI idle owner waits for commands rather than busy-spinning. Its Rust reader
readiness event is thread-local and created after spawn. A failure initializing
any requested hardware register aborts startup. Cleanup attempts abort/reset/close
for both sessions, retains the first failure and publishes stopped state. An owner
that survives forced termination retains its IPC handles for a shutdown retry.

Windows verification: 237 integration/register/manager tests and five subtests
pass. Nine new NI contract tests pass, including spawned production-worker runs
against simulated primary/secondary sessions, bad initialization, cleanup,
record ownership, exact values above 2**32 and register request/reply recovery
after ordinary device errors. These are software tests; physical acceptance and
the remaining common-state/preview/task-dispatch milestones remain open.

### PI lifecycle and status integration

PI Python workers now use `PiControl` for coordinator-owned GUI heartbeat and
sticky stop requests, and `PiProgress` for worker-owned connection/completion,
native abort outcomes, process identity, queue occupancy and exact counters.
The JSON character array, heartbeat Value and connected/done/stop process events
are removed. These are explicit native fields, not a serialized shared dictionary
or an Event/Value-compatible wrapper. Frame/preview counters persist across
throttled updates, publications are atomic, errors retain their first cause and
signed 64-bit counter overflow is rejected. Native diagnostic text has explicit
64-character identity/state or 4096-character error bounds.

The controller uses `is_connected`, `has_finished`, `stop()` and `statistics()`
instead of interprocess Event handles. `McsManager.get_detector_status()` reads
the PI worker's native snapshot directly for plotting and software-trigger error
handling. Duplicate PI status/error publication into the Manager dictionary has
been removed. The common acquisition completion event and configuration/preview
objects are still legacy IPC and remain scheduled under F03/F04; this PI change
does not claim their migration.

Six portable PI record tests pass, including separate-process ownership, exact
counts above 2**32, rejected updates and retained final frame/error data. The
PI/library/software-trigger checks pass 59 tests after preserving the complete
native process identity/ring-statistics fields. Another 59 GUI tests passed
before that additive metadata correction. The Windows contract workflow now
includes PI record tests; editing that workflow does not imply a remote CI run.
The full Windows regression passed **1837 tests and 47 subtests**, with 42
isolated Qt cases deselected, in 312 seconds. Evidence is in ignored
`data/performance/fresh-integration-regression.log`. The isolated portable
contract selection also passed all 19 tests. Physical tests remain pending.

### Remaining common-state split (implementation order)

The next integration replaces the shared acquisition dictionary and array bundle
together; it must not introduce a generic SharedBox-backed dictionary factory.

1. A per-acquisition configuration stream carries geometry, detector/timing,
   expected word counts, output paths and software-trigger mode once to each
   scientific worker. RAW now uses a typed immutable configuration manifest with
   its output paths and exact expected/frame word counts, read locally at startup.
2. A GUI-owned processing-request record carries channel selection, accumulation,
   mask, trace/FCS reset generations and snake compensation. Workers copy its
   coherent version at processing boundaries.
3. Separate preprocessing, scientific and RAW progress records own their counts,
   last-block lengths, positions, trigger readiness/frame counts and terminal
   errors. Storage acknowledgements remain the authority for persisted data.
4. Per-worker cancellation requests and readiness/completion observations replace
   common acquisition events. Completion must follow final preview publication
   and required storage acknowledgements; paused/cancelled epochs cannot restart.
5. Scientific accumulators become local arrays. A coherent latest preview stream
   carries XY/XZ/ZY products, fingerprint, HCL/RGB, trace/FCS and generation;
   PreviewRepository retains owned GUI-local arrays. Mask edits use requests,
   never a writable GUI view into worker accumulators.

Flare still needs explicit task/result/log streams and device-request ownership.
Its current ProcessPoolExecutor and Manager live-control state are open work,
even though Flare preview/settings/cancellation already use native contracts.

NI preprocessing now retains numerical input blocks instead of expanding every
uint64 into a Python integer list and reconstructing an array. The default path
forwards one owned block directly; requested batching concatenates blocks once.
The redundant dtype selector was removed because WordStream declares uint64.
Spawned end-to-end tests cover direct forwarding and batching, exact values above
2**53, counter agreement and bounded stop. Remaining preprocessing counters and
events still migrate with the common-state contracts; this performance change
does not claim their removal.

### Shared scientific-processing requests

`ProcessingRequest` is now the GUI-owned native record for channel/lifetime
selection, estimator, projection, preview/trace/FCS/accumulation flags, DFD peak
correction, snake delay and trace/FCS reset generations. NI reads a coherent
snapshot at each processing boundary, and PI receives the same request contract.
Live selections no longer travel through the Manager dictionary. The generic
`update_shared_dict`/`read_shared_dict` GUI API has been replaced by typed
processing configuration. The shared snake-delay Value, two reset Events and
their mirror threads were removed. GUI reset requests advance native generations
directly, including when no processing worker exists.

Seven portable ownership/rollback/generation tests pass. Integration checks
passed 76 tests and five subtests; GUI checks passed 197 tests. A later focused
run passed 44 tests and five subtests after adding a direct GUI publication test
and routing snake compensation through the same native snapshot. The final reset
API cleanup has a separate manager/contract rerun. Common immutable configuration,
progress, cancellation and shared scientific arrays still remain to migrate.

Preview-start serialization correction: GUI scan offsets/calibration are NumPy
arrays. Both the one-shot configuration stream and NI register request/reply
streams now normalize real numerical/boolean arrays and NumPy scalars into
CBOR-compatible native sequences/scalars, recursively including nested paths.
This conversion is restricted to bounded configuration/register documents;
acquisition blocks retain their numerical stream payloads. Exact large integers
are preserved, and unsupported array types fail without consuming one-shot
publication. All 152 configuration/NI/register checks pass, including spawned
production-worker startup with NumPy offsets and live array writes/readbacks.

### RAW recording state and durable completion

The RAW writer no longer receives shared dictionaries, multiprocessing counters
or acquisition/stop Events. `RawConfiguration` describes its active FIFOs, output
paths, expected/frame word counts and Z geometry. `SessionControl` owns sticky
coordinator cancellation; `RawProgress` belongs to the writer and publishes
readiness, per-FIFO words/bytes, positions, backlog and terminal outcomes. The
creator owns unlink; attached workers close their handles. Each recording uses
fresh records. Public file metadata retains its existing attribute names through
the HDF5 serialization boundary rather than a compatibility IPC dictionary.

Startup failures, including opening the second output, now enter the same error
and cleanup path as writes. Output creation is exclusive, so an existing file is
preserved. Readiness follows output creation and reader attachment. Stop drains
queued data before flush/fsync/close. Terminal completion and success are distinct:
failed or interrupted recordings cannot claim durable success. A successful
recording has exact requested word counts and matching final file sizes. Counter
overflow is rejected atomically at the signed 64-bit file-offset limit. A killed
writer leaves done false; the coordinator reports its exit without inventing a
worker acknowledgement.

RAW mode no longer allocates scientific decoder streams, legacy progress
counters, a receiver-start Event or the unused HDF5 pending counter. GUI progress,
software triggering and legacy RAW metadata read the explicit records. Progress
is expressed in words consistently; the old extra scaling of RAW/analog and
49-channel preview progress has been corrected. The common normal/DFD scientific
worker still uses its legacy state and mutable preview arrays; F03/F04 remain open.

Focused Windows acceptance passed 81 tests and 16 subtests, covering exact large
words, both FIFOs, cancellation/draining, existing-file protection, fsync failures,
crash detection and counter overflow. The full regression passed 1855 tests and
47 subtests, with one outdated PI GUI fixture failing because it lacked the
coordinator-local filename field. That fixture was corrected and its dedicated
GUI rerun passed. The final RAW/configuration/NI/trigger/manager selection passed
96 tests and 16 subtests, including two fresh RAW epochs, zero expected counts,
progress units and abnormal exit reporting after file finalization. Zero expected
counts remain incomplete after cancellation rather than reporting empty success.
Physical dummy-data, zero-span tests remain pending.

Repeated Preview error investigation: session `261127-143123` started at 14:31,
before the NumPy serialization fix was committed at 14:35. Its later FPGA SPAD
startup errors came from that process's old loaded configuration encoder. A
fresh process using the workspace module successfully serialized NumPy scan
offsets/calibration. The GUI process must be fully restarted to load this fix;
restarting only acquisition workers does not replace already imported GUI code.

### NI native SharedStream dependency review

Reviewed local `nifpga-fast-fifo-recv` commit `f48426a` on 2026-11-27. It adds
`bridge/stream_box.cpp`, its C ABI header and a hardware-free interoperability
proof. The bridge reserves/publishes SharedStream slots natively. The proof
passed all five variable-length uint64 batches with the system Python's
SharedBox **0.12.0**. The dependency's existing Rust suite also passed all six
tests (`cargo test --offline --locked`); those tests exercise the legacy reader.

This is a prototype dependency capability, not an integrated BrightEyes FIFO
backend. The dependency still exports only `NifpgaFastFifoRecv`; its production
Rust reader still uses Crossbeam, and the proposed `NifpgaFastFifoRecvStreamBox`
class is not implemented/exported. Bridge compilation is not wired into Cargo.
BrightEyes' installed 0.102.2 extension likewise exposes no stream API.

Required before integration:

- Select and validate the shared dependency version: BrightEyes currently has
  SharedBox 0.11.1, where the proof fails importing `get_schema_hash` and the
  `__sharedbox_stream__` capsule method is absent. System-Python proof success
  does not establish compatibility in the application's virtual environment.
- Validate the full item layout/dtype/dimensions and reject sample counts above
  the slot's declared maximum before copying. The current `sbox_send_samples`
  performs `memcpy(n * sizeof(uint64_t))` without that capacity check.
- Connect the native NI read to reserved payload storage; the proof currently
  copies a synthetic input array and does not exercise hardware acquisition.
- Define bounded/interrupted reservation waits, reader readiness, peer death,
  abandoned reservations and fresh-stream restart; package and test the optional
  flavour without changing legacy users.
- Align the application protocol. The proof uses a uint64 sequence with capacity
  eight; WordStream currently uses a signed Python-int field and 131072-word
  maximum. BrightEyes expects cumulative word positions, while the proof sends
  batch ordinals. Match both the schema hash and sequence meaning explicitly.

Once implemented, direct native stream publication can replace the Crossbeam
queue and Python `get_data_as_numpy()`/republish relay. It still needs consumer
copies and measured throughput/CPU/memory/stop behavior. No hardware test, package
installation, dependency upgrade or acquisition-backend switch was made during
this review. The library's own PLAN.md header still says implementation has not
started, despite its new bridge proof; that external status file was not changed.
