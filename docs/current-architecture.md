# BrightEyes-MCS: current architecture and repository map

This guide describes the implementation in this checkout. For dependency rules
and compatibility requirements, see [refactoring boundaries](refactoring-architecture.md).
For setup, validation, and UI generation commands, see [Contributing](../CONTRIBUTING.md).

## One-page view

BrightEyes-MCS is a Windows-focused PySide6 desktop application for controlling
image-scanning microscopes. The main Python package coordinates the GUI, NI-FPGA
scan control, SPAD or PI SPAD23R detector data, multiprocessing workers, live previews,
HDF5/RAW storage, plug-ins, TTM control, and an optional HTTP API.

```mermaid
flowchart TB
    User[Microscope user] --> Qt[PySide6 GUI]
    Remote[Remote client] --> REST[FastAPI server thread]
    REST --> Gateway[GUI application gateway]
    Gateway --> Qt

    Qt --> Main[MainWindow<br/>current composition root]
    Plugins[Built-in plug-ins] <--> Main
    Main --> Manager[McsManager<br/>acquisition backend]
    Main --> TTM[TTM remote manager]

    Manager --> Coordinator[AcquisitionCoordinator]
    Manager --> Hardware[NI-FPGA control]
    Manager --> Detector{Detector pipeline}

    Detector --> SPAD[SPAD FIFO pipeline]
    Detector --> PISPAD23[PI SPAD23R TCP pipeline]
    SPAD --> Workers[Multiprocessing workers]
    PISPAD23 --> Workers
    PiTimestamp[brighteyes-pispad-libs<br/>timestamp receive / recording / microimages] --> Workers

    Workers --> Shared[Shared-memory preview data]
    Shared --> Qt
    Workers --> H5[HDF5 writer process]
    Workers --> RAW[RAW stream files]

    Cython[brighteyes-mcs-cylibs] --> Workers
    RustFIFO[nifpga-fast-fifo-recv] --> SPAD
    NIDriver[NI FPGA driver and firmware] --> Hardware
```

The most important practical fact is that
[`MainWindow`](../brighteyes_mcs/ui/qt/main_window.py) is still the real
composition root. Configuration, acquisition, preview and remote-control
workflows delegate to Qt adapters with explicit state, widget and callback ports.
Capability models own presentation state. Legacy window attributes expose those
same fields for existing signals, plug-ins and REST consumers.

## Repository map

```text
BrightEyes-MCS/
├── brighteyes_mcs/          Installed application package (the active product)
│   ├── application/         Bootstrap, paths, contracts, plug-ins, Windows setup
│   ├── acquisition/         Manager, pipelines, processes, shared memory, state
│   ├── hardware/            NI-FPGA and TTM adapters
│   ├── storage/             HDF5, RAW, legacy config and name translation
│   ├── api/                 FastAPI/HTTP control surface
│   ├── ui/
│   │   ├── controllers/     Extracted UI-independent behaviors
│   │   └── qt/              Main window, widgets, generated Designer code
│   ├── plugins/             Plug-in API, template and built-in plug-ins
│   ├── scripts/             Bundled ScriptLauncher analysis/calibration scripts
│   ├── cfg/                 Packaged default and plug-in configurations
│   ├── images/              Packaged icon and splash resources
│   └── bitfiles/            Local firmware area; firmware is not packaged
├── test/                    Unit, integration, Qt and hardware-facing tests
├── docs/                    Architecture, register and HDF5 documentation
├── scripts/                 Developer distribution and conversion tools
├── data/                    Placeholder data directory
├── dist/                    Local wheel and source-distribution build output
├── pyproject.toml           Authoritative package metadata and dependencies
└── README.md                Installation and development entry point
```

Only packages matching `brighteyes_mcs*` are included by the root build.
The top-level `scripts/` directory, tests, and local build output are not
importable parts of the installed application package.

## Register views in Status

**Status > Registry editor** contains the three sources **Read Conf. FPGA**,
**Conf. FPGA dict.**, and **Conf. GUI dict.**. **Circular** and **Monitor** remain
alongside it. Each source has one searchable editor containing every register,
including unfamiliar firmware and plug-in fields. The original source pages and
tree widgets are retained by
[`register_workspace.py`](../brighteyes_mcs/ui/qt/register_workspace.py).

The editor shows sortable parameter, current value, type and access columns,
with alternating rows and expandable arrays and nested dictionaries. Use
**Ctrl+F** to filter names or values, or clear **Filter** and use **Find next**
(**F3**) while keeping all rows visible. Each source retains its own filter.

**Group prefixes** is enabled by default. Shared underscore-separated prefixes
become expandable branches: for example, analog output registers collect under
`analog / output / 0`, `analog / output / 1`, and so on when the names contain
those shared levels. Single-child prefix chains are compressed, and numbered
channels sort naturally. A heading shows the number of registers below it.
Individual rows show the remaining suffix; full original names remain in
tooltips, search, and **Copy parameter path**. Prefix headings are read-only and
do not change the underlying configuration dictionary, FPGA register names,
array paths, or Monitor identifiers.

Uncheck **Group prefixes** for the flat list. Switching grouping preserves
current values, selection, and array expansion and does not write any registers.
Finish or cancel an active edit before changing grouping. Refresh preserves
prefix expansion/collapse state and rebuilds the grouping only when the register
structure changes.

Double-click a writable value, press **F2**, choose **Edit value**, or use the
context menu to edit. **Enter** applies and **Esc** cancels. Array elements can be
edited individually. Integer values retain full 64-bit precision; integer input
also accepts hexadecimal, octal and binary notation. Boolean values use a
True/False editor. Invalid values and failed writes appear below the tree.

**Refresh** takes a new sample; **Update automatically** uses the existing
500 ms status refresh cycle. Value-only updates retain indexes, selection,
scroll position and expansion; an active editor is left intact until it closes.
Unchanged rows do not emit redundant model changes. Firmware metadata is
resolved once per batch of view updates.

The context menu also copies parameter paths/values and adds numeric top-level
registers to **Monitor**. The visual dashboard has been removed, including its
extra models, timers, feature switch and benchmark tooling. Its design is
preserved only in the [dashboard design archive](register-dashboard-design.md).

**Read Conf. FPGA** writes directly to connected FPGA controls in native register
units. **Conf. FPGA dict.** uses the acquisition manager's detector-specific
conversions; edits made while disconnected are staged for the next connection.
FPGA access is determined from the active bitfile, or the selected bitfile while
disconnected. Indicators and registers without metadata remain read-only.
**Conf. GUI dict.** edits the associated GUI controls and runs their usual change
handlers. Derived values and disabled controls remain read-only, and edits are
blocked while a software-trigger acquisition is armed. Flare retains its separate
register interface. Numeric top-level values can still be added to **Monitor**
from the context menu.

## Package ownership

| Area | Owns | Important files |
| --- | --- | --- |
| `application` | Startup, resource/user paths, service protocols, plug-in loading, Windows shortcut setup | [`bootstrap.py`](../brighteyes_mcs/application/bootstrap.py), [`paths.py`](../brighteyes_mcs/application/paths.py), [`plugin_service.py`](../brighteyes_mcs/application/plugin_service.py), [`windows_integration.py`](../brighteyes_mcs/application/windows_integration.py) |
| `acquisition` | Acquisition lifecycle, detector selection, processes, queues, shared arrays, preview data | [`manager.py`](../brighteyes_mcs/acquisition/manager.py), [`coordinator.py`](../brighteyes_mcs/acquisition/coordinator.py), [`detectors/`](../brighteyes_mcs/acquisition/detectors), [`workers/`](../brighteyes_mcs/acquisition/workers) |
| `hardware` | Hardware-facing NI-FPGA and TTM adapters | [`fpga.py`](../brighteyes_mcs/hardware/fpga.py), [`ttm.py`](../brighteyes_mcs/hardware/ttm.py) |
| `storage` | Stable serialized formats and their legacy translations | [`h5.py`](../brighteyes_mcs/storage/h5.py), [`h5_schema.py`](../brighteyes_mcs/storage/h5_schema.py), [`legacy_config.py`](../brighteyes_mcs/storage/legacy_config.py), [`converters/`](../brighteyes_mcs/storage/converters) |
| `api` | HTTP status, command, configuration and image endpoints | [`rest.py`](../brighteyes_mcs/api/rest.py) |
| `ui/controllers` | Extracted configuration, lifecycle projection, preview selection, and statistics | [`controllers/`](../brighteyes_mcs/ui/controllers) |
| `ui/qt` | Qt widgets and the current GUI composition root | [`main_window.py`](../brighteyes_mcs/ui/qt/main_window.py), [`main_window_design.ui`](../brighteyes_mcs/ui/qt/main_window_design.ui), [`flim_image_view.py`](../brighteyes_mcs/ui/qt/flim_image_view.py) |
| `plugins` | Small public plug-in API and built-in feature packages | [`api.py`](../brighteyes_mcs/plugins/api.py), [`builtin/`](../brighteyes_mcs/plugins/builtin), [`_template/`](../brighteyes_mcs/plugins/_template) |
| `logging_setup.py` | Process-wide standard-library logging setup | [`logging_setup.py`](../brighteyes_mcs/logging_setup.py) |

Dependency direction should normally be:

```text
Qt UI / HTTP adapter
        ↓
application services and controllers
        ↓
acquisition ─────→ hardware
        ↓
      storage
```

Acquisition workers must not import Qt. Serialized-format mappings belong in
`storage`, not in the GUI or detector pipelines.

## Startup and shutdown

The supported installed entry point is:

```powershell
python -m brighteyes_mcs
```

```mermaid
flowchart TD
    Entry[brighteyes_mcs.__main__] --> Bootstrap[application.bootstrap.main]
    Bootstrap --> Log[Configure logging]
    Bootstrap --> QtApp[Create QApplication]
    Bootstrap --> Setup{First run?}
    Setup -->|yes| Profile[Select microscope profile]
    Profile --> Shortcut[Offer Desktop shortcut on Windows]
    Setup -->|no| Window
    Shortcut --> Window[Construct MainWindow]
    Window --> Config[Copy/load user configuration]
    Window --> Services[Create McsManager, controllers and PluginManager]
    Services --> Plugins[Autoload configured plug-ins]
    Plugins --> EventLoop[Qt event loop]
    EventLoop --> Shutdown[MainWindow.shutdown]
    Shutdown --> Processes[Stop acquisition, HTTP, TTM and FPGA resources]
```

Startup flags:

- `--help` / `-h`: print launcher usage without importing or starting Qt.
- `--setup`: show system-profile and shortcut setup again.
- `--no-first-run`: skip first-run setup.

The application shortcut launches the environment's
`pythonw.exe -m brighteyes_mcs`. A default-enabled second shortcut launches
`cmd.exe /K <environment>\Scripts\activate.bat` and uses `python.exe` as its
icon, providing a shell in the correct environment. A third default-enabled
shortcut targets the selected profile's expanded system-root directory and uses
the standard Windows folder icon. The normal PyPI workflow does not install or
build a BrightEyes-MCS application EXE.

The final central **About** tab contains project credits and citation details,
the BrightEyes-MCS GPL notice and full license, third-party licensing guidance,
and the separate BrightEyes-MCSLL firmware license and credits. Dynamically
loaded plug-in tabs are inserted immediately before About so it remains last.

## Configuration and runtime paths

There are two different kinds of configuration location:

1. Immutable packaged defaults are under `brighteyes_mcs/cfg`.
2. Writable user configuration is copied to `%APPDATA%/BrightEyes-MCS` on first
   run. `%LOCALAPPDATA%` is the fallback if `APPDATA` is unavailable.

The pointer `%APPDATA%/BrightEyes-MCS/current_system` is always per-user. It
selects a complete microscope profile, whose root may itself be per-user or
shared. The first-run dialog and the GUI's **System…** button edit this file.
For example:

```ini
[BrightEyes-MCS]
root = %PROGRAMDATA%\BrightEyes-MCS\systems\microscope-1
configuration_dir = cfg
default_configuration = default.cfg
plugins_dir = cfg\plugins_cfg
plugin_packages_dir = plugins
scripts_dir = scripts
bitfiles_dir = firmware
```

All directory settings may be absolute or relative to `root`. `%NAME%`,
`$NAME`, and `${NAME}` environment-variable notation is expanded. A profile's
configuration directory may contain any number of `.cfg` files; only
`default_configuration` is loaded automatically. Paths beginning with `cfg/`,
`cfg/plugins_cfg/`, `plugins/`, `scripts/`, `bitfiles/`, or `firmware/` are
redirected to the corresponding selected folder. `plugins_dir` stores plug-in
configuration files; `plugin_packages_dir` stores executable plug-in packages.
Historical `current_system` files pointing directly to one `.cfg` remain
supported.

The shared `SystemProfileEditor` used by both first-run setup and the main
window can create the configured root and subfolders. It copies the packaged
`default.cfg` and plug-in defaults only when their destination files are
missing, so an existing microscope configuration is not overwritten.

It can also download any explicitly selected branch of the official
`BrightEyes-MCSLL` repository as a GitHub ZIP. Archive paths are validated
before extraction, the generated GitHub root directory is removed, and files
are written into the profile's `bitfiles_dir`. Firmware remains outside the
wheel and subject to the separate BrightEyes-MCSLL license; the GUI requires
confirmation before downloading it.

First-run setup is a `QWizard` with Welcome, Profile, Structure, Firmware,
Shortcuts, and Finish pages. The Structure page checks every configured
directory plus the default `.cfg`; missing items are displayed and creation is
selected by default. Existing files are never overwritten. Firmware download
is opt-in and retains its separate license confirmation. Each Windows shortcut
is independently selectable and enabled by default. Firmware branch selection,
license acceptance, progress, success, and errors are embedded in the wizard
page. Its worker thread disables wizard navigation during transfer and advances
only after a successful extraction; it does not open the standalone firmware
dialog used by the main System editor.

Shared profiles should normally be read-only for ordinary users, particularly
when they contain Python scripts or plug-ins. Logs, shortcut state, and other
runtime state remain per-user.

Logs normally go to `%LOCALAPPDATA%/BrightEyes-MCS/log`; `BRIGHTEYES_LOG_DIR`
can override the location.

The `.cfg` files are JSON payloads despite the extension. The legacy key schema
is a stable external contract. `LegacyConfigurationCodec` preserves it, while
`LegacyConfigurationTranslator` can build typed `AcquisitionConfig` data.
Currently, the main window still consumes the legacy dictionary directly; the
typed configuration is not yet the main runtime representation.

## Runtime composition

`MainWindow` currently constructs and owns:

- `McsManager`, the main acquisition backend;
- `ConfigurationController`, `LifecycleController`, and `PreviewController`;
- `PluginManager` and the plug-in event signal;
- preview, fingerprint, FLIM, trace, FCS and monitor widgets;
- timers for display refresh, acquisition progress and FPGA watchdog behavior;
- optional `FastAPIServerThread` and `TtmRemoteManager` instances;
- stable signal and plug-in entry points delegating to `ConfigurationForm`,
  `AcquisitionPresenter`, `PreviewPresenter`, and `RemoteControls` in `ui/qt`.

`McsManager` owns:

- `AcquisitionCoordinator`, which wraps start/stop and records backend errors;
- `FpgaHandle`, which owns the NI-FPGA control process;
- the selected `SpadDetectorPipeline` or `PISPAD23DetectorPipeline`;
- `ProcessSupervisor`, `PreviewArrays`, `PreviewRepository`, and
  `AcquisitionStorage`;
- typed acquisition request/progress records, native configuration and numerical
  streams, and owned GUI-local preview caches.

See [Acquisition transport and ownership](sharedstream-architecture.md) for the
complete channel inventory, capacities, lifecycle rules and external native
boundaries. Python multiprocessing launches workers; it does not transport
application acquisition payloads.

## Acquisition modes

| Mode | `do_not_save` | `raw_stream_mode` | Preview arrays | HDF5 writer | Main worker |
| --- | ---: | ---: | --- | --- | --- |
| Preview | yes | no | enabled | disabled | acquisition/preview loop |
| Normal acquisition | no | no | enabled | enabled | acquisition/preview loop |
| RAW streaming | no | yes | disabled | metadata is handled separately by the GUI; bulk HDF5 writer is disabled | detector-specific RAW writer |

These legacy modes use the NI scan-control FPGA session. The difference is how
detector data are received, processed and stored. Selecting **TCP/IP - FPGA Flare**
routes control to the separate `FlareController` and Qt-independent
`FlareAcquisition` service in spawned worker processes. Qt polls results and a
latest-snapshot stream; Flare device work does not use `QThread`.
Its HTTP client, listening TCP receiver, native U32
decoder and recording path do not initialize NI. Slave acquisition is gated until
firmware supports external NI timing. See [Kria Flare](flare.md) for supported
features, connection setup and diagnostics.

### Detector data paths

```mermaid
flowchart LR
    subgraph SPAD_path[SPAD Array or SPAD_TTM]
        FPGAFIFO[NI-FPGA DMA FIFOs] --> RustReader[nifpga-fast-fifo-recv]
        RustReader --> FifoQueue[epoch-scoped FIFO WordStreams]
        FifoQueue --> SpadPre[SpadDataPreProcess]
        FifoQueue --> SpadRaw[SpadRawStreamWriterProcess]
    end

    subgraph PISPAD23_path[PI SPAD23R or PISPAD23TT]
        PISPAD23TCP[PI SPAD23R TCP stream] --> PiRust[Packaged Rust worker process]
        PiRust --> PiRing[Mapped microimage FIFO]
        PiRust --> PiRecord[Native TDC RAW or HDF5 recording]
        PiRing --> PiLoop[LibraryMicroimageWorker]
        PiLoop --> SharedMem
        PiLoop --> H5Queue
    end

    SpadPre --> DataQueues[per-FIFO numerical WordStreams]
    DataQueues --> Loop[detector acquisition-loop process]
    Loop --> SharedMem[coherent preview SharedStream]
    Loop --> H5Queue[role-owned HDF5 command streams]
    H5Queue --> H5Process[H5ManagerProcess]
    H5Process --> H5File[standard HDF5 file]
    SpadRaw --> RawFiles[RAW files]
```

For PI SPAD23R, NI-FPGA remains the scan-control surface, but its detector FIFO is not
used. The library Rust process receives and decodes detector payloads, and the
MCS Python acquisition worker pulls available microimages from its mapped FIFO. The PI SPAD23R emulator in
[`detectors/pispad23/emulator.py`](../brighteyes_mcs/acquisition/detectors/pispad23/emulator.py)
provides a software source for development.

### Processes and communication

| Process/thread | Purpose | Main communication |
| --- | --- | --- |
| Qt main thread | GUI, timers, configuration and orchestration | Qt signals, typed requests and owned preview caches |
| `NiFpgaControlProcess` | NI session, register and SPAD FIFO control | NI request/status records, directed register streams and native FIFO producers |
| PI SPAD23R Rust worker | TCP receive, buffering, decoding and optional TDC RAW/HDF5 recording | mapped microimage FIFO and native status/controls |
| `LibraryMicroimageWorker` | Pull completed microimages; MCS dwell processing, preview and frame assembly | mapped FIFO, owned scientific arrays, preview and HDF5 streams |
| detector preprocessor process | Batch/repack receiver payloads | FIFO WordStreams to scientific WordStreams |
| detector acquisition-loop process | Decode, aggregate, preview and request HDF5 writes | typed configuration/progress, preview snapshots and HDF5 streams |
| detector RAW writer process | Write native stream payloads directly | FIFO WordStreams to `.raw` files with durable progress |
| `H5ManagerProcess` | Own the HDF5 file and perform serialized writes | role-owned command/reply streams and writer status |
| FastAPI server thread | Optional remote API through Uvicorn | Qt signals through `GuiApplicationGateway` |

`ProcessSupervisor` registers the receiver, preprocessor, preview loop and RAW
writer by name. `AcquisitionStorage` separately owns the HDF5 writer process.

## Preview data

In preview and normal modes, workers allocate local accumulators and the GUI
allocates local caches for:

- XY, XZ and ZY intensity projections;
- RGB and lifetime/HCL image products;
- detector fingerprint and mask;
- autocorrelation, intensity trace and DFD trace.

The acquisition-loop process publishes coherent typed generations into
`ScientificPreview`. Qt timers consume owned arrays through `PreviewRepository`
and render their local copies with pyqtgraph. Mask edits use processing requests. RAW mode
intentionally disables these arrays and live preview processing.

## Lifecycle state: two current layers

There are presently two related state models:

| State owner | Values | Used by |
| --- | --- | --- |
| `MainWindow` + `LifecycleController` | `idle`, `acquisition`, `preview`, `acquisition_done` | GUI status and HTTP `/state/`/`/full_state` |
| `AcquisitionCoordinator` | `idle`, `connecting`, `ready`, `previewing`, `acquiring`, `stopping`, `error` | Backend run/stop wrapping and error capture |

They are not yet one unified state machine. When changing start/stop behavior,
check both the GUI transition and the backend coordinator state.

The FPGA connection preference is also distinct from live connection state:
an acquisition can connect automatically, while only an explicit **Keep FPGA
On** choice preserves the session after the run. The watchdog reads
`debug_scan_fsm_status`; quick reset pulses `stop_command` and waits for idle.

## Storage contracts

The stable data contracts are more important than internal Python import
compatibility.

### Standard HDF5

Legacy NI/PI format version: **0.0.1**. Flare uses **brighteyes-flare-1** with
U32 counts, its own metadata and lossless raw conversion; its layout is described
in [Flare files and conversion](flare.md#files-and-offline-conversion).

```text
/
├── data                         uint16 (R, Z, Y, X, Td, detector channels)
├── data_channels_extra          uint8  (R, Z, Y, X, Td, 2)
├── data_analog                  int32  (R, Z, Y, X, Ta, 2), optional
├── thumbnail                    JPEG byte array, optional
├── configurationSpadFCSmanager  attributes
├── configurationFPGA            attributes
├── configurationGUI             attributes
├── configurationGUI_beforeStart attributes
└── rawStreamAcquisition          attributes, RAW metadata only
```

Runtime firmware-v1 names are snake case, while HDF5 intentionally retains
legacy public attribute names through `storage/legacy_names.py`. See the full
[`HDF5 schema`](h5_mcs_scheme_v0_0_1.md).

### RAW acquisition

RAW mode produces a metadata-only HDF5 file plus detector stream files. The
in-package converter supports SPAD RAW reconstruction through
`storage/converters/spad.py`; PI SPAD23R uses `storage/converters/pispad23.py`. The
source-checkout CLI wrapper `scripts/convert_raw_acquisition_to_h5.py` calls the
package converter for either detector. With BrightEyes-MCS installed, run it
from the repository root:

```powershell
python scripts/convert_raw_acquisition_to_h5.py path/to/metadata.h5 -o path/to/converted.h5
```

Keep the accompanying RAW stream files available at the locations described by
the acquisition metadata.

## HTTP API

The optional FastAPI server is created and stopped by the main window. It uses
`GuiApplicationGateway` so route handlers do not directly depend on every
`MainWindow` field.

Main endpoint groups:

- status: `/state/`, `/full_state`;
- commands: `/cmd/`, `/cmd/preview`, `/cmd/acquisition`, `/cmd/stop`;
- configuration: `/gui/`, `/gui/{item}`, `/set`;
- preview/fingerprint export: PNG and raw NumPy bytes;
- `/array/`: a test upload endpoint.

Commands cross from the server thread into the Qt application through signals.

## Plug-ins

The plug-in contract is `PLUGIN = PluginMetadata(...)` plus `setup(context)`.
`PluginContext` offers tabs, events, named services and per-instance state.
Plug-ins are discovered from both `brighteyes_mcs/plugins/builtin/` and the
active profile's `plugin_packages_dir`; a profile package overrides a bundled
package with the same directory name. External plug-ins import the stable API
with `from brighteyes_mcs.plugins.api import PluginMetadata`. Their internal
modules may use local relative imports such as `from .widget import Widget`.

| Built-in | Role | Extra dependency |
| --- | --- | --- |
| `script_launcher` | Embedded-console/script workflow | none beyond base application |
| `channel_delay_skew` | Channel histogram delay/skew analysis | none beyond base application |
| `dfd` | DFD/FLIM preview and post-processing | optional `brighteyes-flim` |
| `ao_system` | Serial-controlled laser/AO hooks | optional `pyserial` |
| `myplugin` | Example/legacy sample plug-in | none |

`_template` is the starting point for a new plug-in. Some built-ins still reach
into `context.main_window`, so the small service API is a direction of travel,
not yet a complete isolation boundary.

## Native and adjacent projects

| Component | Current relationship |
| --- | --- |
| `brighteyes-mcs-cylibs` sibling repository | **Required current runtime dependency.** Cython implementations of raw conversion, autocorrelation and time binning, imported as `brighteyes_mcs_cylibs.*`. |
| `BrightEyes-MCS-libs-rs` sibling repository | Experimental Rust/PyO3 replacement for the Cython package. It deliberately exposes the same `brighteyes_mcs_cylibs.*` compatibility imports, but the root project does not currently depend on this distribution. |
| `nifpga-fast-fifo-recv` | Required native Rust FIFO receiver used by the SPAD NI-FPGA path. This is separate from the Rust Cython-replacement repository. |
| `nifpga` and NI drivers | Required hardware interface. Drivers and bitfiles are installed/provided separately and are not distributed in the Python wheel. |
| `brighteyes-mcs-reader` | Listed by the root package; the bundled `brighteyes_mcs/scripts/shift_vectors.py` ScriptLauncher utility uses it. |

Although local bitfiles may appear under `brighteyes_mcs/bitfiles`, only the
placeholder is tracked and the root package-data list does not include firmware.

## Tests and validation

The root test suite is grouped by behavior rather than mirroring every package:

- acquisition components, detector pipelines/backends and acquisition loops;
- FPGA idle/reset/watchdog/connection behavior;
- HDF5, RAW counters and legacy metadata/configuration contracts;
- plug-in manager/API and channel-delay analysis;
- REST API and extracted UI controllers;
- main-window and scientific-spinbox Qt behavior;
- Windows first-run/shortcut integration.

Normal command:

```powershell
python -m pytest -q
```

The channel-delay Qt module is marked `qt_isolated` and is intentionally run in
a separate interpreter on Windows/Python 3.13:

```powershell
python -m unittest test.test_channel_delay_skew_plugin -v
```

Hardware acceptance remains manual: SPAD and PI SPAD23R connection, preview, normal
and RAW acquisition, stop/reconnect, HDF5 conversion, TTM, plug-ins and REST.

## Refactor status: completed versus still transitional

### Boundaries already established

- The former mixed `brighteyes_mcs.libs` and `brighteyes_mcs.gui` packages are
  gone; there are no compatibility import shims.
- Acquisition, storage, hardware, application, API, UI and plug-in ownership is
  named explicitly.
- Detector-specific SPAD and PI SPAD23R pipeline factories replace branching in many
  process-construction sites.
- HDF5 writes have a dedicated process; preview arrays have a registry/repository;
  child-process lifecycle has a supervisor.
- User-writable configuration/log/shortcut paths no longer require changing the
  process working directory or writing into the installed package.
- The HTTP surface has a narrow gateway and selected GUI behaviors have small
  controllers.

### Still transitional

- `MainWindow` remains large because it composes widgets, signal connections and
  hardware controls. The four workflow adapters receive explicit ports and
  capability-owned state through `workflow_bindings.py`.
- `McsManager` remains mutable, but pipeline setup is separated into transport,
  storage, preprocessor, startup configuration, worker creation and start stages.
- `AcquisitionConfig` preserves legacy configuration data; `ScanParameters` is
  the typed runtime snapshot used to calculate scan registers. Workers retain
  their existing typed request/progress records and startup document schema.
- GUI command state and backend transport state have different purposes. GUI
  and REST status share one presentation model; backend progress remains owned
  by its worker/coordinator.
- Several plug-ins still access main-window internals.
- Generated `main_window_design.py` is large and changes whenever the `.ui` file
  is regenerated; behavior should be edited in `main_window.py` or a focused
  controller/widget, not in generated Python.

## Where to make a change

| Change | Start here |
| --- | --- |
| App startup, first-run or shutdown | `application/bootstrap.py`, then `MainWindow.shutdown()` |
| Scan start/stop or orchestration | `ui/qt/acquisition_presenter.py`, `acquisition/manager.py`, `acquisition/coordinator.py` |
| NI register/FIFO behavior | `hardware/fpga.py`, `acquisition/workers/fpga.py`, `acquisition/fifo.py` |
| SPAD processing | `acquisition/detectors/spad/` and `acquisition/workers/detectors/spad/` |
| PI SPAD23R acquisition/preview | `acquisition/detectors/pispad23/`; native receive/decoding and simulation in `brighteyes-pispad-libs` |
| Scientific processing and arrays | `acquisition/workers/scientific_processing.py`, `acquisition/workers/scientific_images.py`, `acquisition/workers/scientific_coordinates.py`, `acquisition/workers/scientific_frames.py`, `acquisition/preview_arrays.py`, `acquisition/preview.py` |
| Preview presentation | `ui/qt/preview_presenter.py`, `ui/controllers/preview.py`, `ui/qt/flim_image_view.py` |
| HDF5 or RAW format | `storage/`; update schema/compatibility tests and documentation |
| `.cfg` compatibility and forms | `storage/legacy_config.py`, `ui/qt/configuration_form.py`; preserve unknown and plug-in keys |
| HTTP and TTM panels | `ui/qt/remote_controls.py`; public protocols remain in their API/hardware adapters |
| REST API | `api/rest.py` and `application/gui_gateway.py` |
| Plug-in framework or loading | `plugins/api.py`, `application/plugin_service.py` |
| One built-in plug-in | only its package under `plugins/builtin/` where possible |
| Qt layout | edit `main_window_design.ui`, regenerate `main_window_design.py` |
| Distribution/dependencies | `pyproject.toml`; `requirements.txt` installs the local project and its declared dependencies |

The statistics controller owns scan-duration and ETA calculations; Qt timers and
labels remain in `MainWindow`. See [Statistics and ETA](statistics.md) for display
formats, update timing, and estimation limits.

## Related documentation

- [`Refactoring architecture`](refactoring-architecture.md): intended boundaries
  and compatibility rules.
- [`HDF5 schema 0.0.1`](h5_mcs_scheme_v0_0_1.md): exact datasets and metadata.
- [`Low-level FPGA registers`](BrightEyes-MCSLL-registers.md): firmware register
  and FIFO map.
- [`PyPI release guide`](pypi-release.md): build and publication procedure.
- [`Plug-in README`](../brighteyes_mcs/plugins/README.md): minimal plug-in contract.
