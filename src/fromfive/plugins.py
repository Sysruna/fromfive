# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class OptionalPlugin(Protocol):
    name: str

    def describe(self) -> str: ...


@dataclass(frozen=True)
class PluginSlot:
    name: str
    purpose: str
    enabled: bool = False


class PluginRegistry:
    """Optional adapter registry; FromFive runs 100% standalone with all slots disabled."""

    OPTIONAL_SLOTS = (
        PluginSlot("rolemd", "Import portable ROLE.md job profiles and overlays"),
        PluginSlot("vestmd", "Enforce scoped JIT session leases and parameter guards"),
        PluginSlot("syncdok", "Connect multiple personal AI staff to a shared hub"),
        PluginSlot("agentapis", "Discover agent-allowed APIs, MCP servers, and x402 endpoints"),
        PluginSlot("vroker", "Discover, bid, verify, and settle milestone tasks via VROKER.md"),
    )

    def __init__(self) -> None:
        self._registered: dict[str, OptionalPlugin] = {}

    def register(self, plugin: OptionalPlugin) -> None:
        self._registered[plugin.name] = plugin

    def enabled_names(self) -> list[str]:
        return sorted(self._registered.keys())
