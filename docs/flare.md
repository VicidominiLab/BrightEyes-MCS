# Kria Flare acquisition

Firmware 1.9 support and resume status: [integration status](flare-1.9-status.md).
The application discovers multi-DMA ABI 3 capabilities at every run. In this
release, normal mode enables **DMA1 intensity only** and DFD mode enables
**DMA2 DFD3/DFD4 only**. PS-to-PL position streaming is deferred; positions come from
the PL raster and circular XYZ arrays.

Time resolution is entered in microseconds and converted to fabric clock cycles
using the clock advertised by Flare. The current service requires at least 32
cycles per time bin: at 100 MHz the minimum is **0.32 us**, so **0.25 us** (25
cycles) is rejected. This limit applies to normal and DFD scan timing, including
circular scans; selecting 8- or 16-bit counters does not lower it. The error shows
the requested time, converted cycles, clock and supported range in microseconds.

## Firmware 1.10 count widths and identification

The **Kria Flare** configuration tab has independent **Intensity counter bits**
and **DFD counter bits** selectors: 8, 16 or 32, with 32 as the default for both.
Selections persist in configuration profiles and remain fixed throughout a run.
Discovery disables widths the service does not advertise; unsupported selections
are rejected before configuring acquisition. Older firmware keeps its existing
fixed formats (U32 intensity, U16 legacy DFD, U32 scoped DFD).

Intensity limits apply per detector per time bin; DFD limits apply per channel
per phase bin, including extra and reference channels. The limits are 255,
65,535 and 4,294,967,295. Blue squares on the microimage mark physical detector
counters that reached the accepted width's maximum. Their size reflects the
fraction of saturated samples; DFD checks individual phase bins before summing.
Firmware count overflow faults stop the scan and leave the recording incomplete.
Reset and reconfigure before retrying, choosing a wider counter or shorter exposure.

U8/U16 intensity uses FLR5 (A0/A1 markers); U32 retains FLR4/A2. U8/U16 scoped
DFD uses DFD4; U32 retains DFD3. Record sizes, packet sizing, padding validation
and RAW conversion follow the negotiated width. HDF5 retains native U8/U16/U32
counts and `count_bits` metadata; software display sums use U64. Compact files
use `brighteyes-flare-2`, `brighteyes-flare-circular-2` or
`brighteyes-flare-dfd-4`; existing U32 format identifiers remain unchanged.

The panel displays the decoded board and core firmware versions, build calendar
date/time and fabric clock. Version fields encode major/minor/patch in 16/8/8
bits. The packed build timestamp is decoded as calendar fields, not Unix time;
it contains build-local time without a timezone. Missing or invalid values show
`Unknown`. Raw firmware values remain available in the label's tooltip and the
register table, with decoded identity values in register-value tooltips.

With firmware 1.9, enable the existing Circular control and set radius, point
count (1–32), and repetitions, as with SPAD. MCS uses the same generated offsets,
converts their calibrated volts to signed native DAC counts, and sends the three
arrays with configuration before START. Circular dimensions are positive counts.
Intensity HDF5 data retains repetition/Z/Y/X/circular repetition/circular
point/ordinary time-bin/channel axes when circles expand the scan. Its preview
integrates all visits belonging to each raster pixel. These files use container
identifier `brighteyes-flare-circular-1`.

DFD3 uses ungrouped circular-point scope and 32-bit counts. HDF5 `data` has
window/phase/channel axes, with exposure ticks, coordinate ranges, scope,
grouping flags and run/trajectory identities in `dfd_windows`, under container
identifier `brighteyes-flare-dfd-3`. Channels are
physical detectors, extra, then laser reference. Counts and metadata survive
RAW conversion. General line/frame/grouped scopes are deferred; do not reshape
these files using the older six-axis DFD1/DFD2 assumptions. Existing analysis
tools may need explicit support for the window axis.

Firmware 1.9 freezes configuration while a run is active. Use Stop and a new
acquisition to change finite-run geometry. Preview reads geometry again between
finite runs; changes do not modify the active scan. Earlier service behavior
described below remains available on earlier firmware. No connected microscope
acceptance has yet been performed for this update.

Select **TCP/IP - FPGA Flare** in the detector combobox, then open **Config / FPGA / Kria Flare**. Existing FPGA settings are under **Config / FPGA / NI**. Existing detector selections keep their NI control and detector pipelines; they do not connect to Flare or require a reachable Flare board.

Entering Flare mode initializes an empty preview at the current scan dimensions
and displays it immediately. Starting Preview or Acquisition is not required to
clear an image retained from another detector or an earlier Flare session.
Repeating an unchanged detector selection preserves the current Flare image.

## Connection and modes

The default Flare host is `mmskria3`, with HTTP control on port **8081**. With the selectors linked, Flare owns the scan and detector stream without an NI FPGA session. Changing to that route closes an open NI session. This route uses Flare's own configuration and transport.

Use **Scan controller** under **Config / FPGA** and the existing detector
selector to select the two roles.
**Link scan to detector** preserves the default selection. To scan with Flare
without collecting photons, unlink the selectors, choose **Kria Flare** and
**Disable**, then run a finite scan. With Flare 1.11.0, **Flare scan-only timing
outputs** configures the direction, start/end boundary, polarity and width of
each pixel, line and frame pulse. Check pin routing and electrical levels
before enabling the outputs. The scan does not create a photon recording.

For an independently controlled scanner, choose **External scanner** and
**TCP/IP - FPGA Flare**. Use qualified wiring into Flare's sync inputs and enter
the expected geometry and nominal dwell. Use intensity raster mode with one
bin per pixel. Start the external scanner after MCS reports **Flare armed,
waiting for external timing**. The first rising pixel edge opens the first
bin and the final rising edge closes the last bin. Stop in MCS cancels the
capture. Control the motion from the external scanner. Flare 1.11.0 and SYN1
support are required. Intensity rates use the entered nominal dwell. Flare
counts between rising edges, including any flyback. Automatically coordinated NI/Flare and Flare/PI runs
remain pending. See the [selection plan](scan-detector-selection-plan.md).

Click **Connect** to read device identity, supported registers and status. Connecting never resets an existing acquisition. Master acquisition currently requires FLR4 board identity and register schema 3 or 4. DFD requires schema 4 and an advertised `dfd` acquisition mode (reference service revision `fc5f8a9`). Board firmware 1.0.2 with a 100 MHz clock was used for initial integration checks; the clock is discovered for each run. Firmware 1.0.4 from `brighteyes-flare` revision `2985e2f` (2026-10-21) supports live register writes. Board capability bit 4 advertises laser registers; bit 5 advertises acquisition-independent raw register writes. The catalog displays the server's access policies; the server decides whether to accept each write.

The board initiates a separate TCP connection to the GUI computer. The default **GUI receiver port is 9000**; it is independent of HTTP port 8081. Keep the advertised GUI address empty for automatic route selection, or enter an address the board can reach. The bind address controls the local listener. Port 0 requests an automatic ephemeral port, which needs corresponding network/firewall access. Integration checks on this workstation succeeded on 9000 after an ephemeral-port callback timed out.

If HTTP works but start reports a connection timeout, check the advertised address, receiver port and inbound TCP access on the GUI computer. No firewall changes are made by the application. Optional REST authentication reads `FLARE_API_TOKEN` from the environment; the token is not saved in profiles or acquisition metadata.

**Bins per DMA packet** defaults to **Auto** (stored as `flare_packet_bins=0`). MCS recalculates it before every run using the discovered clock, record size, timing, finite acquisition length and buffer duration. Modern multi-DMA firmware targets up to 1 MiB per packet; legacy firmware retains its 16 KiB target. Packet exposure is capped at 2 ms (or one record for slower scans), with headroom for two 32-descriptor batches where possible. DMA byte/count limits still apply. At 100 MHz, a 1000 by 1000 intensity scan with one 0.5 microsecond bin per pixel selects 4000 bins per packet; DFD at 1 microsecond times 91 bins selects 21 histogram records. These are software sizing results, not physical throughput acceptance. The actual value appears beside Auto, for example **Auto (4000 bins)**, and in the log, acquisition status and recording metadata.

Positive values select a manual override; DFD counts histogram records per packet rather than normal time bins. Existing profiles retain their saved manual values. To enable automatic sizing in an existing profile, select **Auto** at the minimum of the field and save the profile. Auto reduces overhead from tiny packets; it does not guarantee that every acquisition rate is sustainable by the board and network.

New GUI settings start with 8-bit intensity and DFD counters to reduce transport bandwidth. Saved profiles retain their width selections. Firmware without selectable widths uses its fixed 32-bit configuration. Saturation is tracked across all finite frames of a preview session; when preview stops or acquisition ends, the GUI recommends 16 bits after 8-bit saturation, or 32 bits after 16-bit saturation. The width never changes mid-run, and saturated counts cannot be recovered.

During capture, one worker checks status at most once every five seconds, starting after the first five seconds; the GUI's separate idle-status polling is suppressed throughout acquisition and between preview frames. TCP reception and inactivity timeouts remain independent of HTTP. Final completion checks use a 500 ms interval.

A failed run that reached hardware configuration attempts Reset to zero outputs after reception stops, including when the START response was lost. It retains the original failure, partial data, reset acknowledgement or reset error in metadata. Pending output writes are cleared and laser requests are disabled so a later heartbeat cannot restore them. If an acquisition worker dies, the GUI replaces its worker pool and attempts Reset. Validation failures before configuration and an initially busy board do not take over another run. Normal user Stop retains its existing hold-outputs behavior. A failed reset is reported explicitly; a successful reset is not assumed when the board is unreachable.

## Preview and recording

In normal intensity Flare mode, X/Y/Z offset (center), range and extra offset send live register updates when connected, including during preview and recording. Preview pan/zoom uses the same path. Rapid edits are coalesced for 80 ms and sent from a background worker. The application writes complete `axis_start_offset_volts` and `axis_calibration_volts_per_step` arrays in signed DAC counts, then writes 1 to `command` (COMMIT). It does not stop/reset the run or change its pixel counts, timing, calibration, channel count or stream framing. Edits made while disconnected are retained for connection/startup.

Like FPGA-SPAD mode, the displayed scan area follows position/range requests immediately. During the mouse event, Flare remaps the cached image with a lightweight transform; it does not wait for the 80 ms write timer, network response, COMMIT or next data frame, or recalculate image levels/histograms. Queued old frames and delayed confirmations do not undo the latest displayed area. The hardware updates remain asynchronous, and server errors still appear in the log.

Wheel zoom and pan retain the mouse-selected view when live writes complete or new preview frames arrive. Like FPGA-SPAD mode, navigation uses the smaller visible span for both X/Y scan ranges, so rectangular window padding does not stretch a square scan or its pixels. Navigation updates the spatial controls together, avoiding intermediate position/range callbacks. The existing Ctrl navigation preference still determines whether a gesture also changes microscope coordinates. Direct spatial-control edits fit the requested area immediately; ordinary image updates keep the current view. The cached pixels are progressively replaced by incoming measurements. A scan edited in progress can contain samples from more than one physical area. Recording metadata retains the initial configuration and timestamped live register requests/readbacks independently of the displayed area; the protocol does not identify the exact bin at which the hardware applies COMMIT.

Use the normal Preview and Acquire buttons. Master supports finite raster scans with 25 or 49 detector channels, multiple time bins, repetitions and frames. Z position/range is staged through the third axis-array element after the REST configuration resets it; frames advance that axis when its step is nonzero. With zero Z step, frames repeat XY. Physical calibration and direction remain instrument acceptance tasks. Preview repeats finite acquisitions with fresh connections; there are gaps between runs. Each pixel is cleared when its first new time bin arrives, then accumulates that pixel's remaining bins. Other pixels retain their previous values across frame boundaries, repetitions and automatic preview restarts until refreshed. This includes intensity, RGBDFD and lifetime color images; an automatic restart restores all three image planes and their channel selection. Stopping or completing a run leaves the last image visible. Explicitly requesting a new Preview or Acquire clears the image before the new run starts. The fingerprint uses Cumulative visualization, and the trace shows recent bin rates. Sum or individual channel selection and the fingerprint mask affect the displayed image; all detector counts are retained in the recording.

Range and offsets use the existing microscope calibration in micrometres per volt. Flare converts these to signed DAC counts, using the board's nominal `code * 10 / 32768` voltage mapping. Exceeding configured voltage limits logs a warning. Invalid coordinates/calibration cannot be converted, and initial X/Y scan endpoints outside the physical signed 16-bit DAC range still block acquisition. Live register values are submitted for server validation. Flare's internal coordinates can advance faster than the DAC settles; a valid photon bin does not establish the settled physical position.

Snake/circular/Lissajous scans, external/slave/software triggers, batch acquisition, FCS acquisition, ADC and TTM remain unavailable in this integration. The normal L1-L4 checkboxes control Flare's corresponding enable registers and may be selected before starting. Unsupported acquisition workflows remain separate from raw register access, where the server evaluates every request.

Synthetic detector events are optional and default off. Enabling them does not disconnect physical detector inputs or suppress physical outputs.

**Stop** cancels the active Flare run and holds its last output. **Reset** also commands DAC zero and is available in the Flare panel when no local run is active. Transmission failure can leave hardware acquiring/draining: the panel reports hardware state, saves the partial result and leaves Stop/Reset as separate actions. Commands are not automatically retried after ambiguous HTTP errors. Check status before recovery.

Acquisition, device requests and RAW conversion run in one persistent spawned device service with local worker threads and native command/result/log streams; the Flare backend does not use `QThread`. Qt polls for results and renders the latest preview snapshot from a latest-snapshot SharedStream, so outdated display updates cannot accumulate. GUI-owned request records carry live control values and cancellation; the device service owns application observations and local register-write ordering. Status polling uses an independent HTTP session inside the acquisition worker and cannot block decoding. A full data queue briefly applies TCP backpressure, bounded by the configured stream timeout, before reporting an incomplete capture.

Acquisition failures appear in the status bar and Flare log. After two preview or acquisition starts fail because Flare is busy within 30 seconds, a dialog offers **Reset** or **Cancel**. For this initially busy case, Reset is sent only after acceptance; wait for the reset-completed message, then start Preview or Acquisition again. An accepted reset waits for any ongoing control request. The panel retains the latest 1000 log lines; the session log file retains the complete diagnostics.

## Register debugging and logs

Select a register row or enter its canonical name, `REG_` name or displayed numeric address. Known numeric addresses are resolved against the discovered catalog. Use **Read**, **Write**, or **Read all**. Enter JSON values: arrays normally require a complete array, such as `[-10, 0, 10]`, and scalar values normally require integers. The client sends the value to the server and reads back after an accepted write.

The debug field sends writes regardless of the advertised `write_policy`, local acquisition state or whether a named register appears in the catalog. The server validates register existence, access, type/range and busy state. Its HTTP status, errno and message appear in the Flare log. Firmware 1.0.4 advertises all implemented writable registers as `live`; older servers can reject writes with HTTP 409 or 403. Errors are reported without retrying or silently stopping/resetting the device. Read all is sequential rather than an atomic snapshot.

Read, Write and Read all run in independent background workers and reuse connection discovery. A slow register request does not block Qt rendering/input, independent reads or acquisition data reception. Conflicting register writes and configuration/start/stop operations are ordered in their background workers; reads do not take that lock. The table updates returned values without rebuilding unchanged cells.

Raw writes retain their hardware semantics. Geometry, dwell, masks and axis arrays are staged; writing 1 to `command` commits them. Staging alone does not alter the active scan. Raw channel/packet writes and raw lifecycle commands do not update the application's expected geometry, receive buffers or recording metadata and can invalidate a capture. Use the normal acquisition controls and Stop/Reset for managed runs.

Reference alignment registers are discovered from the service, including `excitation_reference_capabilities` at `0x8120`. Firmware 1.6.0 adds bit 3 for the half-height estimator; internal reference capabilities are 13 (previously 5). The service reports `excitation_phase_registration` as `integer_reference_half_height_v2` when that bit is set, otherwise `integer_reference_aperture_v1`. These are metadata identifiers. Register addresses and DFD2 framing are unchanged. Reconnect after updating the firmware/service to refresh the register catalog.

`excitation_phase_offset_bins` at `0x8110` reports the integer offset already applied to payload bins. `excitation_reference_span` at `0x811c` reports the thresholded first-to-last aperture span with the new estimator. MCS preserves the service's estimator, offset, span, epoch and correction flag in JSON, preview metadata and HDF5 root/dataset and reader metadata attributes, including after RAW conversion. An unavailable fractional residual stays null in JSON and is omitted from HDF5 scalar attributes; its validity flag is retained.

For normal intensity scans, stream dimensions, channel mode and dummy generation are staged afresh for each run. Current detector enable masks and hold-off settings are reapplied after configuration resets them. The latest requested axis arrays and L1-L4 states are then reapplied and the axes committed before starting. GUI writes and configuration share a lock in their background workers; the GUI thread stays responsive. Saved metadata includes initial register readback and live register events.

### Laser registers

Use the normal L1-L4 checkboxes for Flare enable requests, or the register browser for direct control and clock programming. Checkbox values are sent as integer 0/1. Requests are attempted without a firmware/catalog veto; older servers report unsupported or busy controls through the normal error path. The same sequence selectors configure Flare through its REST service; see the DFD profile below.

| Address | Register | Meaning |
| --- | --- | --- |
| `0x0450` | `laser_1_enable` | 0 off, 1 enable; PMOD1 P0 / J2 pin 1 |
| `0x0454` / `0x0458` / `0x045c` | `laser_2_enable` / `laser_3_enable` / `laser_4_enable` | Independent internal requests; no external connections |
| `0x8070` | `master_laser_clk_multiplier` | Staged integer multiplier M |
| `0x8074` | `master_laser_clk_divider` | Staged integer divider D, 2..128 |
| `0x8078` | `master_laser_clk_apply` | Write 1 to apply M/D; reads back 0 |
| `0x807c` | `master_laser_clk_status` | Read-only bits: 0 ready, 1 busy, 2 fault |
| `0x8080` / `0x8084` | `master_laser_clk_active_multiplier` / `master_laser_clk_active_divider` | Submitted M/D; valid when ready |

At the current 100 MHz fabric clock, frequency is `100 MHz * M / D`, with M restricted to 8..12. Reset defaults are M=10, D=25 (40 MHz), with all lasers disabled. For 20 MHz, stage M=10 and D=50, write 1 to APPLY, then poll status until ready. APPLY pauses laser gates while the MMCM reprograms and relocks. On firmware 1.0.4, enable requests and clock staging are writable during scanning/draining; the driver serializes APPLY against an ongoing clock operation. Older firmware permits disabling during a stream but can return HTTP 409 when enabling or changing the clock.

Enable requests act immediately, without COMMIT. Start, stop and normal completion leave them unchanged. Reset, including the reset performed by `PUT /configuration` before every finite scan, disables lasers and restores 40 MHz. The application reapplies the latest checkbox requests after configuration, including between finite preview scans. A direct browser write does not change the checkbox state. Clock programming remains a register-browser operation and is not restored automatically after reset; the DFD profile configures sequencing as described below.

The bounded log shows client requests, returned errors and acquisition transitions, with clear/copy/export controls. It does not read the board's system journal. Device status is polled independently of rendering; network reception and disk writes run outside the GUI thread.

## DFD and laser sequencing

Use the existing **DFD** checkbox, laser sequence selectors, L1-L4 enables, reference checkbox and lifetime display controls for either FPGA-SPAD or Flare. Switching back to FPGA-SPAD restores its phase-bin and clock-multiplier settings. Flare currently fixes the profile to **40 MHz, 91 phase bins and six excitation slots**; the multiplier and phase-bin fields show these effective values.

Sequence selectors 1-6 map 0 to off and 1-4 to L1-L4. Slots 7-12 must be zero for this firmware. The six masks are sent in configuration and packed with slot 1 in the most significant nibble for direct `laser_excitation_sequence` register updates (`0x80c4`). L1-L4 remain independent enable gates. The current firmware selects the sequenced waveform in DFD mode; normal intensity mode retains its manual laser clock. Raw register requests still go to the server for validation.

DFD uses pixel-end timing: pixel integration is `dwell * bins_per_pixel / sys_hz`. These scan timing fields determine exposure, while the 91 histogram bins divide the 25 ns laser cycle. MCS supports negotiated DFD1 and DFD2 layouts. In DFD2 (firmware 1.4.0), zero-based channel 25 is **Extra (unconnected)** and channel 26 is **Laser reference** for 25 physical detectors; in 49-detector mode these indices are 49 and 50. Legacy DFD1 has only the reference at index 25/49. Select the numeric index in the preview channel selector; its tooltip and selection label show the role. Enable the reference checkbox to collect reference counts; disabling it leaves the reference slot present with zeros. The production extra input is unconnected and normally zero, but any injected counts are retained. Extra/reference selections bypass the fingerprint mask. Sum, the fingerprint and ordinary detector/lifetime sums include only physical detectors. Selecting a single extra/reference channel displays that channel's intensity and phase histogram. The existing RGBDFD, lifetime/quality images, histogram peak alignment, time axis and decay-fit controls are available. Histogram rates use the exposure per phase bin. Both backends share the lifetime estimator and histogram rendering. Firmware reference correction is already applied to payload bins and is not applied again by MCS.

The current REST DFD configuration supports XY scanning with Z range and offsets at zero; frames repeat XY. DFD geometry, masks, hold-off, sequence, reference and laser enables are submitted together before START. START checks the accepted configuration against hardware, so live writes wait until configure/start completes. During DFD preview, XY range and position remain editable, including through preview navigation; changes send the axis arrays and COMMIT to Flare while preview runs and are also retained in the next finite frame configuration. Snapshot geometry follows the accepted live writes. Recording geometry stays fixed until acquisition/draining finishes. Z range and offsets remain locked because the DFD REST configuration requires zero. Normal intensity scans retain live position/range and laser controls. The register browser remains asynchronous and server-authoritative in either mode.

**Reference decimation (Flare)** in **Config / FPGA / Kria Flare** controls reference histogram counting on firmware advertising capability bit 10 (firmware 1.5.0). Set it before enabling DFD. Switching DFD on, or selecting Flare with DFD already enabled, immediately submits a background write to `dfd_reference_histogram_decimation_factor` and verifies readback. Unsupported firmware is discovered before accessing this register. This request shares the configure/START lock, so it cannot modify registers between accepted configuration and START. Each managed acquisition also explicitly includes the desired factor in configuration after any reset. The profile saves an integer factor from 1 to 65535; the GUI default is 101. Factor 1 retains every eligible reference edge; N retains the first edge and then every Nth edge. Default 101 preserves phase coverage for the current clock profile. Calibration, readiness and fault monitoring always remain full-rate; detector and extra counts are unaffected. The prescaler continues across pixels and resets at acquisition START. Longer pixel exposures can still saturate U16 counts and may require a larger factor.

The factor remains editable during preview and recording. An edit changes the next run's configuration, without writing the active acquisition's factor; the label distinguishes active and requested values and states when the change applies. Each finite preview run uses the latest request. On firmware without capability bit 10, the field is disabled, no unsupported configuration field/register is sent, and metadata identifies legacy reference counting at factor 1 with its original detector-holdoff behavior. The saved requested factor is retained for supporting firmware. Reference images, traces, histograms and HDF5/RAW conversion retain the measured decimated counts and rates without multiplying by N. Accepted configuration, JSON and HDF5 root/dataset attributes save `dfd_reference_histogram_decimation_factor`, `excitation_calibration_decimation_factor` (1), and `reference_histogram_counting`. DFD2 indices and byte framing are unchanged.

DFD reception validates the negotiated DFD1/DFD2 layout, channel roles, full 32-bit run ID, record ordinal/coordinates, flags, padding, tail and exact length across arbitrary TCP fragmentation. DFD2 has a different magic and channel count despite unchanged record byte sizes; layout selection never uses byte length alone. A partial pixel or nonzero `dfd_fault_flags` prevents a successful completion. No automatic switch to intensity decoding occurs on an invalid DFD stream.

## Preview scaling and intensity traces

Enabling DFD selects **Sum**. Lifetime, quality and RGBDFD selections show a red border and an explanatory tooltip when DFD is off, for both Flare and FPGA-SPAD.

In DFD lifetime views, **DFD source** selects **Sum** or an individual detector channel without changing the lifetime rendering mode. Sum uses the enabled detector channels in the fingerprint mask; a single channel uses that detector directly. The selection also applies to scalar lifetime/quality and RGBDFD views and their DFD/intensity traces. Reference and auxiliary channels are excluded from this selector. Changing source clears the accumulated preview and trace so different sources are not mixed; recorded channel data is unchanged. The source is saved with the configuration and works on both Flare and FPGA-SPAD. Gamma sits beside the projection selector and stays available in regular image modes.

The Trace **Conf.** form uses compact label/value rows; its channel description no longer widens the whole right dock column when the Trace tab is selected. Both side columns remain resizable and start with compact widths. The live Preview has no surrounding workspace scroll area, so its image, colorbar and controls fit together. Dense configuration, analysis and advanced dock pages scroll within their own pages when necessary, without imposing their minimum widths on Preview. Micro-image controls sit below the image so they remain accessible in the narrower right column.

The lifetime controls below the plot have three tabs: **Hue**, **Brightness & saturation**, and **Histogram & correction**. In lifetime color previews, **Autoscale V/L** scales brightness using the selected percentiles (default 1–99%). The small **From 0** checkbox beside it pins the lower brightness limit to zero while retaining the upper percentile; it is disabled when Autoscale V/L is off and its setting is saved with the configuration. **Autoscale S/C** does the same for saturation/quality; uncheck **Full S/C = 1** to use it. Disable either auto option to adjust that histogram range manually. Invalid pixels are excluded from autoscaling. These controls apply to HSV, HSL and HCL on both backends; scaling, equalization, analysis interval, hue shift, V gamma and wrap settings are saved in the configuration.

**Color range** (previously Hue vis. [0..1]) selects the start and end colors of the lifetime ramp. With **Wrap H** enabled, **Repeat range** cycles that selected ramp for lifetime values outside the H histogram interval; 0.2 to 0.6 keeps every repeated cycle within those colors. **Across 0/1** instead follows the circular arc between endpoints, for example 0.8 → 1/0 → 0.2. With Wrap H disabled, values outside the H histogram range are clipped to endpoint colors. Both the image and colorbar use the selected range.

**Hue shift** rotates the displayed colors modulo 360 degrees, independently of lifetime correction. Its slider and numeric field stay synchronized; negative angles and 360 degrees wrap automatically. **Gamma** remains visible below the plot for regular intensity, analog, scalar lifetime/quality and RGB images on both backends, including the circular preview. It uses `output = input^(1/gamma)` after the display levels: monochrome images apply it before the selected color gradient, and RGB images apply it to the displayed color channels while preserving alpha. Histogram units, pixel values and recordings are unchanged. Gamma 1 is neutral; values above 1 brighten shadows and values below 1 darken them. In lifetime HSV the same control is labeled **Gamma V (HSV)** and changes V after autoscaling and optional equalization. It remains disabled in lifetime HSL/HCL. Hue shift and gamma update the display immediately without refitting histograms.

**Equalize H** expands densely populated lifetime values across the color ramp using a cumulative histogram lookup table. **Equalize V/L** expands brightness contrast in the same way. Each equalization table is calculated once when its checkbox is enabled, then held fixed. Use the small refresh button beside that checkbox to recalculate from the current image; H and V/L refresh independently. Unchecking and checking again also requests a fresh calculation. Both are optional and affect visualization only; histogram axes retain their original lifetime/count units, the colorbar reflects the nonlinear mapping, and recorded data is unchanged. Constant or empty distributions retain linear scaling.

After H equalization, the colorbar retains a smooth, regular color gradient. Five evenly spaced tick marks show lifetime values from the inverse equalization mapping, in nanoseconds; the numeric spacing changes with the fitted distribution. Refreshing equalization updates this scale while keeping the gradient regular. Hovering over a valid image pixel displays a short line and its corrected lifetime on the colorbar. The line follows the same equalization and wrapping as the image, including after pan/zoom or projection changes, and disappears over invalid pixels or when the pointer leaves the image. Hovering does not trigger analysis or refit equalization.

**Histogram update** sets the analysis interval (default one second). Histograms and percentiles are updated on a background worker using at most 65,536 spatially sampled valid pixels. Equalization runs on that worker only when enabled or explicitly refreshed; the automatic interval does not refit it. Images continue rendering with the most recent completed analysis; they never wait for it. Changing analysis settings invalidates outdated results. For very sparse or small features, sampling can differ from the full-image histogram.

Flare intensity traces use the configured trace bin size and maximum history length. Counts are integrated across packets into complete bins and divided by their actual exposure; DFD 1.9 uses the recorded window durations. Each DFD record already sums all 91 phase bins. DFD trace bins integrate a fixed integer number of complete records, independent of TCP packet boundaries or floating-point timing roundoff. The bin-size control rounds upward to a multiple of the DFD phase-bin count and of the scan time bins per pixel/point, while retaining the minimum above one DFD block. With the usual 91 scan bins at 2 microseconds, its step is 0.182 ms, its minimum is 0.364 ms, and a requested 10 ms becomes 10.01 ms (55 complete records). If scan bins per pixel are changed, both granularities are respected. A trailing incomplete bin waits for more data. Changing the bin size or selected channels starts a fresh trace; at most 100,000 completed points are retained.

Flare preview repeats finite z-stack acquisitions within one preview session. Trace history, elapsed exposure and unfinished trace bins continue across these automatic restarts; the preview session ID and start time also remain stable. Stop followed by Preview starts a fresh session. Manual trace Reset, channel changes and bin-size changes still clear the trace. Trace time measures acquired exposure, excluding the restart gaps. Acquisition itself still pauses between stacks for stream completion, a 100 ms restart timer and configuration/START; preserving preview state does not remove these gaps. Recorded repetitions are configured together in one acquisition.

DFD preview updates run at up to five frames per second. Full-resolution snapshot copying/transfer is capped at approximately 32 MiB/s: a 200 by 200 DFD preview retains the five-frame rate, while 500 by 500 uses approximately 2.4 frames per second. Every incoming record is still decoded, accumulated and saved; only display refresh cadence changes. Each snapshot performs one image conversion; the colorbar raster is reused until the color settings change. Preview delivery uses a separate publisher with one pending snapshot, replacing obsolete display frames while the decoder continues consuming acquisition data. Display settings are fetched together at most ten times per second rather than through separate IPC requests for every incoming batch. Final preview delivery is flushed before reporting completion; preview delivery errors are logged separately from acquisition failures.

DFD3 validation caches the immutable record layout and checks all padding words with native strided iteration, avoiding Python loops over every phase bin. Header, identity, geometry, exposure, padding, tail and completion checks remain enabled. The receiver requests a 4 MiB TCP receive buffer and logs the effective OS value. Throughput diagnostics report received/decoded bytes, host queue backlog, processing capacity and the required stream rate once per second and at completion/failure. A growing host backlog identifies a processing bottleneck; firmware queue exhaustion with little host backlog points to the transport/sender path instead. Repeated switches between lifetime and ordinary histograms remove the previous widgets before attaching the next layout.

## Files and offline conversion

A normal recording creates `name.h5`, `name.flare.raw` and `name.flare.json`. RAW-only mode creates the raw file and JSON sidecar. Existing files are not overwritten. Interrupted/failed recordings retain a partial result with error/status information. Partial HDF5 files retain the nominal dataset shape; the usable prefix is limited by both `validated_bins` and `stored_bins`. Check `complete` before interpreting unwritten positions as measured zeros.

For normal intensity scans, raw bytes preserve the original FLR4 stream: little-endian records of 120 bytes for 25 channels or 216 bytes for 49 channels. Counts are U32, not the NI packed FIFO encoding. Validation checks geometry/order modulo the header's eight-bit fields, run ID, markers, padding and exact length; these structural checks are not a payload checksum.

For normal intensity scans, the HDF5 format identifier is `brighteyes-flare-1`. Dataset `data` has shape `(repetition, frame, line, pixel, timebin, channel)` and U32 values. Root attributes contain completion state and JSON Flare metadata. Groups `configurationFlare`, `configurationGUI` and `raw/metadata` expose scan settings and common analysis metadata; `brighteyes_mcs_reader.load()` is tested for U32 values and effective timing. The JSON sidecar records accepted configuration, firmware, mode, detector registers, stream UUID/run ID, timing, buffer settings, received bytes, final status, timezone-aware times and completion/error state. `live_register_updates` records GUI and browser write values, request/finish times, readbacks and server errors during the run. Existing NI/PI files and the NI HDF5 0.0.1 schema keep their formats.

DFD recording writes contiguous pixel batches split at row boundaries, using HDF5 chunks that retain each pixel's full histogram and channel set. This avoids per-pixel writes and automatic multidimensional chunks that can make multi-frame recording fall behind the incoming stream.

DFD files retain the MCS container identifier `brighteyes-flare-dfd-1`; the separate `stream_format` attribute identifies DFD1 or DFD2. Both raw layouts use 5144/9512-byte records for 25/49 physical channels, with U16 counts. HDF5 `data` has shape `(repetition, frame, line, pixel, 91, stream_channels)`: DFD1 retains 26/50 meaningful channels and DFD2 retains 27/51, including extra and reference but excluding padding. Root/dataset attributes expose the channel indices, roles and padding layout; JSON metadata preserves the accepted layout and reference alignment provenance. The MCS six-dimensional container differs from the upstream capture tool's HDF5 container. Metadata also records the 40 MHz laser frequency, phase-bin width and pixel exposure. For incomplete DFD files inspect `validated_records`, `stored_records`, `partial_records` in metadata and `complete`; a structurally valid partial final pixel is retained but does not establish completion.

The existing RAW conversion action accepts a `.flare.json` sidecar and converts in a background worker. The Python entry point is also available:

```python
from brighteyes_mcs.storage.raw import convert_raw_acquisition

convert_raw_acquisition("scan.flare.json", "scan_converted.h5")
```

Flare conversion uses its own decoder and never routes the file through the NI decoder. It preserves the native U32 intensity or U16 DFD counts, reference channel and incomplete status. A capture without the required configuration/run identity cannot be reconstructed from raw bytes alone. Analysis tools should inspect the Flare format identifier and native count type; `h5py` can read the dataset directly.

## Validation and remaining acceptance

The [integration checklist](flare-integration-plan.md) records resumable work and release gates. Automated checks cover existing detector contracts with Flare construction forbidden, binary fragmentation/corruption, HTTP errors, ambiguous starts, Qt defaults/isolation, U32 intensity and U16 DFD recording/raw conversion, six-slot mapping, reference exclusion/preservation and lifetime GUI integration. DFD checks use independent binary fixtures and mocked service streams; connected-hardware DFD/sequencer acceptance is still pending.

Live checks on 2026-10-20 read firmware/status and all 53 advertised registers on `mmskria3:8081`, wrote/read/restored scratch, and completed zero-motion synthetic captures through GUI port 9000. Initial 12-bin captures received 1440/2592 bytes; final 257-bin captures received 30840/55512 bytes for 25/49 channels respectively. The final runs also checked coordinate wrapping, a short final DMA packet and concurrent scratch writes/readback plus reading all 53 registers during scanning. Raw framing, local HDF5 writing and final device completion passed. Scratch was restored to 0 and the board was reset/idle with no DMA/PL errors afterward. Local evidence is under the ignored `build/flare-live-checks/` directory.

These checks do not complete physical microscope calibration, known-pulse detector characterization, sustained throughput/endurance or attached NI/PI instrument regression acceptance. Those tasks remain unchecked before release.
