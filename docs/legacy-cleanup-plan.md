# BrightEyes-MCS legacy cleanup and readability plan

Simplify the application while preserving supported acquisition workflows,
scientific results, saved configurations, file formats, hardware behavior,
plug-ins, and REST interfaces. Work incrementally so each change can be reviewed
and validated independently.

The starting point includes the current SharedStream migration. Follow the
[architecture boundaries](refactoring-architecture.md) and retain the ownership,
backpressure, cancellation, and completion rules in the
[transport architecture](sharedstream-architecture.md).

## Establish the baseline

- [x] Review the current migration changes and record existing test failures,
  skipped checks, and available hardware acceptance evidence.
- [x] Map supported workflows: SPAD, PI SPAD23R, Flare, live preview, normal and
  RAW recording, software triggering, DFD/FLIM, TTM, plug-ins, and REST.
- [x] Identify the existing tests covering each workflow. Add behavioral
  coverage only where a planned change exposes a meaningful gap.
- [x] Record deterministic scientific outputs and representative throughput
  before changing the processing loop.

Preserve configuration round trips, unknown configuration and plug-in keys,
HDF5/RAW schemas, register conversions, array shapes and types, and exact counters.

## Remove obsolete internals

- [x] Audit unused imports, commented-out implementations, abandoned debugging
  hooks, forwarding methods, and compatibility modules.
- [x] Review `acquisition/detectors/backends.py` and old setter aliases in
  `acquisition/manager.py` as deletion candidates.
- [x] Check Python callers, Qt Designer connections, bundled scripts, documented
  interfaces, and plug-in consumers before removing an entry point.
- [x] Remove confirmed obsolete code in small changes, with evidence for each
  deletion recorded in the implementation evidence below.

The absence of internal callers alone does not establish that a published or
plug-in interface is unused. Retain older hardware behavior wherever it remains
a supported feature.

## Consolidate compatibility handling

- [x] Keep configuration and serialized-format conversions in storage, and
  firmware compatibility in the relevant hardware or detector adapter.
- [x] Extract configuration migrations from `MainWindow.setGUI_data()` into
  focused storage translation functions.
- [x] Give each conversion one implementation and remove duplicated handling.
- [x] Verify old configuration loading and round trips, including unknown keys,
  alongside HDF5/RAW compatibility tests.

Required compatibility behavior remains part of the product even when its
implementation or format is described as legacy.

## Extract workflows from the main window

Work through `ui/qt/main_window.py` in this order:

1. Extract configuration loading, migration, saving, and widget mapping.
2. Extract acquisition preparation, start, completion, and stop.
3. Extract preview selection, processing, and rendering coordination.
4. Extract remaining HTTP and TTM orchestration.

- [x] Extend existing controllers where practical and keep widgets, signals,
  and timers in Qt.
- [x] Consolidate repeated metadata construction used by normal and
  software-trigger acquisitions, preserving metadata specific to each workflow.
- [x] Keep existing entry points while consumers are migrated, then remove
  internal wrappers once the consumer audit permits it.
- [x] Edit Designer `.ui` sources and regenerate their Python modules whenever
  UI wiring changes; do not hand-edit generated modules.

## Simplify acquisition ownership

- [x] Clarify responsibilities between `McsManager`, the acquisition
  coordinator, detector pipelines, storage, and process supervision.
- [x] Use one authoritative owner for each lifecycle state and resource.
- [x] Remove redundant local state only after checking its readers and writers.
- [x] Rename misleading internal concepts such as `SharedMemoryRegistry`,
  which now allocates local arrays, after auditing callers.
- [x] Preserve worker readiness, lossless numerical transport, latest preview
  semantics, cancellation, writer-close acknowledgements, and restart behavior.

Keep changes within existing capability packages rather than adding generic
`core`, `domain`, or `models` packages.

## Simplify scientific processing

- [x] Extract setup, block decoding, image accumulation, trace and correlation
  updates, preview publication, and storage finalization from
  `acquisition/workers/acquisition_loop.py`.
- [x] Use descriptive internal names, explicit units, smaller functions, and
  flatter branches.
- [x] Preserve array types, indexing, processing order, and vectorized operations.
- [x] Compare deterministic outputs and representative throughput against the
  baseline after each processing change.

Avoid adding copies, allocations, or per-sample Python dispatch in numerical
paths without measuring their effect.

## Validate each change

Run focused behavioral tests for each extraction, then the full application
suite and isolated Qt suites using the commands in
[CONTRIBUTING.md](../CONTRIBUTING.md#validation). Run documentation, lint, and
compilation checks, and reduce the reviewed lint baseline as findings are removed.
Update architecture documentation with the corresponding code change.

Before claiming instrument behavior is preserved, validate affected workflows
on connected hardware using the
[hardware acceptance checklist](refactoring-architecture.md#hardware-acceptance-checklist).
Use the existing scientific migration verifier where applicable and retain its
scope and measurement limits.

## Completion criteria

- Every deletion has evidence that its behavior is obsolete or retained elsewhere.
- Configuration, file-format, REST, and plug-in compatibility checks pass.
- Scientific outputs remain equivalent, including exact integer counters.
- Representative performance has no material regression.
- Large orchestration methods delegate to clearly owned workflows.
- Documentation describes the resulting implementation and its validation limits.

## Implementation evidence

The software cleanup was applied on 1 December 2026 against checkpoint
`7d42b20`, preserving the existing converter and test cleanup. Before extraction,
the full suite passed 1,889 tests and 47 subtests, with 42 tests deselected by the
normal isolation policy. The separate channel-delay and console suites passed
four and five tests respectively. No tests were skipped in that baseline run.

### Workflow coverage

| Workflow | Automated coverage |
| --- | --- |
| SPAD and NI lifecycle | `test/test_mcs_manager.py`, `test/test_detector_pipelines.py`, `test/test_fpga_idle_control.py`, `test/test_preprocessor_stream.py` |
| PI receive, preview and recording | `test/test_pispad23_library.py`, `test/test_pispad23_library_gui.py`, `test/test_pispad23_microimage_h5.py`, `test/test_pispad23_stream_image.py` |
| Flare control and recording | `test/test_flare.py`, `test/test_flare_controls.py`, `test/test_flare_service.py`, `test/test_flare_ui.py`, `test/test_flare_legacy_compatibility.py` |
| Normal and RAW output | `test/test_refactor_contracts.py`, `test/test_h5_metadata_compatibility.py`, `test/test_raw_recording.py`, `test/test_raw_stream_large_counters.py` |
| Software triggering | `test/test_software_trigger_acquisition.py`, `test/test_software_trigger_gui.py` |
| Lifetime and DFD | `test/test_lifetime_estimation.py`, `test/test_lifetime_scaling.py`, `test/test_software_trigger_acquisition.py`, `test/test_flare_dfd.py` |
| Configuration and metadata migrations | `test/test_configuration_migration.py`, `test/test_refactor_contracts.py`, `test/test_mainwindow.py` |
| Scalar preview projections | `test/test_scientific_images.py` |
| Plug-ins and REST | `test/test_plugin.py`, `test/test_plugin_api.py`, `test/test_restapi.py` |
| TTM and other remote panels | `test/test_mainwindow.py`; the external TTM application remains a hardware acceptance boundary |

### Ownership and compatibility

`MainWindow` delegates 68 existing entry points to `ConfigurationForm`,
`AcquisitionPresenter`, `PreviewPresenter`, and `RemoteControls`. These Qt
adapters receive explicit capability state, widget references, service references
and named callbacks. They hold no window object. `workflow_bindings.py` composes
these dependencies and keeps legacy attributes synchronized with one state owner.
Existing signals, plug-in methods and REST status remain available. Standalone
tests exercise the capabilities without constructing `MainWindow`.
The `ui.qt` package now exports the window lazily; importing a standalone workflow
does not load the main-window module. A compatibility import still returns the
same `MainWindow` class.
Configuration migrations live in storage. Normal and triggered acquisitions use
one HDF5 configuration writer while retaining their different requested/applied
values, GUI snapshots, and trigger-specific metadata.

`McsManager` assembles the pipeline through separate transport, storage,
preprocessor, startup configuration, worker construction and start stages.
`AcquisitionCoordinator`, `ProcessSupervisor`, `AcquisitionStorage`, and the
worker-owned records retain their existing ownership. Callers use `PreviewArrays`
directly. The former allocator and detector import shims, obsolete manager
setters, empty memory package and numerical re-exports have been removed.
Numerical callers import from `scientific_coordinates` or `lifetime`, and detector
callers import from `detectors.models`.

The scientific process delegates numerical work to coordinate, image, frame and
processing modules. Scalar channel and Sum previews share projection, trace and
correlation updates. No per-sample Python dispatch or array copy was added at
these extraction boundaries. Stream consumption, final previews, storage closure
and terminal progress keep their original ordering.

### Deletion evidence

Commented-out Qt, manager and processing implementations and disabled profiler
experiments contained no active behavior. The scientific worker's
`local_fifo_done` dictionary had no readers. Unused widget reads and lifetime-fit
locals had no downstream consumers. The duplicate `waitAfterFrame` form entry
now has one definition with the original final caption and insertion position.
Unused imports were removed after their workflows moved. Live Designer slots,
public file schemas, plug-in entry points and firmware compatibility remain.

The explicit cleanup of compatibility-only code removes old Python import paths
and unused setter names. In-repository callers have been migrated to canonical
definitions. Saved configuration and HDF5/RAW compatibility mappings remain
because they implement active file-format behavior. Simulator test imports only skip
when the simulator module itself is absent; other import failures remain errors.

### Numerical and performance evidence

Run `python scripts/benchmark_scientific_cleanup.py --compare docs/scientific-cleanup-baseline.json`
to compare deterministic numerical hashes and CPU timings. The
[baseline](scientific-cleanup-baseline.json) and
[cleanup result](scientific-cleanup-result.json) cover 25/49 channels with and
without snake scanning. All four hashes match exactly. Measured median kernel
times vary by roughly six percent around baseline; these timings are indicative
and include ordinary machine noise, not a hardware throughput claim.

The benchmark covers coordinate decoding, per-pixel reduction and voxel
accumulation. Spawned-worker tests additionally cover separately triggered
frames, DFD source changes, cancellation, preview ownership and durable output.
End-to-end throughput and physical detector calibration still require hardware
acceptance.

### Original checkpoint output comparison

`scripts/verify_cleanup_h5.py` drives real spawned scientific/storage workers
with deterministic FIFO words and calls the real GUI acquisition preparation and
finalization entry points. The reference is checkpoint `7d42b20`; its output
manifest is retained in `test/fixtures/cleanup_h5_reference.json`.
`test/test_cleanup_h5_reference.py` checks the current implementation against it.

The four cases cover 25-channel normal acquisition, 49-channel snake acquisition,
DFD snake acquisition and RAW metadata. Group names, root/group attributes,
attribute values/types, dataset values/types/shapes, maximum shapes, chunking,
compression and JPEG thumbnail bytes match the original exactly. GUI-generated
scan register values also match. The comparison caught and fixed a missing
thumbnail import that had previously been supplied incidentally by the main
window's HTTP imports. The HDF5 writer now imports its exporter explicitly.

The [software pipeline benchmark](cleanup-pipeline-benchmark.json) repeats a
128 by 64 pixel workload three times per version. It includes process startup,
triggered FIFO input and completed recording, and records observed CPU time,
peak summed process RSS, backlog and completed-run cleanup latency. Median
elapsed ratios are approximately 1.044, 1.044, 1.000 and 0.863 for normal 25,
normal 49, DFD and RAW respectively. This is a software-driven pipeline
comparison, not a physical detector rate or active-cancellation latency claim.
Summed RSS counts shared mapped pages in each process; observed CPU sampling can
miss work between samples or after the last observation of an exiting child.

### Remaining acceptance

Final software validation of the deeper refactor on Windows/Python 3.13 passed 1,903 tests and 47
subtests, with 42 tests deselected by the normal isolation policy. The separate
channel-delay and console suites passed four and five tests respectively.
Documentation, compilation and Git whitespace checks passed. Lint reports no
new findings; the active backlog fell from 275 to 243 findings. The refreshed
baseline adds no allowances and removes 93 stale or resolved allowances.

The main window decreased from 9,250 to 5,929 lines, and the acquisition process
module from 1,591 to 218 lines. Their extracted behavior is maintained in the
capability modules described above. Existing NumPy/Jupyter deprecation and
shutdown diagnostics remain outside this cleanup.

The console test fixture now retains one `QApplication` across all five kernel
tests, matching production ownership. Its assertions are unchanged. This corrects
the application-lifetime mismatch exposed by the reduced import graph; the
isolated console suite passed twice after the correction.

The previously large scientific coordinator is now 60 lines, acquisition
initialization is 17 lines, and preview refresh is 148 lines with separate update
stages. Remaining large configuration mapping sections are widget binding data;
widget construction and signal composition remain in the Qt layer. The typed
`ScanParameters` snapshot owns numerical register calculation, while the shared
presentation models own run/configuration/preview/remote state. The original
file schemas and public compatibility entry points remain unchanged.

- [ ] Run affected connect/preview/acquire/stop/reconnect workflows on attached
  NI, PI and Flare hardware, plus the external TTM application.
- [ ] Measure end-to-end recording throughput, backlog and stop latency against
  the same hardware/settings baseline before release.

Use the existing hardware checklist and scientific migration verifier; retain
their scope and limitations. The checked implementation tasks above describe
software work, not completion of these hardware acceptance tasks.
