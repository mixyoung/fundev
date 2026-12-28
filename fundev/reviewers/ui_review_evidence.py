"""Read-only validation and local publication of independent UI evidence.

The host owns browser execution and image input. Validation checks the recorded
chain and scope, not aesthetic quality or the authenticity of an unsigned host log.
"""

from __future__ import annotations

import base64
import hashlib
import json
import uuid
import zlib
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from urllib.parse import urlsplit

from ..artifact_utils import (
    resolve_work_item_identity,
    sanitize_artifact_name,
    ui_contract_filename,
)
from ..atomic_io import atomic_write_text
from ..config.manager import ConfigManager
from ..evidence_contract import EvidenceArtifact, EvidenceEnvelope, EvidenceStatus
from ..evidence_identity import build_evidence_identity, evidence_identity_matches
from ..frameworks import normalize_frontend
from ..workflow_guard import docs_gate_status

SOURCE = "ui-source-review"
RUNTIME = "frontend-runtime"
VISUAL = "ui-visual-review"
KINDS = (SOURCE, RUNTIME, VISUAL)
LABELS = {SOURCE: "源码规则", RUNTIME: "浏览器运行与交互", VISUAL: "视觉评审"}
STATUS_LABELS = {
    EvidenceStatus.PASS: "通过（PASS）",
    EvidenceStatus.FAIL: "失败（FAIL）",
    EvidenceStatus.BLOCKED: "未验证，验收受阻（BLOCKED）",
    EvidenceStatus.NOT_APPLICABLE: "不适用（NOT_APPLICABLE）",
}
DIMENSIONS = ("layout", "hierarchy", "readability", "brand")
DEVICES = ("desktop", "mobile")
# File reads are limited to the agreed local evidence directory or frontend build/source files.
_LOG_DIR = PurePosixPath("output/ui-review")
_WEB_SUFFIXES = {
    ".html",
    ".htm",
    ".js",
    ".mjs",
    ".css",
    ".svg",
    ".woff",
    ".woff2",
    ".png",
    ".jpeg",
    ".jpg",
    ".webp",
    ".ts",
    ".tsx",
    ".jsx",
    ".vue",
    ".svelte",
    ".cjs",
    ".scss",
    ".less",
    ".dart",
    ".swift",
    ".qml",
    ".wxml",
    ".wxss",
    ".axml",
    ".acss",
    ".ttml",
    ".ttss",
}
_MAX_FILE = 32 * 1024 * 1024


@dataclass(frozen=True)
class UIResult:
    kind: str
    status: EvidenceStatus
    reason: str
    detail: str
    path: Path | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    dependencies: tuple[Path, ...] = ()

    def summary(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "reason": self.reason,
            "detail": self.detail,
            "path": self.path.name if self.path else "",
            **{
                key: self.payload[key]
                for key in (
                    "producer",
                    "run_id",
                    "observed_at",
                    "coverage",
                    "uncovered",
                    "candidate_digest",
                    "work_item_id",
                    "findings",
                    "observations",
                    "score",
                )
                if key in self.payload
            },
        }


def aggregate_ui_status(results: Iterable[UIResult]) -> EvidenceStatus:
    statuses = {result.status for result in results}
    if EvidenceStatus.FAIL in statuses:
        return EvidenceStatus.FAIL
    if EvidenceStatus.BLOCKED in statuses or not statuses:
        return EvidenceStatus.BLOCKED
    if statuses == {EvidenceStatus.NOT_APPLICABLE}:
        return EvidenceStatus.NOT_APPLICABLE
    return EvidenceStatus.PASS


def ui_status_ok(status: EvidenceStatus) -> bool:
    return status in {EvidenceStatus.PASS, EvidenceStatus.NOT_APPLICABLE}


def ui_result_details(results: Iterable[UIResult]) -> str:
    return "；".join(
        f"{LABELS[result.kind]}：{STATUS_LABELS[result.status]}。{result.detail}"
        for result in results
    )


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _object(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _objects(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        return []
    return value


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _valid_time(value: Any) -> bool:
    try:
        return datetime.fromisoformat(_text(value).replace("Z", "+00:00")).tzinfo is not None
    except ValueError:
        return False


def _private_url(value: Any, schemes: Iterable[str] = ("http", "https")) -> bool:
    """Locators are platform-specific; never accept userinfo or opaque data URLs."""
    try:
        url = urlsplit(_text(value))
        return not (
            url.scheme in schemes
            and (url.hostname if url.scheme in {"http", "https"} else url.netloc or url.path)
            and not url.username
            and not url.password
        )
    except ValueError:
        return True


def _image_structure(data: bytes, suffix: str) -> tuple[str, int, int]:
    """Validate container integrity and dimensions, never pixel aesthetics.

    PNG includes CRC and bounded decompression/scanline validation. JPEG validates
    marker/segment/scan structure; it is not a replacement for a rendering decoder.
    Unsupported encodings are unverified rather than guessed valid.
    """
    if suffix == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"):
        offset = 8
        chunks: list[bytes] = []
        compressed = bytearray()
        width = height = depth = color = interlace = 0
        palette = False
        while offset + 12 <= len(data):
            length = int.from_bytes(data[offset : offset + 4], "big")
            kind = data[offset + 4 : offset + 8]
            end = offset + 12 + length
            if end > len(data):
                raise ValueError("PNG 数据块被截断")
            body = data[offset + 8 : end - 4]
            if zlib.crc32(kind + body) != int.from_bytes(data[end - 4 : end], "big"):
                raise ValueError("PNG 数据块校验失败")
            if not chunks and kind != b"IHDR":
                raise ValueError("PNG 缺少图像头")
            if kind == b"IHDR":
                if chunks or length != 13:
                    raise ValueError("PNG 图像头无效")
                width, height = int.from_bytes(body[:4], "big"), int.from_bytes(body[4:8], "big")
                depth, color, compression, filtering, interlace = body[8:13]
                depths = {0: {1, 2, 4, 8, 16}, 2: {8, 16}, 3: {1, 2, 4, 8}, 4: {8, 16}, 6: {8, 16}}
                if (
                    depth not in depths.get(color, set())
                    or compression
                    or filtering
                    or interlace not in {0, 1}
                    or not 0 < width * height <= 40_000_000
                ):
                    raise ValueError("PNG 编码或尺寸不受支持")
            elif kind == b"PLTE":
                if palette or b"IDAT" in chunks or not length or length % 3 or length > 768:
                    raise ValueError("PNG 调色板无效")
                palette = True
            elif kind == b"IDAT":
                if b"IDAT" in chunks and chunks[-1] != b"IDAT":
                    raise ValueError("PNG 图像数据不连续")
                compressed.extend(body)
            elif kind == b"IEND":
                if length or end != len(data) or not compressed or (color == 3 and not palette):
                    raise ValueError("PNG 图像数据不完整")
                channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
                passes = (
                    [(0, 0, 1, 1)]
                    if not interlace
                    else [
                        (0, 0, 8, 8),
                        (4, 0, 8, 8),
                        (0, 4, 4, 8),
                        (2, 0, 4, 4),
                        (0, 2, 2, 4),
                        (1, 0, 2, 2),
                        (0, 1, 1, 2),
                    ]
                )
                rows: list[tuple[int, int]] = []
                for x, y, dx, dy in passes:
                    w, h = max(0, (width - x + dx - 1) // dx), max(0, (height - y + dy - 1) // dy)
                    if w and h:
                        rows.append(((w * channels * depth + 7) // 8 + 1, h))
                size = sum(stride * count for stride, count in rows)
                if size > 160_000_000:
                    raise ValueError("PNG 解压数据超出校验范围")
                decoder = zlib.decompressobj()
                try:
                    pixels = decoder.decompress(compressed, size + 1)
                except zlib.error as exc:
                    raise ValueError("PNG 压缩数据损坏") from exc
                if (
                    len(pixels) != size
                    or not decoder.eof
                    or decoder.unused_data
                    or decoder.unconsumed_tail
                ):
                    raise ValueError("PNG 图像数据长度不符")
                pos = 0
                for stride, count in rows:
                    for _ in range(count):
                        if pixels[pos] > 4:
                            raise ValueError("PNG 扫描行滤波类型无效")
                        pos += stride
                return "image/png", width, height
            elif kind[:1].isupper():
                raise ValueError("PNG 必需数据块不受支持")
            chunks.append(kind)
            offset = end
        raise ValueError("PNG 缺少完整结束块")
    if suffix in {".jpg", ".jpeg"} and data.startswith(b"\xff\xd8"):
        offset, width, height, scans = 2, 0, 0, 0
        tables: set[int] = set()
        while offset < len(data):
            if data[offset] != 255:
                raise ValueError("JPEG 标记无效")
            while offset < len(data) and data[offset] == 255:
                offset += 1
            if offset >= len(data):
                break
            marker = data[offset]
            offset += 1
            if marker == 0xD9:
                if scans and width and height and offset == len(data):
                    return "image/jpeg", width, height
                raise ValueError("JPEG 缺少完整图像扫描")
            if marker in {0, 0xD8} or 0xD0 <= marker <= 0xD7 or offset + 2 > len(data):
                raise ValueError("JPEG 段标记无效")
            length = int.from_bytes(data[offset : offset + 2], "big")
            end = offset + length
            if length < 2 or end > len(data):
                raise ValueError("JPEG 数据段被截断")
            body = data[offset + 2 : end]
            if marker in {0xC0, 0xC1, 0xC2}:
                if len(body) < 6 or body[0] != 8 or len(body) != 6 + 3 * body[5]:
                    raise ValueError("JPEG 图像头无效")
                height, width = int.from_bytes(body[1:3], "big"), int.from_bytes(body[3:5], "big")
                if not 0 < width * height <= 40_000_000:
                    raise ValueError("JPEG 尺寸超出校验范围")
            elif marker == 0xDB:
                pos = 0
                while pos < len(body):
                    precision = body[pos] >> 4
                    if precision not in {0, 1}:
                        raise ValueError("JPEG 量化表无效")
                    pos += 1 + 64 * (precision + 1)
                if not body or pos != len(body):
                    raise ValueError("JPEG 量化表被截断")
                tables.add(marker)
            elif marker == 0xC4:
                pos = 0
                while pos < len(body):
                    if pos + 17 > len(body):
                        raise ValueError("JPEG 编码表被截断")
                    pos += 17 + sum(body[pos + 1 : pos + 17])
                if not body or pos != len(body):
                    raise ValueError("JPEG 编码表无效")
                tables.add(marker)
            elif marker == 0xDA:
                if (
                    not width
                    or not {0xDB, 0xC4} <= tables
                    or len(body) < 4
                    or len(body) != 4 + 2 * body[0]
                ):
                    raise ValueError("JPEG 缺少图像头、编码表或扫描头")
                pos = end
                while pos < len(data):
                    if data[pos] != 255:
                        pos += 1
                    elif pos + 1 < len(data) and (
                        data[pos + 1] == 0 or 0xD0 <= data[pos + 1] <= 0xD7
                    ):
                        pos += 2
                    else:
                        break
                if pos == end:
                    raise ValueError("JPEG 扫描数据为空")
                scans += 1
                end = pos
            offset = end
        raise ValueError("JPEG 图像被截断")
    raise ValueError("只接受结构完整的原始 PNG/JPEG 截图")


class UIReviewEvidence:
    """One view of the current UI inputs. Readers never modify files or start tools."""

    def __init__(
        self,
        project_dir: Path,
        prefix: str,
        *,
        required: bool = True,
        writer: Callable[[Path, str], None] | None = None,
    ):
        self._writer = writer
        self.project = Path(project_dir).resolve()
        self.output = self.project / "output"
        self.required = required
        self.work_item = resolve_work_item_identity(self.project) if required else None
        self.prefix = (
            self.work_item.artifact_prefix if self.work_item else ""
        ) or sanitize_artifact_name(prefix)
        self.uiux = self.output / f"{self.prefix}-uiux.md"
        self.contract = self.output / ui_contract_filename(self.prefix)
        self._binding_cache: dict[str, str] | None = None
        self._results: dict[str, UIResult] = {}

    def path(self, kind: str) -> Path:
        if kind not in KINDS:
            raise ValueError("未知的 UI 证据类型")
        return self.output / f"{self.prefix}-{kind}.json"

    def _file(self, path: str, *, record: bool = False, web_asset: bool = False) -> Path:
        relative = PurePosixPath(_text(path))
        windows = PureWindowsPath(_text(path))
        if (
            relative.is_absolute()
            or windows.anchor
            or "\\" in path
            or ":" in path
            or ".." in relative.parts
        ):
            raise ValueError("证据必须引用当前项目内的相对路径")
        if record and not relative.is_relative_to(_LOG_DIR):
            raise ValueError("原始记录和截图必须位于 output/ui-review")
        if web_asset and (
            relative.suffix.lower() not in _WEB_SUFFIXES
            or any(
                (
                    part.startswith(".")
                    and not (
                        index == 0 and part == ".next" and relative.is_relative_to(".next/static")
                    )
                )
                or part.lower() in {"node_modules", "credentials", "secrets"}
                for index, part in enumerate(relative.parts)
            )
            or (relative.parts[0] == "output" and not relative.is_relative_to("output/frontend"))
        ):
            raise ValueError("运行对象必须指向当前项目中的前端文件")
        candidate = self.project.joinpath(*relative.parts)
        if candidate.resolve() != candidate or not candidate.is_file():
            raise ValueError("所引用的文件缺失或不是当前项目中的普通文件")
        return candidate

    def _source_file(self, path: str) -> Path:
        relative = PurePosixPath(path)
        allowed_metadata = {
            f"output/{self.uiux.name}",
            f"output/{self.contract.name}",
            "package.json",
            "frontend/package.json",
        }
        if path not in allowed_metadata and (
            relative.suffix.lower()
            not in {
                ".html",
                ".css",
                ".js",
                ".jsx",
                ".ts",
                ".tsx",
                ".svelte",
                ".vue",
                ".scss",
                ".less",
                ".dart",
                ".wxml",
                ".wxss",
                ".axml",
                ".acss",
                ".ttml",
                ".ttss",
                ".qml",
                ".swift",
            }
            or any(part.startswith(".") for part in relative.parts)
            or relative.is_relative_to(_LOG_DIR)
        ):
            raise ValueError("源码检查引用了不受支持的项目输入")
        return self._file(path)

    def _bytes(self, path: Path, *, allow_empty: bool = False) -> bytes:
        with path.open("rb") as file:
            # Most records are small JSON files. Avoid allocating 32 MiB per
            # read while still detecting oversized or growing input.
            chunks = []
            remaining = _MAX_FILE + 1
            while remaining and (chunk := file.read(min(remaining, 64 * 1024))):
                chunks.append(chunk)
                remaining -= len(chunk)
            data = b"".join(chunks)
        if (not data and not allow_empty) or len(data) > _MAX_FILE:
            raise ValueError("证据文件为空或过大")
        return data

    def _json(self, path: Path) -> dict[str, Any]:
        payload = _object(json.loads(self._bytes(path)))
        if not payload:
            raise ValueError("证据不是有效的 JSON 对象")
        return payload

    def _ref(self, ref: Any, *, web_asset: bool = False) -> tuple[Path, bytes]:
        item = _object(ref)
        path = self._file(_text(item.get("path")), record=not web_asset, web_asset=web_asset)
        data = self._bytes(path, allow_empty=web_asset)
        if _sha(data) != _text(item.get("sha256")):
            raise ValueError("文件摘要与记录不一致")
        return path, data

    def capture_binding(self) -> dict[str, str]:
        """Take this snapshot before executing the browser, not when filling a report."""
        if self._binding_cache is not None:
            return dict(self._binding_cache)
        if (
            not self.required
            or not self.work_item
            or not self.work_item.valid
            or not self.work_item.work_item_id
            or not self.work_item.active_change_id
        ):
            raise ValueError("没有与正式变更绑定的工作项，不能验证当前 UI")
        uiux = self._file(f"output/{self.uiux.name}")
        contract = self._file(f"output/{self.contract.name}")
        if not docs_gate_status(self.project)["confirmed"]:
            raise ValueError("当前的 UI/UX 文档未确认或已经变化")
        current = build_evidence_identity(
            self.project, artifact_name="ui-input", dependencies=[uiux, contract]
        )
        self._binding_cache = {
            "work_item_id": self.work_item.work_item_id,
            "candidate_digest": current["candidate_digest"],
            "uiux_sha256": _sha(self._bytes(uiux)),
            "contract_sha256": _sha(self._bytes(contract)),
        }
        return dict(self._binding_cache)

    def _runtime_targets(self) -> dict[str, dict[str, Any]]:
        """Use the device/viewport scope bound by the existing document confirmation."""
        handoff = _object(self._json(self.contract).get("verification_handoff"))
        targets = _objects(handoff.get("runtime_targets"))
        if not targets:
            raise ValueError("确认的 UI 契约缺少运行设备与视口范围；不能用设备标签替代")
        frontend = normalize_frontend(ConfigManager(self.project).load().frontend)
        transports = {
            "desktop": {
                "browser": {"http", "https", "file", "app", "tauri"},
                "desktop_runtime": {"file", "app", "tauri"},
            },
            "miniapp": {"miniapp_runtime": {"miniapp"}},
            "react-native": {"native_runtime": {"app"}},
            "flutter": {"native_runtime": {"app"}},
            "hybrid-mobile": {"native_runtime": {"app"}, "browser": {"http", "https"}},
        }.get(frontend, {"browser": {"http", "https"}})
        result = {}
        for target in targets:
            device = _text(target.get("device"))
            producer = _text(target.get("producer_kind"))
            schemes = target.get("url_schemes")
            if (
                not device
                or device in result
                or producer not in transports
                or not isinstance(schemes, list)
                or not schemes
                or any(not isinstance(s, str) or s not in transports[producer] for s in schemes)
                or any(
                    type(target.get(k)) is not int or not 0 < target[k] <= 32768
                    for k in ("width", "height")
                )
            ):
                raise ValueError("确认的运行平台、设备、视口或定位方式不完整")
            result[device] = target
        return result

    def _matrix(self) -> set[tuple[str, str, str]]:
        recipes = _objects(self._json(self.contract).get("screen_recipes"))
        if not recipes:
            raise ValueError("UI 契约缺少页面与关键状态范围")
        targets: set[tuple[str, str, str]] = set()
        screens: set[str] = set()
        for recipe in recipes:
            name = _text(recipe.get("id"))
            states = recipe.get("required_states")
            if (
                not name
                or name in screens
                or not isinstance(states, list)
                or not all(_text(item) for item in states)
            ):
                raise ValueError("UI 契约中的页面或关键状态范围不明确")
            screens.add(name)
            targets.update(
                (name, device, state)
                for device in self._runtime_targets()
                for state in {"default", *map(_text, states)}
            )
        return targets

    def _checked_result(
        self,
        kind: str,
        status: EvidenceStatus,
        reason: str,
        detail: str,
        payload: dict[str, Any],
        dependencies: Iterable[Path],
    ) -> UIResult:
        return UIResult(
            kind,
            status,
            reason,
            detail,
            self.path(kind),
            payload,
            tuple(dict.fromkeys(dependencies)),
        )

    def _record_payload(self, kind: str, record_ref: dict[str, Any]) -> UIResult:
        binding = self.capture_binding()
        path, raw = self._ref(record_ref)
        record = _object(json.loads(raw))
        producer = _object(record.get("producer"))
        run_id = _text(record.get("run_id"))
        observed = _text(record.get("observed_at"))
        expected_format = {
            RUNTIME: "fundev-browser-run/v1",
            VISUAL: "fundev-image-review/v1",
        }[kind]
        allowed_producers = {
            RUNTIME: {"browser", "desktop_runtime", "native_runtime", "miniapp_runtime"},
            VISUAL: {"host_model", "vision_tool"},
        }[kind]
        if record.get("format") != expected_format or record.get("binding") != binding:
            raise ValueError("原始记录格式不符，或不属于当前工作项、当前代码版本及确认文档")
        if (
            not run_id
            or not _valid_time(observed)
            or producer.get("kind") not in allowed_producers
            or not all(_text(producer.get(key)) for key in ("host", "id"))
        ):
            raise ValueError("缺少可核对的实际执行者、运行编号或时间")
        dependencies = [self.uiux, self.contract, path]
        payload = {
            **binding,
            "producer": producer,
            "run_id": run_id,
            "observed_at": observed,
            "record": record_ref,
            "workflow_run_id": _text(record.get("workflow_run_id")),
        }
        if kind == RUNTIME:
            return self._browser(record, payload, dependencies)
        blocked_reason = _text(record.get("blocked_reason"))
        if blocked_reason:
            reasons = {
                "no_image_capability": "宿主没有已获授权且可用的图片理解能力。",
                "image_transfer_failed": "图片未传到实际评审执行者。",
                "tool_unavailable": "视觉工具未能完成本次调用。",
                "partial_vision": "工具只能执行局部检查，不能替代视觉评审。",
                "input_record_unavailable": "无法取得可核对的实际图片输入记录。",
            }
            if blocked_reason not in reasons:
                raise ValueError("无法识别未验证原因")
            return self._checked_result(
                VISUAL,
                EvidenceStatus.BLOCKED,
                blocked_reason,
                reasons[blocked_reason],
                payload,
                dependencies,
            )
        return self._vision(record, payload, dependencies)

    def _browser(
        self, record: dict[str, Any], payload: dict[str, Any], dependencies: list[Path]
    ) -> UIResult:
        matrix = self._matrix()
        runtime_targets = self._runtime_targets()
        coverage: set[tuple[str, str, str]] = set()
        screenshots = []
        findings = []
        ids: set[str] = set()
        for page in _objects(record.get("pages")):
            capture_id = _text(page.get("id"))
            viewport = _object(page.get("viewport"))
            target = (
                _text(page.get("screen")),
                _text(viewport.get("device")),
                _text(page.get("state")),
            )
            confirmed = runtime_targets.get(target[1], {})
            if (
                not capture_id
                or capture_id in ids
                or _private_url(page.get("url"), confirmed.get("url_schemes", []))
                or payload["producer"]["kind"] != confirmed.get("producer_kind")
                or any(viewport.get(key) != confirmed.get(key) for key in ("width", "height"))
                or target not in matrix
                or not _valid_time(page.get("observed_at"))
                or any(
                    not isinstance(viewport.get(key), int)
                    or isinstance(viewport[key], bool)
                    or not 0 < viewport[key] <= 32768
                    for key in ("width", "height")
                )
            ):
                raise ValueError("浏览器记录缺少有效页面、视口、状态或唯一截图标识")
            ids.add(capture_id)
            assets = _objects(page.get("loaded_files"))
            steps = _objects(page.get("steps"))
            if not steps or not _text(page.get("event_id")):
                continue
            for step in steps:
                if step.get("status") not in {"PASS", "FAIL"} or not all(
                    _text(step.get(key)) for key in ("action", "expected", "observed")
                ):
                    raise ValueError("没有实际操作、预期和观察结果，不能算作运行验证")
                if step["status"] == "FAIL":
                    findings.append({"page_id": capture_id, **step})
            if not assets:
                continue  # Keep executed failures even when navigation loaded nothing.
            for asset in assets:
                asset_path, _ = self._ref(asset, web_asset=True)
                dependencies.append(asset_path)
            if not page.get("file"):
                continue
            image_path, image = self._ref(page.get("file"))
            image_type, width, height = _image_structure(image, image_path.suffix.lower())
            capture = _object(page.get("capture"))
            dpr = capture.get("device_scale_factor", 1)
            if type(dpr) not in {int, float} or not 0 < dpr <= 8:
                raise ValueError("截图缺少有效的设备缩放依据")
            css_width, css_height = viewport["width"], viewport["height"]
            if capture.get("full_page") is True:
                css_width, css_height = capture.get("content_width"), capture.get("content_height")
                if (
                    type(css_width) is not int
                    or type(css_height) is not int
                    or css_width < viewport["width"]
                    or css_height < viewport["height"]
                ):
                    raise ValueError("全页截图缺少对应的页面尺寸")
            if (width, height) != (round(css_width * dpr), round(css_height * dpr)):
                raise ValueError("截图尺寸与视口、设备缩放或全页范围不一致")
            dependencies.append(image_path)
            screenshots.append(
                {**page, "media_type": image_type, "image_width": width, "image_height": height}
            )
            if {step.get("kind") for step in steps} >= {"navigation", "interaction"}:
                coverage.add(target)
        missing = sorted(matrix - coverage)
        payload.update(
            screenshots=screenshots, coverage=sorted(coverage), uncovered=missing, findings=findings
        )
        if findings:
            state, code, message = (
                EvidenceStatus.FAIL,
                "browser_failed",
                "浏览器实际执行发现问题；未覆盖范围另列。",
            )
        elif missing:
            state, code, message = (
                EvidenceStatus.BLOCKED,
                "browser_coverage",
                "缺少要求的桌面、移动端或关键状态运行与交互记录。",
            )
        else:
            state, code, message = (
                EvidenceStatus.PASS,
                "browser_verified",
                "实际页面导航、交互及截图记录齐全。",
            )
        return self._checked_result(RUNTIME, state, code, message, payload, dependencies)

    def _image_input_event(self, attachment: dict[str, Any]) -> Path | None:
        """Match the actual typed image block from a local host event excerpt."""
        if not attachment.get("input_event") or not _text(attachment.get("event_id")):
            return None
        path, data = self._ref(attachment["input_event"])
        event = _object(json.loads(data))
        if (
            event.get("type") not in {"tool_result", "tool_input", "image_message"}
            or (event.get("tool_use_id") or event.get("id")) != attachment["event_id"]
        ):
            return None
        for block in _objects(event.get("content")):
            source = _object(block.get("source"))
            if (
                block.get("type") != "image"
                or source.get("type") != "base64"
                or source.get("media_type") != attachment.get("media_type")
            ):
                continue
            try:
                actual_image = base64.b64decode(_text(source.get("data")), validate=True)
            except ValueError:
                continue
            if actual_image and _sha(actual_image) == attachment["sha256"]:
                return path
        return None

    def _vision(
        self, record: dict[str, Any], payload: dict[str, Any], dependencies: list[Path]
    ) -> UIResult:
        runtime = self.result(RUNTIME)
        if runtime.path:
            dependencies.append(runtime.path)
        dependencies.extend(runtime.dependencies)
        if not runtime.payload.get("screenshots") or record.get(
            "browser_run_id"
        ) != runtime.payload.get("run_id"):
            raise ValueError("图片输入没有对应当前的浏览器运行与截图")
        screenshots = {item["id"]: item for item in runtime.payload["screenshots"]}
        if not record.get("input_record"):
            return self._checked_result(
                VISUAL,
                EvidenceStatus.BLOCKED,
                "image_input_missing",
                "缺少实际图片输入记录；截图存在不等于已经看过。",
                payload,
                dependencies,
            )
        input_path, input_data = self._ref(record.get("input_record"))
        dependencies.append(input_path)
        inputs = _object(json.loads(input_data))
        if (
            inputs.get("format") != "fundev-host-image-input/v1"
            or inputs.get("producer") != payload["producer"]
            or inputs.get("run_id") != payload["run_id"]
            or not _text(inputs.get("input_event_id"))
            or not _valid_time(inputs.get("observed_at"))
            or not _text(record.get("response_event_id"))
            or record.get("response_to") != inputs["input_event_id"]
            or record["response_event_id"] == inputs["input_event_id"]
        ):
            raise ValueError("图片输入记录与实际评审执行者或工具响应无法对应")
        if not record.get("response_record"):
            return self._checked_result(
                VISUAL,
                EvidenceStatus.BLOCKED,
                "image_response_missing",
                "缺少可核对的实际评审响应记录。",
                payload,
                dependencies,
            )
        response_path, response_data = self._ref(record["response_record"])
        response = _object(json.loads(response_data))
        if (
            response.get("type") not in {"tool_result", "tool_use", "review_message"}
            or (response.get("id") or response.get("tool_use_id")) != record["response_event_id"]
            or response.get("timestamp") != payload["observed_at"]
            or not response.get("content")
        ):
            raise ValueError("评审响应事件与本次视觉评审无法对应")
        dependencies.append(response_path)
        accepted: set[str] = set()
        accepted_events: set[str] = set()
        for item in _objects(inputs.get("attachments")):
            capture_id = _text(item.get("screenshot_id"))
            screenshot = screenshots.get(capture_id)
            if (
                item.get("content_type") != "image"
                or not screenshot
                or item.get("derivation")
                or item.get("media_type") != screenshot["media_type"]
                or item.get("sha256") != screenshot["file"]["sha256"]
            ):
                continue
            native_input = self._image_input_event(item)
            if native_input is not None:
                dependencies.append(native_input)
                accepted.add(capture_id)
                accepted_events.add(item["event_id"])
        if accepted and record["response_to"] not in accepted_events:
            raise ValueError("评审响应没有关联到匹配的真实图片事件")
        seen: set[tuple[str, str]] = set()
        observations = []
        findings = []
        # The raw response owns the observations. Normalization cannot invent or
        # reverse them. Free text without an exact structured mapping is unverified.
        content = response.get("content")
        if isinstance(content, str):
            try:
                content = json.loads(content)
            except ValueError:
                content = None
        if isinstance(content, dict):
            content = content.get("observations")
        raw_observations = _objects(content)
        response_mismatch = not raw_observations or record.get("observations") != raw_observations
        for item in raw_observations:
            capture_id = _text(item.get("screenshot_id"))
            dimension = _text(item.get("dimension"))
            if capture_id not in accepted or dimension not in DIMENSIONS:
                continue
            verdict = item.get("status")
            fields = ["location", "observation", "requirement"]
            if verdict == "FAIL":
                fields += ["impact", "recommendation"]
            if verdict not in {"PASS", "FAIL"} or not all(_text(item.get(key)) for key in fields):
                continue
            if _text(item["observation"]).strip("。.!！ ").lower() in {
                "已检查",
                "通过",
                "无问题",
                "looks good",
                "ok",
                "pass",
            }:
                continue
            seen.add((capture_id, dimension))
            observations.append(item)
            if verdict == "FAIL":
                findings.append(item)
        missing = sorted(
            {(sid, dimension) for sid in screenshots for dimension in DIMENSIONS} - seen
        )
        missing_pages = sorted(
            self._matrix()
            - {
                (page["screen"], page["viewport"]["device"], page["state"])
                for sid, page in screenshots.items()
                if all((sid, dimension) in seen for dimension in DIMENSIONS)
            }
        )
        payload.update(
            coverage=sorted(seen),
            uncovered=[*missing_pages, *missing],
            findings=findings,
            observations=observations,
            input_event_id=inputs["input_event_id"],
            response_event_id=record["response_event_id"],
        )
        if findings:
            state, code, message = (
                EvidenceStatus.FAIL,
                "visual_failed",
                "看图发现未满足已确认设计的可见问题；未覆盖范围另列。",
            )
        elif missing or missing_pages or response_mismatch:
            state, code, message = (
                EvidenceStatus.BLOCKED,
                "visual_coverage",
                "原图输入、截图覆盖或对照设计的观察不完整。",
            )
        else:
            state, code, message = (
                EvidenceStatus.PASS,
                "visual_verified",
                "当前原始截图有对应实际图片输入和位置化观察。",
            )
        return self._checked_result(VISUAL, state, code, message, payload, dependencies)

    def _identity(self, result: UIResult) -> dict[str, Any]:
        if result.kind == SOURCE:
            frozen = result.payload.get("input_sha256")
            current = {
                path.relative_to(self.project).as_posix(): _sha(self._bytes(path, allow_empty=True))
                for path in result.dependencies
            }
            if not frozen or frozen != current:
                raise ValueError("源码检查的冻结输入缺失或已变化，必须重新扫描")
        identity = build_evidence_identity(
            self.project,
            artifact_name=result.kind,
            dependencies=result.dependencies,
            run_id=result.payload["run_id"],
        )
        if any(
            identity[key] != result.payload[key] for key in ("candidate_digest", "work_item_id")
        ):
            raise ValueError("证据处理期间工作项或代码发生变化，需重新执行")
        return identity

    def _write_payload(self, result: UIResult) -> dict[str, Any]:
        if self.output.resolve() != self.output:
            raise ValueError("拒绝向项目外写入 UI 证据")
        path = self.path(result.kind)
        if path.resolve() != path:
            raise ValueError("拒绝覆盖链接指向的 UI 证据")
        identity = self._identity(result)
        envelope = EvidenceEnvelope(
            schema_version=1,
            evidence_id=f"{result.kind}-{result.payload['run_id']}",
            evidence_type=result.kind,
            subject_type="candidate",
            subject_digest=identity["candidate_digest"],
            work_item_id=identity["work_item_id"],
            candidate_digest=identity["candidate_digest"],
            producer=result.payload["producer"]["id"],
            run_id=result.payload["run_id"],
            status=result.status,
            observed_at=result.payload["observed_at"],
            artifacts=tuple(EvidenceArtifact(path=label) for label in identity["dependencies"]),
            invalidation_triggers=("candidate_changed", "inputs_changed", "work_item_changed"),
        )
        return {
            **result.payload,
            "kind": result.kind,
            "schema_version": 1,
            "status": result.status.value,
            "passed": ui_status_ok(result.status),
            "reason": result.reason,
            "detail": result.detail,
            "evidence_identity": identity,
            "evidence_envelope": envelope.to_dict(),
        }

    def write_artifact(self, path: Path, text: str) -> None:
        if (
            path.parent != self.output
            or path.resolve() != path
            or self.output.resolve() != self.output
        ):
            raise ValueError("拒绝向项目外写入 UI 证据")
        if not path.is_file() or path.read_bytes() != text.encode("utf-8"):
            if self._writer is None:
                atomic_write_text(path, text)
            else:
                self._writer(path, text)

    def _save(self, result: UIResult) -> None:
        payload = self._write_payload(result)
        self.write_artifact(
            self.path(result.kind), json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        )
        self._results.pop(result.kind, None)
        if result.kind == RUNTIME:
            self._results.pop(VISUAL, None)
            self.write_artifact(
                self.path(RUNTIME).with_suffix(".md"),
                "# 浏览器运行与交互\n\n" + ui_result_details([result]) + "\n",
            )

    def record_host_result(self, kind: str, record_path: str) -> UIResult:
        """Publish an existing host receipt; never generate or refresh its capture binding."""
        if kind not in (RUNTIME, VISUAL):
            raise ValueError("只能导入宿主的浏览器与图片输入记录")
        path = self._file(record_path, record=True)
        result = self._record_payload(
            kind,
            {"path": path.relative_to(self.project).as_posix(), "sha256": _sha(self._bytes(path))},
        )
        self._save(result)
        return result

    def source_result(
        self,
        *,
        status: EvidenceStatus,
        detail: str,
        score: int,
        findings: list[dict[str, Any]],
        alignment: dict[str, Any],
        files: Iterable[Path],
        input_sha256: dict[str, str] | None = None,
    ) -> UIResult:
        if not self.required:
            return self.result(SOURCE)
        try:
            binding = self.capture_binding()
            dependencies = [self.uiux, self.contract]
            for path in files:
                file = self._source_file(path.relative_to(self.project).as_posix())
                self._bytes(file, allow_empty=True)
                dependencies.append(file)
            frozen = {
                path.relative_to(self.project).as_posix(): _sha(self._bytes(path, allow_empty=True))
                for path in dict.fromkeys(dependencies)
            }
            if input_sha256 is not None and frozen != input_sha256:
                raise ValueError("扫描期间输入发生变化，必须重扫")
            if (
                frozen[f"output/{self.uiux.name}"] != binding["uiux_sha256"]
                or frozen[f"output/{self.contract.name}"] != binding["contract_sha256"]
            ):
                raise ValueError("扫描期间确认文档发生变化，必须重扫")
            existing = self.result(SOURCE)
            if (
                existing.dependencies == tuple(dict.fromkeys(dependencies))
                and existing.status is status
                and existing.detail == detail
                and existing.payload.get("score") == score
                and existing.payload.get("findings") == findings
                and existing.payload.get("alignment_summary") == alignment
                and existing.payload.get("input_sha256") == frozen
            ):
                return existing
            return self._checked_result(
                SOURCE,
                status,
                "source_checked" if status != EvidenceStatus.BLOCKED else "source_incomplete",
                detail,
                {
                    **binding,
                    "producer": {
                        "kind": "source_checker",
                        "host": "Fundev",
                        "id": "ui-source-review",
                    },
                    "run_id": uuid.uuid4().hex,
                    "observed_at": datetime.now(UTC).isoformat(),
                    "coverage": [
                        file.relative_to(self.project).as_posix() for file in dependencies
                    ],
                    "uncovered": [],
                    "score": score,
                    "findings": findings,
                    "alignment_summary": alignment,
                    "input_sha256": frozen,
                },
                dependencies,
            )
        except (OSError, RuntimeError, ValueError):
            return UIResult(
                SOURCE,
                EvidenceStatus.BLOCKED,
                "source_identity_missing",
                "源码诊断可以查看，但缺少当前工作项、确认文档或可读输入，不能作为正式验收。",
            )

    def save_source(self, result: UIResult) -> None:
        if result.kind == SOURCE and result.dependencies:
            self._save(result)

    def _load_source(self, raw: dict[str, Any]) -> UIResult:
        binding = self.capture_binding()
        if any(raw.get(key) != value for key, value in binding.items()):
            raise ValueError("源码检查不属于当前代码版本或文档")
        inputs = _object(raw.get("evidence_identity")).get("dependencies", [])
        if not isinstance(inputs, list) or not all(_text(item) for item in inputs):
            raise ValueError("缺少源码检查输入")
        files = [self._source_file(item.replace("\\", "/")) for item in inputs]
        if (
            not {self.uiux, self.contract}.issubset(files)
            or _object(raw.get("producer")).get("kind") != "source_checker"
        ):
            raise ValueError("源码检查缺少必需输入")
        for path in files:
            self._bytes(path, allow_empty=True)
        return self._checked_result(
            SOURCE,
            EvidenceStatus(raw.get("status", "")),
            _text(raw.get("reason")),
            _text(raw.get("detail")),
            raw,
            files,
        )

    def result(self, kind: str) -> UIResult:
        if kind not in self._results:
            self._results[kind] = self._load(kind)
        return self._results[kind]

    def _load(self, kind: str) -> UIResult:
        if not self.required:
            return UIResult(kind, EvidenceStatus.NOT_APPLICABLE, "non_ui", "本工作不要求 UI 验收。")
        path = self.path(kind)
        if not path.is_file():
            return UIResult(
                kind, EvidenceStatus.BLOCKED, "missing", f"未取得当前的{LABELS[kind]}证据。"
            )
        try:
            raw = self._json(self._file(f"output/{path.name}"))
            if raw.get("kind") != kind or raw.get("schema_version") != 1:
                return UIResult(
                    kind,
                    EvidenceStatus.BLOCKED,
                    "legacy",
                    "旧报告不支持当前验收；不能由源码扫描或旧像素判断推定通过。",
                    path,
                )
            result = (
                self._load_source(raw)
                if kind == SOURCE
                else self._record_payload(kind, _object(raw.get("record")))
            )
            identity = self._identity(result)
            envelope = EvidenceEnvelope.from_dict(_object(raw.get("evidence_envelope")))
            if (
                not evidence_identity_matches(raw, expected=identity)[0]
                or envelope.evidence_type != kind
                or envelope.status is not result.status
                or raw.get("status") != result.status.value
                or result.status is EvidenceStatus.NOT_APPLICABLE
                or not envelope.matches_candidate(
                    work_item_id=identity["work_item_id"],
                    candidate_digest=identity["candidate_digest"],
                )
                or envelope.run_id != result.payload["run_id"]
                or envelope.producer != result.payload["producer"]["id"]
            ):
                raise ValueError("证据信封、内容或输入摘要已失效")
            return result
        except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            message = str(exc) if type(exc) is ValueError else "证据不可读取或格式不完整"
            return UIResult(kind, EvidenceStatus.BLOCKED, "invalid", message, path)

    def results(self, *, source: UIResult | None = None) -> tuple[UIResult, ...]:
        return (source or self.result(SOURCE), self.result(RUNTIME), self.result(VISUAL))

    def summary_dependency_paths(self) -> list[Path]:
        paths = [self.uiux, self.contract] if self.required else []
        for result in self.results():
            if result.path is not None:
                paths.append(result.path)
            paths.extend(result.dependencies)
        return list(dict.fromkeys(paths))

    def report_links(self) -> dict[str, str]:
        """Expose an old summary only as history; this method never repairs reports."""
        paths = {
            "json_path": self.output / f"{self.prefix}-ui-review.json",
            "report_path": self.output / f"{self.prefix}-ui-review.md",
        }
        present = {
            key: path for key, path in paths.items() if path.is_file() and path.resolve() == path
        }
        current = False
        try:
            raw = self._json(paths["json_path"])
            expected_results = {result.kind: result.summary() for result in self.results()}
            expected = build_evidence_identity(
                self.project,
                artifact_name="ui-review",
                dependencies=self.summary_dependency_paths(),
            )
            current = (
                evidence_identity_matches(raw, expected=expected)[0]
                and json.dumps(raw.get("results"), sort_keys=True)
                == json.dumps(expected_results, sort_keys=True)
                and raw.get("markdown_sha256") == _sha(self._bytes(paths["report_path"]))
            )
        except (OSError, ValueError, RuntimeError):
            pass
        return {key if current else f"historical_{key}": str(path) for key, path in present.items()}

    def dependency_paths(self) -> list[Path]:
        """Bind reports to the current UI inputs and verified local references."""
        if not self.required:
            return []
        paths = [
            self.uiux,
            self.contract,
            self.output / f"{self.prefix}-ui-review.json",
            self.output / f"{self.prefix}-ui-contract-alignment.json",
        ]
        for result in self.results():
            if result.path is not None:
                paths.append(result.path)
            paths.extend(result.dependencies)
        return [path for path in dict.fromkeys(paths) if path.is_file() and path.resolve() == path]
