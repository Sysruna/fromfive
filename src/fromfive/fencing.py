# SPDX-License-Identifier: Apache-2.0
"""Monotonic fencing tokens for lease writes & raw-coordinate-free geofence event guard."""
from __future__ import annotations
from typing import Any

ALLOWED_TRANSITIONS = frozenset({"arrive_home", "depart_home", "arrive_work", "depart_work", "transit_start", "transit_end"})
FORBIDDEN_COORD_KEYS = frozenset({"lat", "lon", "lng", "latitude", "longitude", "gps", "coords"})

class FencingTokenLedger:
    def __init__(self) -> None:
        self._high_water: dict[str, int] = {}

    def issue(self, resource_id: str) -> int:
        nxt = self._high_water.get(resource_id, 0) + 1
        self._high_water[resource_id] = nxt
        return nxt

    def validate_write(self, resource_id: str, token: int) -> bool:
        return int(token) >= self._high_water.get(resource_id, 0) and self._high_water.get(resource_id, 0) > 0

def validate_geofence_event(payload: dict[str, Any]) -> tuple[bool, str]:
    lower_keys = {str(k).lower() for k in payload.keys()}
    if lower_keys & FORBIDDEN_COORD_KEYS:
        return False, "raw_coordinates_prohibited"
    tr = str(payload.get("transition") or "")
    if tr not in ALLOWED_TRANSITIONS:
        return False, "invalid_transition_token"
    return True, "ok"
