"""Strict bounded line-delimited JSON protocol v1 validation."""
from __future__ import annotations
import json
from importlib.resources import files
from typing import Any
from jsonschema import Draft202012Validator
from . import MAX_FRAME_BYTES, PROTOCOL_VERSION

SCHEMA = json.loads((files("emsl") / "schemas" / "emsl-frame-v1.schema.json").read_text(encoding="utf-8"))
_VALIDATOR = Draft202012Validator(SCHEMA)
CAPABILITY_ALIASES={"memory":{"free_heap":"free_heap_bytes","heap_min":"minimum_free_heap_bytes","largest_block":"largest_free_block_bytes","sram_total":"sram_total_bytes","free_sram_estimate":"free_sram_estimate_bytes"},"cpu":{"frequency":"frequency_hz","cores":"core_count","utilization":"utilization_percent"},"runtime":{"stack_peak_used":"stack_peak_used_bytes"}}

class ProtocolError(ValueError):
    """Invalid or unsafe protocol frame."""

def flatten_capabilities(capabilities:dict[str,Any])->dict[str,str]:
    result={}
    for group,items in capabilities.items():
        if isinstance(items,dict): result.update({f"{group}.{CAPABILITY_ALIASES.get(group,{}).get(name,name)}":state for name,state in items.items()})
        else: result[group]=items
    return result

def validate_frame(frame: bytes | str | dict[str, Any], *, max_bytes: int = MAX_FRAME_BYTES) -> dict[str, Any]:
    if isinstance(frame, bytes):
        if len(frame) > max_bytes: raise ProtocolError(f"frame exceeds {max_bytes} bytes")
        try: text = frame.decode("utf-8")
        except UnicodeDecodeError as exc: raise ProtocolError("frame is not valid UTF-8") from exc
        try: data = json.loads(text)
        except json.JSONDecodeError as exc: raise ProtocolError(f"invalid JSON at column {exc.colno}") from exc
    elif isinstance(frame, str):
        if len(frame.encode("utf-8")) > max_bytes: raise ProtocolError(f"frame exceeds {max_bytes} bytes")
        try: data = json.loads(frame)
        except json.JSONDecodeError as exc: raise ProtocolError(f"invalid JSON at column {exc.colno}") from exc
    elif isinstance(frame, dict):
        data=frame
        try: size=len(json.dumps(data,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8"))+1
        except (TypeError,ValueError) as exc: raise ProtocolError("frame contains a non-JSON value") from exc
        if size>max_bytes: raise ProtocolError(f"encoded frame exceeds {max_bytes} bytes including newline")
    else: raise ProtocolError("frame must be bytes, text, or object")
    errors=sorted(_VALIDATOR.iter_errors(data), key=lambda e: (list(map(str,e.absolute_path)), e.message))
    if errors:
        e=errors[0]; path=".".join(map(str,e.absolute_path)) or "$"
        raise ProtocolError(f"{path}: {e.message}")
    if data["protocol_version"] != PROTOCOL_VERSION: raise ProtocolError("unsupported protocol version")
    if data["type"] == "hello":
        for group,items in data["capabilities"].items():
            for name,state in items.items():
                if not name or len(name)>80: raise ProtocolError("capability name is invalid")
    return data

def encode_frame(frame: dict[str, Any], *, max_bytes: int = MAX_FRAME_BYTES) -> bytes:
    data=validate_frame(frame,max_bytes=max_bytes)
    raw=json.dumps(data,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")
    if len(raw)+1 > max_bytes: raise ProtocolError(f"encoded frame exceeds {max_bytes} bytes including newline")
    return raw+b"\n"

def validate_capability_values(frame:dict[str,Any],capabilities:dict[str,str])->None:
    """Reject concrete values for explicitly unsupported/disabled/unavailable metrics."""
    if frame.get("type")!="telemetry": return
    metrics=frame.get("metrics",{})
    for key,state in flatten_capabilities(capabilities).items():
        if state not in {"unsupported","disabled","unavailable"}: continue
        parts=key.split("."); value:Any=metrics
        for part in parts:
            if not isinstance(value,dict) or part not in value: value=None; break
            value=value[part]
        if value is not None:
            raise ProtocolError(f"metrics.{key} has a value while capability is {state}; use null or omit it")

class FrameBuffer:
    """Bounded byte line-framer. Oversized lines are discarded through next newline."""
    def __init__(self,max_bytes:int=MAX_FRAME_BYTES): self.max_bytes=max_bytes; self._buf=bytearray(); self._dropping=False; self.dropped=0
    def feed(self,chunk:bytes)->list[bytes]:
        output=[]
        for b in chunk:
            if self._dropping:
                if b==10: self._dropping=False; self._buf.clear()
                continue
            if b==10:
                line=bytes(self._buf).rstrip(b"\r"); self._buf.clear()
                if line: output.append(line)
            elif len(self._buf)>=self.max_bytes-1:
                self._dropping=True; self.dropped+=1; self._buf.clear()
            else: self._buf.append(b)
        return output
