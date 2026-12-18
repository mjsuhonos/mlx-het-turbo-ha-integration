from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MlxHetTurboCoordinator


def _path(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
    value: Any = data
    for key in keys:
        if not isinstance(value, dict):
            return default
        value = value.get(key)
    return default if value is None else value


@dataclass(frozen=True, kw_only=True)
class MlxHetTurboBinarySensorDescription(BinarySensorEntityDescription):
    value: Callable[[dict[str, Any]], bool | None]


BINARY_SENSORS: tuple[MlxHetTurboBinarySensorDescription, ...] = (
    MlxHetTurboBinarySensorDescription(
        key="ane_active",
        name="ANE active",
        value=lambda d: _path(d, "status", "ane_active"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="ane_cache_ready",
        name="ANE cache ready",
        value=lambda d: _path(d, "status", "ane_cache_ready"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="metal_available",
        name="Metal available",
        value=lambda d: _path(d, "status", "hardware", "metal_available"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="swiftc_available",
        name="Swift compiler available",
        value=lambda d: _path(d, "status", "hardware", "swiftc_available"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="dual_ane_recommended",
        name="Dual ANE recommended",
        value=lambda d: _path(d, "calibrated", "dual_ane_recommended"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="has_gpu_nax",
        name="GPU NAX support",
        value=lambda d: _path(d, "chip", "has_gpu_nax"),
    ),
    MlxHetTurboBinarySensorDescription(
        key="has_dual_ane",
        name="Dual ANE support",
        value=lambda d: _path(d, "chip", "has_dual_ane"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MlxHetTurboCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MlxHetTurboBinarySensor(coordinator, entry, description)
        for description in BINARY_SENSORS
    )


class MlxHetTurboBinarySensor(
    CoordinatorEntity[MlxHetTurboCoordinator], BinarySensorEntity
):
    entity_description: MlxHetTurboBinarySensorDescription

    def __init__(
        self,
        coordinator: MlxHetTurboCoordinator,
        entry: ConfigEntry,
        description: MlxHetTurboBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_has_entity_name = True
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "MLX HET Turbo Server",
            "manufacturer": "mlx-het-turbo",
        }

    @property
    def is_on(self) -> bool | None:
        return self.entity_description.value(self.coordinator.data or {})
