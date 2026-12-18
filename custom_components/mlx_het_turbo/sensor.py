from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfInformation, UnitOfTime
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


def _percent(value: Any) -> float | None:
    return round(value * 100, 1) if isinstance(value, (int, float)) else None


def _epoch(value: Any) -> datetime | None:
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (TypeError, ValueError, OSError, OverflowError):
        return None


@dataclass(frozen=True, kw_only=True)
class MlxHetTurboSensorDescription(SensorEntityDescription):
    value: Callable[[dict[str, Any]], Any]
    attributes: Callable[[dict[str, Any]], dict[str, Any] | None] = lambda _d: None


SENSORS: tuple[MlxHetTurboSensorDescription, ...] = (
    MlxHetTurboSensorDescription(
        key="server_state",
        name="Server state",
        value=lambda d: _path(d, "status", "state"),
        attributes=lambda d: {
            "detail": _path(d, "status", "detail"),
            "last_error": _path(d, "status", "last_error"),
            "last_traceback": _path(d, "status", "last_traceback"),
            "mcp_command": _path(d, "status", "mcp_command"),
            "ane_het_verified_speedup": _path(d, "status", "hardware", "ane_het_verified_speedup"),
        },
    ),
    MlxHetTurboSensorDescription(
        key="active_model",
        name="Active model",
        value=lambda d: _path(d, "status", "active_model"),
    ),
    MlxHetTurboSensorDescription(
        key="progress",
        name="Progress",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "status", "progress", "percent"),
        attributes=lambda d: {
            "step": _path(d, "status", "progress", "step"),
            "total": _path(d, "status", "progress", "total"),
            "stage": _path(d, "status", "progress", "stage"),
        },
    ),
    MlxHetTurboSensorDescription(
        key="elapsed_time",
        name="Elapsed time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "status", "elapsed_s"),
    ),
    MlxHetTurboSensorDescription(
        key="warmup_time",
        name="Warmup time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "status", "warmup_s"),
    ),
    MlxHetTurboSensorDescription(
        key="chip_label",
        name="Chip",
        value=lambda d: d.get("chip_label"),
        attributes=lambda d: {
            "device_name": _path(d, "chip", "device_name"),
            "architecture": _path(d, "chip", "architecture"),
            "gpu_family_num": _path(d, "chip", "gpu_family_num"),
            "generation": _path(d, "chip", "generation"),
            "tier": _path(d, "chip", "tier"),
            "ane_format": _path(d, "calibrated", "ane_format"),
            "enable_512": _path(d, "calibrated", "enable_512"),
        },
    ),
    MlxHetTurboSensorDescription(
        key="unified_memory",
        name="Unified memory",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "chip", "memory_gb"),
    ),
    MlxHetTurboSensorDescription(
        key="recommended_working_set",
        name="Recommended working set",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "chip", "recommended_working_set_gb"),
    ),
    MlxHetTurboSensorDescription(
        key="gpu_bf16_tflops",
        name="GPU BF16 performance",
        native_unit_of_measurement="TFLOPS",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "gpu_bf16_tflops"),
    ),
    MlxHetTurboSensorDescription(
        key="gpu_q8_tflops",
        name="GPU Q8 performance",
        native_unit_of_measurement="TFLOPS",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "gpu_q8_tflops"),
    ),
    MlxHetTurboSensorDescription(
        key="ane_qkv_tflops",
        name="ANE QKV performance",
        native_unit_of_measurement="TFLOPS",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "ane_qkv_tflops"),
    ),
    MlxHetTurboSensorDescription(
        key="ane_ffn_tflops",
        name="ANE FFN performance",
        native_unit_of_measurement="TFLOPS",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "ane_ffn_tflops"),
    ),
    MlxHetTurboSensorDescription(
        key="dual_ane_speedup",
        name="Dual ANE speedup",
        native_unit_of_measurement="x",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "dual_ane_speedup"),
    ),
    MlxHetTurboSensorDescription(
        key="bf16_qkv_ane_frac",
        name="BF16 QKV ANE fraction",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _percent(_path(d, "calibrated", "bf16_qkv_ane_frac")),
        attributes=lambda d: {"video": _path(d, "calibrated", "video_bf16_qkv_ane_frac")},
    ),
    MlxHetTurboSensorDescription(
        key="bf16_ffn_ane_frac",
        name="BF16 FFN ANE fraction",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _percent(_path(d, "calibrated", "bf16_ffn_ane_frac")),
        attributes=lambda d: {"video": _path(d, "calibrated", "video_bf16_ffn_ane_frac")},
    ),
    MlxHetTurboSensorDescription(
        key="q8_qkv_ane_frac",
        name="Q8 QKV ANE fraction",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _percent(_path(d, "calibrated", "q8_qkv_ane_frac")),
        attributes=lambda d: {"video": _path(d, "calibrated", "video_q8_qkv_ane_frac")},
    ),
    MlxHetTurboSensorDescription(
        key="q8_ffn_ane_frac",
        name="Q8 FFN ANE fraction",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _percent(_path(d, "calibrated", "q8_ffn_ane_frac")),
        attributes=lambda d: {"video": _path(d, "calibrated", "video_q8_ffn_ane_frac")},
    ),
    MlxHetTurboSensorDescription(
        key="calibration_duration",
        name="Calibration duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "calibrated", "calibration_s"),
    ),
    MlxHetTurboSensorDescription(
        key="calibrated_at",
        name="Calibrated at",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda d: _epoch(_path(d, "calibrated", "calibrated_at")),
    ),
    MlxHetTurboSensorDescription(
        key="execution_mode",
        name="Execution mode",
        value=lambda d: _path(d, "video_policy", "execution_mode"),
        attributes=lambda d: {
            "arch_name": _path(d, "video_policy", "arch_name"),
            "ane_format": _path(d, "video_policy", "ane_format"),
            "tile_size": _path(d, "video_policy", "tile_size"),
            "ane_window_size": _path(d, "video_policy", "ane_window_size"),
            "ffn_sram_chunks": _path(d, "video_policy", "ffn_sram_chunks"),
            "c_ane_ffn": _path(d, "video_policy", "c_ane_ffn"),
            "c_gpu_ffn": _path(d, "video_policy", "c_gpu_ffn"),
            "c_ane_qkv": _path(d, "video_policy", "c_ane_qkv"),
            "c_gpu_qkv": _path(d, "video_policy", "c_gpu_qkv"),
        },
    ),
    MlxHetTurboSensorDescription(
        key="estimated_ane_disk",
        name="Estimated ANE disk",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "video_policy", "estimated_ane_disk_gb"),
    ),
    MlxHetTurboSensorDescription(
        key="estimated_gpu_weights",
        name="Estimated GPU weights",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: _path(d, "video_policy", "estimated_gpu_weights_gb"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MlxHetTurboCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MlxHetTurboSensor(coordinator, entry, description) for description in SENSORS
    )


class MlxHetTurboSensor(CoordinatorEntity[MlxHetTurboCoordinator], SensorEntity):
    entity_description: MlxHetTurboSensorDescription

    def __init__(
        self,
        coordinator: MlxHetTurboCoordinator,
        entry: ConfigEntry,
        description: MlxHetTurboSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_has_entity_name = True
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "MLX HET Turbo Server",
            "manufacturer": "mlx-het-turbo",
            "model": _path(coordinator.data or {}, "chip", "device_name"),
        }

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        return self.entity_description.attributes(self.coordinator.data or {})
