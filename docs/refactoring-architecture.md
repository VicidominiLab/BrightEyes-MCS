# BrightEyes-MCS refactoring architecture

The package is organized by responsibility. Internal imports may change during
a focused refactor; published REST and plug-in interfaces must remain compatible.
The legacy `.cfg` schema and HDF5/RAW formats are stable external contracts.

## Package boundaries

The [current architecture](current-architecture.md#package-ownership) lists the
implemented packages and their owners. Keep new code within those boundaries;
do not reintroduce the removed mixed-purpose `libs` or `gui` packages.

## Dependency direction

Acquisition settings and lifecycle state live next to the coordinator that owns
them. Application services coordinate acquisition, hardware, storage, and
plug-ins. Qt adapts those services for users; storage owns every serialized-format
mapping. Acquisition workers may depend on hardware transports and storage
clients but never on Qt.

The package deliberately has no generic `domain`, `models`, or `core` bucket.
New code is placed next to the capability that owns it. The legacy `.cfg`
translator is named explicitly in `storage/legacy_config.py`; it does not define
the in-memory acquisition settings.

## Logging

The application bootstrap configures Python's standard `logging` package and
writes logs to a user-writable location. `%LOCALAPPDATA%/BrightEyes-MCS/log` is
used on Windows, with `BRIGHTEYES_LOG_DIR` available as an explicit override.
The old `core.logging.print_debug` module and package have been removed.

The session file `mcs-log-<session>.log` also receives Python stderr (including
binary writes), native descriptor 2 and the Windows standard-error handle.
Python stderr remains visible in the console. Native output is redirected
directly to the append-only file without a pipe, reader thread or logger lock;
each Python stderr write is flushed immediately. Main and worker processes use
the same session file. Qt warnings, critical and fatal messages and Python
unraisable callback/finalizer exceptions are logged, alongside the existing
unhandled Python/thread exceptions and faulthandler native crash stacks.
Native output can be unformatted between normal timestamped records. These
diagnostics follow the log destination and are disabled by verbosity 0.
An OS force-kill or power loss cannot produce a new traceback; diagnostics
already written remain in the file.

## Plug-in contract

Every built-in plug-in is a package containing `plugin.py` with
`PLUGIN = PluginMetadata(...)` and `setup(context)`. The context exposes tabs,
events, named services, and per-instance state. `_template` is the starting
point for new plug-ins.

## GUI direction

`MainWindow` is the composition root and owns widgets, signals and timers.
Presentation state belongs to Qt-independent capability models in
`ui/controllers/presentation_state.py`. Existing window attributes remain views
of those fields through explicit `StateField` descriptors. Its entry points
delegate to capability adapters in `ui/qt`:
`ConfigurationForm` owns configuration and widget mapping, `AcquisitionPresenter`
coordinates preparation/start/completion/stop, `PreviewPresenter` coordinates
display updates, and `RemoteControls` owns HTTP and TTM orchestration. Constructors
take named state, widget references, callback ports and services. They hold no
window object and cannot inspect arbitrary window attributes. A QWidget parent
is passed only where dialogs and child widgets need one.

Pure scan-duration and ETA calculations remain in the statistics controller.
Configuration migrations belong in storage, alongside configuration and metadata
translation. Common HDF5 configuration groups use one storage helper for both
normal and triggered recordings. Generated Designer files remain data-only.

`workflow_bindings.py` is the sole composition and compatibility boundary for
these adapters. Bound callbacks preserve window signal/plug-in entry points.
The `ui.qt` package exports `MainWindow` lazily, so importing a standalone widget
or workflow does not import the full composition root.
Normal windows share the model directly; the namespace bridge preserves existing
unbound entry points and synchronizes callback side effects for legacy callers.
The lifecycle controller consumes the same run state for GUI and REST status.
`ScanParameters` captures a run's settings and computes register values without
Qt. Serialized configuration keys and HDF5 metadata remain storage contracts.

The scientific loop uses an explicit `ScientificRun` context and separate
request, input, decoding, completion and reset stages. Per-tick preview counters
are carried in `PreviewTick`; frame labels, traces, images, completion and backlog
have separate update methods. These contexts retain array references and exact
integer counters rather than converting acquisition payloads to generic objects.
See the [cleanup plan and evidence](legacy-cleanup-plan.md#implementation-evidence).

## Compatibility checks

Configuration tests round-trip every tracked `.cfg`, including unknown keys and
plugin payloads. HDF5 tests lock format version `0.0.1`, group names, dataset
shape and dtype, and legacy public GUI metadata keys. RAW tests lock `uint64`
counter and metadata behavior.

On Windows with Python 3.13, the channel-delay Qt widgets must run in a dedicated
interpreter because PySide finalizers can cause an access violation when followed
by multiprocessing primitive creation. Real in-process QtConsole tests also run
in a separate interpreter to isolate Jupyter/Qt lifetimes from the rest of the
suite. The normal pytest run excludes the `qt_isolated` marker; the CI template
runs both isolated suites using the commands in [CONTRIBUTING.md](../CONTRIBUTING.md).
The console suite keeps one module-scoped `QApplication` alive across all kernel
lifetimes, matching the desktop application's ownership. Releasing it between
consoles can allow queued Qt/Jupyter callbacks to race with native destruction.

## Runtime paths

Use the existing application path helpers; do not change the working directory or
write into installed package resources. The [current architecture](current-architecture.md)
describes profile migration and user-writable paths.

## Hardware acceptance checklist

Automated tests do not replace validation on attached instruments. Before a
release, validate SPAD and PI SPAD23R connect, preview, normal acquisition, RAW
acquisition, stop, reconnect, HDF5 conversion, TTM, plugins, and REST startup.
