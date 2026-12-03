# Independent scan and detector selection

Give BrightEyes-MCS separate **Scan controller** and **Detector / data source**
selectors. Link them by default so existing users can keep choosing a detector
the way they do today. Unlink them to select a different scan controller.

The implementation provides linked selectors, Flare scan-only with optional
timing outputs, and finite capture from an independently started source using
Flare intensity, NI Slave Pixel, or PI intensity and timestamp microimages.
The first managed paths use Flare to scan after PI intensity, PI timestamp
microimages, or NI Slave Pixel is armed. NI scan with Flare detection and
separate Flare endpoints remain open. Wired instrument qualification is
pending for the new managed paths.

For a mixed-device run, the user physically wires the scanner's timing
outputs to the detector's inputs. Wire the signals the selected detector
mode uses. NI Slave Pixel takes pixel timing, Flare accepts pixel/line/frame
timing, and PI SPAD23R uses the signals required by its selected mode.
NI and Flare can each scan or detect. PI SPAD23R serves as a detector, and an
independently controlled scanner can provide timing to any of the detector
paths once qualified. The selectors configure device roles and timing. The
user supplies the cabling.

## Selector behavior

- **Scan controller** offers **NI FPGA**, **Kria Flare**, and **External
  scanner**. **Detector / data
  source** keeps the existing NI SPAD, Flare, PI SPAD23R intensity, PI SPAD23R
  timestamp microimage, and Disable choices.
- With **Link scan to detector** enabled, the scan selector shows the default
  controller for that detector. NI SPAD, PI SPAD23R in either mode, and Disable
  select NI. Flare selects Flare. Changing the detector updates the controller
  in the same operation.
- Unlinking keeps the current pair and makes both selectors editable. Relinking
  keeps the detector choice and restores its default controller. This lets a
  user keep PI selected while changing which FPGA scans.
- **NI scanner + NI SPAD** uses one NI board, one session and the existing
  combined acquisition, whether the selectors are linked or unlinked.
  Preserve the existing optional second NI settings for legacy workflows.
  For **Flare + Flare**, keep the single-board default and validate distinct
  Flare hosts if adding the separately wired two-board route.
- **External scanner** means its own operator or controller starts and stops
  the scan. Use it for an independent device or an NI/Flare scanner controlled
  outside this MCS run. MCS configures and arms the selected detector and
  displays when the external scan may start.
- Show the effective pair and its readiness. An unsupported pair can be saved
  as a setup, with an explanation and Preview/Acquire disabled. Apply the same
  validation to starts from the GUI, batch runner, and remote API. Lock routing
  during preparation, acquisition, and cleanup.

## Pairings and release gates

MCS can run Flare scan-only and arm each detector from the **External
scanner** route. The managed Flare scanner waits for detector readiness
before START, and waits for both scan completion and detector completion
before reporting success. On Stop, the Flare scanner stops before MCS
closes the capture. The existing NI/NI route uses a single board.

| Managed pairing | Implementation and remaining checks |
| --- | --- |
| Flare → PI intensity | Software starts Flare after PI is armed. Enable the external frame clock and the Flare frame output. For external dwell also enable the pixel output. A fixed PI dwell must match the Flare pixel dwell. Qualify the edge and pulse widths. |
| Flare → PI timestamp microimages | Software uses the same managed start and stop and requires all three timing outputs. Qualify the marker sequence and final dwell on the wired setup. |
| Flare → NI SPAD | Software starts Flare after FIFO readiness and the NI Slave Pixel readback and arm. Enable the Flare pixel output and confirm NI detector motion outputs are disconnected. Qualify pulse spacing, polarity and the final data record. |
| NI → Flare | Run NI for motion and tags with its photon FIFOs off. Have Flare accept its external-only configuration and arm its receive stream before starting NI. Verify opening and final closing edges on the wired setup. |
| Two separate Flare boards | Add independent scanner and detector endpoints and reuse the Flare scan-only and external receive paths. Reject selecting the same physical device for the separate-board route. |

Until a managed path is ready, an independently operated scanner can be
wired to the detector and run with **External scanner** selected in MCS.
Start it after MCS reports the detector armed. In that mode the independent
controller owns scanner Stop.

| Scan controller | NI SPAD | Kria Flare | PI SPAD23R intensity | PI SPAD23R timestamp microimages | Disable |
| --- | --- | --- | --- | --- | --- |
| NI FPGA | Existing combined run on one NI board. | Add NI scan-only with tags and Flare external timing. | Existing NI tags and PI intensity receiver. | Existing NI tags and PI timestamp receiver. | Existing NI scan-only run. |
| Kria Flare | Managed finite intensity with NI Slave Pixel. Wired validation pending. | Existing combined run. Add separate Flare detector in external timing. | Managed finite PI intensity. Wired validation pending. | Managed finite PI timestamp microimages. Wired validation pending. | Implemented scan-only with optional timing outputs. |
| External scanner | NI Slave Pixel capture with readback before arming. Wired validation pending. | Manual external intensity. Qualify external DFD separately. | PI receiver without an NI session. Wired validation pending. | PI timestamp receiver without an NI session. Start within the displayed allowance. Wired validation pending. | MCS reports that there is no capture to start. |

The matrix covers the hardware roles. A pair's available options depend on
the receiver and verified waveform. Qualify finite raster intensity first,
then qualify DFD, multiple time bins, snake/circular scans, live motion,
continuous preview and other triggers separately where applicable. Keep
current same-device and NI/PI options available during the rollout.

## NI SPAD detector using Slave Pixel

Use the existing NI **Slave → Pixel** mode for an NI detector driven
by Flare or an independent source. The combined NI/NI route uses its existing
internal timing. MCS already writes
`slave_mode_enable` and `slave_mode_external_source_selector` through
[ScanParameters](../brighteyes_mcs/acquisition/settings.py). The current
[NI selector](../brighteyes_mcs/ui/qt/main_window_design.py) maps **Pixel** to
index 2. Use a named source value in the detector setup and the existing bitfile
register aliases on older NI firmware. Confirm support and read back the
requested mode on the connected detector.

- Use the scanner's pixel output as the NI pixel trigger. Set the NI
  detector's dimensions from the shared finite raster plan and verify how
  the bitfile advances lines, frames and repetitions from pixel triggers.
  Leave line/frame inputs out of the initial NI Pixel configuration unless
  the specific bitfile requires them.
- For the independent scanner route, physically disconnect the NI detector's
  motion outputs and check the confirmation under **Config / FPGA**. Enable
  **Slave → Pixel** and use finite raster intensity with the digital FIFO only.
  Leave the NI detector lasers disabled. Wait for **NI SPAD armed** before
  starting the external source.
- Establish the input pin, accepted edge, minimum pulse width, timing of the
  first count window, and how the last window completes. Measure the trigger
  count and spacing needed to obtain the expected FIFO records. Flare
  receiver's final closing-edge rule belongs to that receiver's timing
  profile. Verify the NI rule independently.
- Open the NI detector's session and use its existing photon FIFO, decoding,
  preview and HDF5/RAW paths. Arm the FIFO workers and confirm waiting for
  pixel timing before starting the scanner. On the detector session apply
  only its geometry, timing and detector settings, and keep scanner motion
  isolated from that board. Verify inactive or physically isolated scanner
  outputs on the installed setup. Slave Pixel selects timing and alone does
  not establish motion isolation.
- Validate the detector exposure window against the scanner dwell, including
  the shortest supported period, flyback, first/last pixel and line/frame
  transitions. Report missing/extra pixel triggers or FIFO data as incomplete
  and retain partial output. Use the existing NI schema for the acquired
  counts and add timing source and device identity for mixed runs.

## PI SPAD23R detector timing

Reuse the PI intensity and timestamp receiver paths and their readiness
signals from the [PI acquisition guide](pispad23-timetagging.md). Extract the
PI preparation, arm and drain operations from the NI start path so Flare or an
independent scanner can use them with the same geometry and writer.

- **Intensity** uses the configured pixel dwell or external dwell timing,
  plus the external frame clock when selected. Validate the received channel
  planes against the configured frame dimensions and count.
- **Timestamp microimages** uses the qualified pixel/line/frame marker
  sequence for the PI receiver. Verify opening and closing dwells including
  zero-photon pixels, line transitions and the final dwell. Preserve the
  microimage validity flags and optional TDC RAW/HDF5 recording. Complete
  after the receiver and writer drain.
- Independent timestamp capture adds ten seconds to the existing finite
  measurement budget for starting the scanner after the ready indication.
- Keep the working NI tag configuration. For Flare, translate the PI timing
  profile to explicit output enables, start/end edges, widths and polarities.
  For an independent source, require an equivalent measured waveform and
  supply the receiver's expected geometry before arming.

## Flare 1.11.0 sync contract

Flare commit `4a15a383085bbc1841cf4a4f978fddaff24ba875` (1 December 2026)
adds runtime pixel, line and frame sync I/O on PMOD1 P1/P2/P3 (J2 pins 3/5/7).
The source contract is SYNC_IO.md in Flare's docs directory.
Flare's SYNC_IO_STATUS.md records a live load on `mmskria3`, hardware capture and
configuration/reset regressions, and FPGA simulation of the external pin-to-stream
path. Physical pulse-source and oscilloscope checks remain open. Discover the
running firmware at connection time because the live load preserved the boot
configuration.

| Flare role | REST configuration |
| --- | --- |
| Linked scan and detect | Keep existing internal timing and stream modes. Firmware defaults are `scan_enable=1`, `sync_external_enable=0`, `sync_output_enable=0`. |
| Scan only | Use `acquisition_mode="multi"` with DMA1 and DMA2 disabled. Keep internal timing and enable only the outputs required by the receiving detector. Configure start/end selection, polarity and positive pulse widths in PL cycles. Keep the final pulse intact through scan completion. |
| Detector only | Set `scan_enable=0`, `sync_external_enable=1`, `sync_output_enable=0`. Use PL_SCAN, raster geometry and one bin per pixel. Start with the existing intensity stream; qualify external DFD separately. |

Use the advertised `sync_io_supported` capability with multi-DMA ABI 3 and
verify that the catalog and read-only `sync_capabilities` identity (`SYN1`)
match. Pass sync settings via normal REST configuration while idle and
verify the accepted settings before START. Keep the existing request shape
for older firmware and for runs using the default internal configuration.
Keep internal-plus-external OR timing out of the mixed routes because edges
arriving on different PL clocks each advance the logical scan.

## Flare integration order

1. **Reuse capability and configuration support.** Use the existing
   [sync settings](../brighteyes_mcs/acquisition/detectors/flare/sync.py) and
   [multi-DMA validation](../brighteyes_mcs/acquisition/detectors/flare/v19.py).
   Test older firmware, missing or mismatched capabilities, accepted sync
   fields, stopped-only writes, safe role transitions and reset defaults.
   Verify physical pin direction and compatible signal levels before
   enabling any outputs.
2. **Reuse Flare scan-only.** Use the [zero-stream runner](../brighteyes_mcs/acquisition/flare_scan.py)
   for Flare as the scanner in mixed runs. Wait for the accepted run ID to
   finish, keep its final timing pulse intact, and release the output pins
   before changing roles. Pair this runner with the NI Slave Pixel, Flare or
   PI receiver after arming that receiver. Derive the output settings from
   the detector's qualified timing profile.
3. **Reuse externally timed Flare intensity.** Use the existing
   [Flare detector path](../brighteyes_mcs/acquisition/flare.py) for all three
   scanner types. Expose a run-specific ready signal to the coordinator. For
   NI, configure scan and tag
   outputs without NI photon FIFOs. Prepare the Flare listener and destination,
   issue Flare START, then verify the accepted external-only run and stream
   readiness before starting NI. Require an initial rising pixel edge to open
   the first bin and a rising edge to close each bin, including the final one.
   Confirm the actual NI waveform for a one-pixel scan and for line, frame and
   repetition transitions. Verify high and low levels each span at least
   two Flare PL cycles. Check tag exclusions, polarity and marker alignment.
   A line/frame marker may affect the next closing edge or confirm an immediately
   preceding rollover. Validate both the NI waveform and decoded geometry.
   Flare counts throughout the interval between edges, including any flyback.
   Restrict the first release to qualified finite raster timing and waits.
   Keep the pair disabled if the installed NI bitfile cannot supply the closing
   edge or if the timing would assign flyback photons to an active pixel.
   Apply these same edge-count and dwell checks to Flare outputs driving a
   second Flare board. Qualify how its start/end tags supply both opening and
   final closing edges. If the selected hardware settings cannot generate
   both, record the required firmware or timing source change before enabling
   that profile.
   For an independent scanner, let the operator enter the expected finite
   geometry and nominal dwell and show **Armed, waiting for external timing**
   once Flare is ready. The operator or external controller starts the scan.
   Complete the capture after Flare receives the expected closing edge and
   its stream and writer finish. MCS Stop cancels Flare capture. Stop the
   external scanner separately unless it has an explicit supported control
   interface. Apply the same electrical, marker, flyback and edge-count checks
   to each external scanner setup.
4. **Preserve output and qualify failure handling.** Reuse FLR4/FLR5 count
   decoding and existing HDF5/RAW layout. Record both devices and sync settings
   for mixed runs. Label intensity dwell and derived rates as nominal when
   using external timing, since the intensity records do not carry measured
   dwell. Before enabling external DFD, adapt the current decoder's fixed-tick
   check for measured window ticks while retaining coordinate, order and
   completeness checks. Test no first edge, missing final edge, early/extra
   markers, overflow, ambiguous START, Stop while waiting, writer failure and
   restart. Use bounded arm, first-edge and inactivity waits. Preserve partial
   data and cancel both sides as needed. Run existing content comparisons and
   measure known counts and boundaries on the wired instrument before enabling
   each route.

The [Flare integration plan](flare-integration-plan.md#phase-g-flare-slave-mode)
tracks NI/Flare acceptance. Flare-to-NI uses the NI Slave Pixel path above
with a qualified Flare pixel output waveform.

## Implementation sequence

1. **Capture the baseline and verify the hardware contracts.** Record representative
   existing NI SPAD, both PI modes, Flare intensity/DFD and Disable runs. Capture
   command order, effective geometry and dwell, preview/trace, and HDF5/RAW
   output. For each mixed pair, identify the installed bitfile or firmware/API
   version and confirm how to arm the detector, start the scan and observe
   completion. Document the required start, pixel, line, frame and bin signals
   for that mode, including pin routing, electrical levels, polarity, pulse
   widths, clock rates, waits and final dwell closure. Record which device owns
   motion, laser outputs and timing. Require a defined, verifiable way to keep
   motion outputs inactive on the detector-only device.

2. **Extend the typed routing model and linked selectors.** Extend
   [ScanRouting](../brighteyes_mcs/acquisition/scan_routing.py) and the existing
   selectors with independent endpoints, device identities and timing profiles.
   Resolve one effective scan controller and detector from the saved preferences. Keep scan
   timing, geometry and calibration with the scanner, and channel count,
   acquisition mode and output format with the detector. Route legacy profiles
   through the existing [configuration adapter](../brighteyes_mcs/storage/legacy_config.py).
   Profiles without routing fields use the linked defaults. An old Flare
   Master profile maps to linked Flare/Flare. An old Flare Slave profile maps
   to unlinked NI/Flare and retains its disabled acquisition status until the
   capabilities qualify. Translate the old Master/Slave field on load so the
   new selectors become the single source of routing. Persist the link state
   and effective selection. Apply a profile as one selection change.

3. **Separate control from acquisition lifecycle.** Use the existing NI manager,
   Flare service and detector workers behind a coordinator outside MainWindow.
   Keep their existing combined run paths when both roles use the same
   physical device. A combined run uses one device session and one start
   command. Resolve device endpoints independently when using separate
   hardware, including two devices of the same type. For mixed runs, connect
   only participating devices, validate both before configuration, configure
   both against one effective scan plan, arm the detector and wait for its
   readiness before starting the scanner. Treat scan completion and detector
   drain/writer closure as separate events. Stop or fault should shut down
   scanning and clean up the receiver and writer in a bounded way, preserving
   partial data and reporting errors from both devices. A failed arm must
   leave the scanner unstarted.

   Freeze the route and endpoints for a run. Configure the scanner's geometry
   and timing outputs while idle. Prepare the detector's receive transport
   and writer, arm it, then wait for a ready signal tied to this run. Start
   the controlled scanner only after readiness. With **External scanner**,
   announce readiness and wait for the operator's timing instead of issuing
   a scanner command. Use separate timeouts for arm, first data, inactivity
   and drain. On managed Stop, stop the scanner and then stop or drain the
   detector within a deadline. On external Stop, cancel capture and show that
   the external controller owns motion. Finish a managed run only after both
   devices complete and the writer closes. An independent run completes on
   the detector's validated data and writer closure.

   Build the coordinator around the existing Flare scan-only runner and
   PI, NI and Flare receiving paths. Give it explicit scanner
   prepare/start/stop/status and detector prepare/arm/stop/drain/status
   operations. PI exposes an armed signal today. NI needs a ready result
   after FIFO readiness and Slave Pixel readback and arm. Flare needs a
   control acknowledgement after external configuration, listener readiness
   and START acknowledgement. Carry readiness and failure on a control
   channel with a run ID. Flare's current waiting-for-timing preview
   snapshot is display feedback and can be dropped like other previews.
   Keep the linked paths on their current lifecycle during this rollout.

4. **Route the UI by role.** Move detector-driven scan routing out of
   [MainWindow](../brighteyes_mcs/ui/qt/main_window.py) and the
   [Flare controller](../brighteyes_mcs/ui/controllers/flare.py). Send motion,
   timing and scan calibration controls to the scanner. Drive detector controls,
   image, trace, fingerprint and file options from the data source. Show
   connection state for both roles in a mixed setup and keep a shared session
   open when a role change still needs it. Validate scan patterns, triggers,
   DFD, live motion and other options per pair. When the data source changes,
   clear stale previews immediately and reject late snapshots from the old run.
   Retain the current trace cursor and array synchronization.

   Replace the blanket unavailable message with route readiness from the
   same validation used by GUI, batch and remote API. Report which role is
   missing an endpoint, which firmware or bitfile capability is absent, or
   which option conflicts with the chosen timing profile. Show **Waiting
   for detector**, **Scanning**, and **Draining** as separate states. A
   qualified intensity route stays available when DFD, circular scanning
   or another optional feature needs separate qualification.

5. **Ship the managed routes in this order.**

   - **Flare → PI intensity first.** Both backends already work independently.
     Use this pairing to test the coordinator. Verify that Flare START occurs
     once, after PI ready, and that saved channel planes, frame count and dwell
     match a known input. Then add **Flare → PI timestamp** against the same
     coordinator and qualify its marker sequence. Compare both modes against
     the existing NI/PI reference.
   - **Flare → NI SPAD next.** Qualify the existing manual NI Slave Pixel path,
     then connect its armed result to Flare scan-only. Test that the expected
     pixel triggers produce exactly the configured FIFO data and no motion
     output is connected to the detector.
   - **NI → Flare next.** Extract NI motion-and-tags start/stop from its
     current acquisition path and reuse the Flare external receiver. For an
     N-pixel raster the Flare receiver requires the opening edge plus N
     closing edges. If the scanner cannot supply them without counting
     flyback as an active pixel, specify the waveform or firmware change
     before enabling that timing profile.
   - **Separate Flare boards last.** Reuse the Flare role adapters with
     distinct endpoints, then verify both devices' status and stop
     behavior. Qualify external DFD and advanced scan options independently
     after their base intensity paths work. Preserve the existing combined,
     independent and scan-only routes throughout.

6. **Preserve recordings and verify before release.** Keep the existing writers,
   dataset paths, axes, dtypes, counts, metadata and RAW converters for the
   current pairings. New mixed recordings should use the detector's existing
   format where it can faithfully represent the data, with additive metadata
   identifying both devices, firmware, accepted scan geometry and timebase,
   signal configuration and completion status. Validate profile round-trips,
   selection and connection behavior, receiver readiness, start order, timeouts,
   stop/restart, file failures and partial saves with fakes. Run the existing
   [HDF5 reference test](../test/test_cleanup_h5_reference.py) and the PI and
   Flare format suites. On hardware, measure first and last dwell alignment,
   frame/repetition boundaries, effective dwell and output ownership. Compare
   a known detector input against preview and saved data and test a missing
   timing signal. Require those checks before enabling each mixed mode.

   For each matrix cell, record the scanner and detector identity, bitfile or
   firmware revision, wiring and qualified timing recipe. Cover one-pixel and
   multi-line scans, multiple frames and repetitions, missing/extra pulses,
   abort while waiting, timeout during capture and restart. For separate Flare
   boards, test duplicate endpoint rejection and verify that changing
   either endpoint affects only its assigned role. A failure limits the
   affected timing profile or acquisition option. Report the reason for
   that setup and keep already qualified modes available.
