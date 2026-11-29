"""OASIS local runtime v0.1.

This is a development-profile runtime. It deliberately does not claim production
identity, Windows pipe ACL, external witness, or host network isolation.
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import signal
import socket
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Callable

from .governance_gateway import bind_policy


class Phase(StrEnum):
    INIT = "INIT"
    IDENTITY_LOADED = "IDENTITY_LOADED"
    POLICY_BOUND = "POLICY_BOUND"
    COMPONENTS_REGISTERED = "COMPONENTS_REGISTERED"
    READY = "READY"
    FAILED = "FAILED"
    STOPPING = "STOPPING"


class HealthState(StrEnum):
    STARTING = "STARTING"
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNHEALTHY = "UNHEALTHY"
    STOPPING = "STOPPING"


@dataclass(frozen=True)
class RuntimeConfig:
    identity_path: Path
    policy_path: Path
    workspace: Path
    mode: str
    probe_timeout_seconds: float
    probe_max_age_seconds: float
    socket_path: Path

    @classmethod
    def load(cls, path: Path) -> "RuntimeConfig":
        raw = path.read_bytes()
        if len(raw) > 65536:
            raise ValueError("runtime config exceeds 64 KiB")
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            raise ValueError("runtime config must be an object")
        required = {"identity_path", "policy_path", "workspace", "mode",
                    "probe_timeout_seconds", "probe_max_age_seconds", "socket_path"}
        if set(obj) != required:
            raise ValueError("runtime config fields must exactly match: " + ", ".join(sorted(required)))
        timeout = obj["probe_timeout_seconds"]
        age = obj["probe_max_age_seconds"]
        if type(timeout) not in (int, float) or timeout <= 0:
            raise ValueError("probe_timeout_seconds must be positive")
        if type(age) not in (int, float) or age <= 0:
            raise ValueError("probe_max_age_seconds must be positive")
        base = path.resolve().parent
        def resolve(value: Any) -> Path:
            if not isinstance(value, str) or not value:
                raise ValueError("path settings must be non-empty strings")
            p = Path(value)
            return (base / p).resolve() if not p.is_absolute() else p.resolve()
        return cls(resolve(obj["identity_path"]), resolve(obj["policy_path"]),
                    resolve(obj["workspace"]), str(obj["mode"]), float(timeout),
                    float(age), resolve(obj["socket_path"]))


@dataclass
class ProbeResult:
    component: str
    state: HealthState
    checked_at: float
    latency_ms: float
    detail: str


@dataclass
class Component:
    name: str
    probe: Callable[[], bool]
    command: tuple[str, ...] | None = None
    process: subprocess.Popen | None = None
    protected: bool = False
    last: ProbeResult | None = None


class HealthRegistry:
    def __init__(self, timeout: float, max_age: float):
        self.timeout, self.max_age = timeout, max_age
        self.components: dict[str, Component] = {}
        self._lock = threading.RLock()

    def register(self, component: Component) -> None:
        if not component.name or component.name in self.components:
            raise ValueError("component name missing or already registered")
        self.components[component.name] = component

    def probe_one(self, component: Component) -> ProbeResult:
        started = time.monotonic()
        result: list[bool] = []
        error: list[str] = []
        def run() -> None:
            try:
                result.append(bool(component.probe()))
            except Exception as exc:
                error.append(type(exc).__name__)
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        thread.join(self.timeout)
        elapsed = (time.monotonic() - started) * 1000
        if thread.is_alive():
            state, detail = HealthState.UNHEALTHY, "PROBE_TIMEOUT"
        elif error:
            state, detail = HealthState.UNHEALTHY, "PROBE_ERROR:" + error[0]
        elif not result or not result[0]:
            state, detail = HealthState.UNHEALTHY, "PROBE_FAILED"
        else:
            state, detail = HealthState.HEALTHY, "PROBE_OK"
        record = ProbeResult(component.name, state, time.time(), elapsed, detail)
        component.last = record
        return record

    def snapshot(self) -> dict[str, Any]:
        now = time.time()
        rows = []
        for c in tuple(self.components.values()):
            r = c.last
            if r is None or now - r.checked_at > self.max_age:
                state, detail = HealthState.UNHEALTHY, "MISSING_OR_STALE_PROBE"
            else:
                state, detail = r.state, r.detail
            rows.append({"name": c.name, "state": state.value, "detail": detail,
                         "checked_at": r.checked_at if r else None,
                         "latency_ms": r.latency_ms if r else None})
        states = [x["state"] for x in rows]
        overall = (HealthState.STARTING if not rows else
                   HealthState.HEALTHY if all(s == "HEALTHY" for s in states) else
                   HealthState.UNHEALTHY if any(s == "UNHEALTHY" for s in states) else
                   HealthState.DEGRADED)
        return {"state": overall.value, "components": rows}


class OasisRuntime:
    def __init__(self, config: RuntimeConfig):
        self.config = config
        self.phase = Phase.INIT
        self.identity: dict[str, Any] | None = None
        self.gateway = None
        self.health = HealthRegistry(config.probe_timeout_seconds, config.probe_max_age_seconds)
        self._stop = threading.Event()
        self._server: socket.socket | None = None
        self._token = secrets.token_urlsafe(48)
        self._token_path = config.workspace / "runtime.session"
        self._lock = threading.RLock()

    def bootstrap(self) -> None:
        try:
            from .identity.loader import load_identity
            ident = load_identity(self.config.identity_path, profile="development")
            self.identity = {"identity_id": ident.identity_id, "epoch": ident.epoch,
                             "profile": ident.profile}
            self.phase = Phase.IDENTITY_LOADED
            self.gateway = bind_policy(self.config.policy_path, operating_mode=self.config.mode)
            self.phase = Phase.POLICY_BOUND
            self.health.register(Component("oasis-runtime", lambda: self.phase in
                                           {Phase.COMPONENTS_REGISTERED, Phase.READY}))
            self.phase = Phase.COMPONENTS_REGISTERED
            self.config.workspace.mkdir(parents=True, exist_ok=True)
            if os.name != "nt":
                os.chmod(self.config.workspace, 0o700)
            self.config.socket_path.parent.mkdir(parents=True, exist_ok=True)
            self._write_session()
            self._bind_ipc()
            self._probe_all()
            self.phase = Phase.READY
        except Exception:
            self.phase = Phase.FAILED
            self._remove_session()
            raise

    def _write_session(self) -> None:
        self._token_path.write_text(self._token, encoding="utf-8")
        if os.name != "nt":
            os.chmod(self._token_path, 0o600)

    def _remove_session(self) -> None:
        try: self._token_path.unlink()
        except FileNotFoundError: pass

    def _bind_ipc(self) -> None:
        # Bind before READY so readiness includes an operational local endpoint.
        # Windows is deliberately fail-closed until a restrictive named-pipe
        # security descriptor can be applied and independently verified.
        if os.name == "nt":
            raise RuntimeError("Windows named-pipe ACL binding is not implemented; refusing insecure fallback")
        try: self.config.socket_path.unlink()
        except FileNotFoundError: pass
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(self.config.socket_path))
        os.chmod(self.config.socket_path, 0o600)
        server.listen(8)
        server.settimeout(0.5)
        self._server = server

    def _probe_all(self) -> None:
        for component in tuple(self.health.components.values()):
            self.health.probe_one(component)

    def _handle(self, request: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(request, dict) or request.get("token") != self._token:
            return {"ok": False, "error": "UNAUTHENTICATED"}
        action = request.get("action")
        if action == "health.read":
            return {"ok": True, "phase": self.phase.value,
                    "identity": self.identity, "health": self.health.snapshot()}
        # Shutdown is intentionally not exposed through the health-read
        # credential. A separate supervisor-control principal is not yet
        # implemented, so all remote control actions fail closed.
        return {"ok": False, "error": "ACTION_NOT_REGISTERED"}

    def serve(self) -> None:
        if self.phase is not Phase.READY:
            raise RuntimeError("runtime is not READY")
        server = self._server
        if server is None:
            raise RuntimeError("IPC endpoint was not bound during bootstrap")
        try:
            while not self._stop.is_set():
                try: conn, _ = server.accept()
                except socket.timeout: continue
                with conn:
                    conn.settimeout(2.0)
                    data = b""
                    while b"\n" not in data and len(data) <= 65536:
                        part = conn.recv(4096)
                        if not part: break
                        data += part
                    try:
                        req = json.loads(data.split(b"\n", 1)[0])
                        response = self._handle(req)
                    except Exception:
                        response = {"ok": False, "error": "INVALID_REQUEST"}
                    conn.sendall(json.dumps(response, separators=(",", ":")).encode() + b"\n")
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        self.phase = Phase.STOPPING
        self._stop.set()
        if self._server:
            self._server.close()
        try: self.config.socket_path.unlink()
        except FileNotFoundError: pass
        self._remove_session()


def main() -> int:
    parser = argparse.ArgumentParser(description="AVA OASIS local development runtime")
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    runtime = OasisRuntime(RuntimeConfig.load(args.config))
    try:
        runtime.bootstrap()
        print(json.dumps({"event": "OASIS_READY", "phase": runtime.phase.value,
                          "identity": runtime.identity, "ipc": str(runtime.config.socket_path)}))
        runtime.serve()
        return 0
    except Exception as exc:
        runtime.shutdown()
        print(json.dumps({"event": "OASIS_FAILED", "phase": runtime.phase.value,
                          "error": type(exc).__name__}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
