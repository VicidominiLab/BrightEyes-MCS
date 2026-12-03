"""Serialize Flare GUI writes with configuration without blocking Qt."""

from datetime import datetime
import threading
import os
import uuid
import json
import weakref
from typing import Annotated
from sharedbox import SharedBox, Capacity


class FlareRequested(SharedBox):
    owner_pid: int
    revision: int
    discarded_revision: int
    registers_json: Annotated[str, Capacity(65536)]
    geometry_json: Annotated[str, Capacity(262144)]


class FlareApplied(SharedBox):
    revision: int
    geometry_json: Annotated[str, Capacity(262144)]


def _release(requested, applied, owner):
    for record in (requested, applied):
        name = record.name
        record.close()
        if owner == os.getpid():
            type(record).unlink(name)



class FlareLiveControls:
    def __init__(self, manager=None):
        self.owner = os.getpid()
        self.desired = FlareRequested.create("mcs-flare-desired-"+uuid.uuid4().hex,
                                            self.owner, 0, 0, "{}", "null")
        self.applied = FlareApplied.create("mcs-flare-applied-"+uuid.uuid4().hex, 0, "null")
        self._localize()

    def _localize(self):
        self.io_lock = threading.RLock()
        self._lock = threading.RLock()
        self._events = []
        self._finalizer = weakref.finalize(self, _release, self.desired, self.applied, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, desired=self.desired, applied=self.applied)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._localize()

    @property
    def _requested(self):
        return self.requested()

    @property
    def _geometry(self):
        return json.loads(self.desired.geometry_json)

    def request(self, registers, *, geometry=None):
        if self.owner != os.getpid():
            raise RuntimeError("Only the GUI owns Flare requests")
        with self.desired.locked() as record:
            requested = json.loads(record.registers_json)
            revision = record.revision+1
            requested.update({name: dict(value=value, revision=revision)
                              for name, value in registers.items()})
            # Encode before mutation so invalid settings cannot partially publish.
            encoded = json.dumps(requested)
            shape = json.dumps(geometry) if geometry is not None else record.geometry_json
            if len(encoded.encode("utf-8")) > 65536 or len(shape.encode("utf-8")) > 262144:
                raise ValueError("Flare control request exceeds its native record capacity")
            record.registers_json = encoded
            record.geometry_json = shape
            record.revision += 1

    def has_pending(self):
        values = self.desired.snapshot()
        return values["revision"] > max(self.applied.revision, values["discarded_revision"])

    def requested(self):
        return {key: entry["value"] for key, entry in json.loads(self.desired.registers_json).items()}

    def discard_pending(self):
        if self.owner != os.getpid():
            # Device service consumes its own observations without editing GUI requests.
            self.applied.revision = self.desired.revision
            return
        self.desired.discarded_revision = self.desired.revision

    def safe_outputs(self):
        self.request(dict(**{f"laser_{i}_enable": 0 for i in range(1, 5)},
                          axis_start_offset_volts=[0, 0, 0],
                          axis_calibration_volts_per_step=[0, 0, 0]))
        self.discard_pending()

    def geometry(self):
        return json.loads(self.applied.geometry_json)

    def events(self, start=0):
        with self._lock:
            return [dict(event) for event in self._events[start:]]

    def begin_run(self):
        with self._lock:
            self._events.clear()
            self.applied.geometry_json = "null"

    def close(self):
        self._finalizer()

    def _write(self, client, name, value):
        event = {
            "name": name, "value": value,
            "requested_at": datetime.now().astimezone().isoformat(),
        }
        try:
            result = client.write_register(name, value)
            event["readback"] = result["value"]
            return result
        except Exception as error:
            event["error"] = str(error)
            raise
        finally:
            event["finished_at"] = datetime.now().astimezone().isoformat()
            with self._lock:
                self._events.append(event)

    def write(self, client, name, value):
        with self.io_lock:
            return self._write(client, name, value)

    def apply(self, client, *, restore=False):
        with self.io_lock:
            desired = self.desired.snapshot()
            if not restore and desired["revision"] <= max(self.applied.revision, desired["discarded_revision"]):
                return {}
            since = max(self.applied.revision, desired["discarded_revision"])
            registers = {key: entry["value"] for key, entry in json.loads(desired["registers_json"]).items()
                         if restore or entry["revision"] > since}
            geometry = json.loads(desired["geometry_json"])
            self.applied.revision = desired["revision"]
            results = {}
            axes = ("axis_start_offset_volts", "axis_calibration_volts_per_step")
            for name, value in registers.items():
                results[name] = self._write(client, name, value)["value"]
            if any(name in registers for name in axes):
                results["command"] = self._write(client, "command", 1)["value"]
                with self._lock:
                    self.applied.geometry_json = json.dumps(geometry)
            self.applied.revision = desired["revision"]
            return results
