#!/usr/bin/env python3
"""Validate business ontology YAML files without judging business meaning."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import yaml


SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
ITEM_STATUSES = {"CANDIDATE", "CONFIRMED", "DEPRECATED"}
DOMAIN_STATUSES = {"CANDIDATE", "CONFIRMED", "DEPRECATED"}
SOURCE_STATUSES = {"AVAILABLE", "UNAVAILABLE"}
VALUE_KINDS = {"SCALAR", "ENUM", "STRUCT"}
BASE_TYPES = {"String", "Boolean", "Integer", "Decimal", "Date", "DateTime", "Duration"}
CARDINALITIES = {"ZERO_OR_ONE", "ONE", "ZERO_OR_MANY", "ONE_OR_MANY"}


@dataclass(frozen=True)
class LoadedOntology:
    path: Path
    data: dict[str, Any]
    ids: set[str]

    @property
    def ontology_id(self) -> str:
        return str(self.data.get("ontology", {}).get("id", ""))

    @property
    def version(self) -> str:
        return str(self.data.get("ontology", {}).get("version", ""))


class Validation:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def error(self, path: Path, message: str) -> None:
        self.errors.append(f"{path}: {message}")


def load_yaml(path: Path, validation: Validation) -> dict[str, Any] | None:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError) as exc:
        validation.error(path, f"无法读取 YAML: {exc}")
        return None
    if not isinstance(data, dict):
        validation.error(path, "YAML 根节点必须是映射")
        return None
    return data


def walk_mappings(value: Any) -> Iterable[dict[str, Any]]:
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_mappings(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_mappings(child)


def collect_ids(data: dict[str, Any], path: Path, validation: Validation) -> set[str]:
    ids: set[str] = set()
    for mapping in walk_mappings(data):
        item_id = mapping.get("id")
        if item_id is None:
            continue
        if isinstance(item_id, (dict, list)):
            # Containers can legitimately have a child named "id".
            continue
        if not isinstance(item_id, str) or not item_id:
            validation.error(path, "所有 id 必须是非空字符串")
            continue
        if item_id in ids:
            validation.error(path, f"重复 id: {item_id}")
        ids.add(item_id)
    return ids


def require_mapping(parent: dict[str, Any], key: str, path: Path, validation: Validation) -> dict[str, Any]:
    value = parent.get(key)
    if not isinstance(value, dict):
        validation.error(path, f"{key} 必须是映射")
        return {}
    return value


def validate_statuses(data: dict[str, Any], path: Path, validation: Validation) -> None:
    for mapping in walk_mappings(data):
        status = mapping.get("status")
        if status is None:
            continue
        allowed = SOURCE_STATUSES if "locator" in mapping or "content_ref" in mapping else ITEM_STATUSES
        if status not in allowed:
            validation.error(path, f"非法 status {status!r}，允许值: {sorted(allowed)}")


def validate_source_refs(data: dict[str, Any], path: Path, validation: Validation) -> None:
    ontology = data.get("ontology", {})
    sources = ontology.get("sources", []) if isinstance(ontology, dict) else []
    source_ids = {
        source.get("id")
        for source in sources
        if isinstance(source, dict) and isinstance(source.get("id"), str)
    }
    for mapping in walk_mappings(data):
        refs = mapping.get("source_refs")
        if refs is None:
            continue
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            validation.error(path, "source_refs 必须是字符串列表")
            continue
        for ref in refs:
            if ref not in source_ids:
                validation.error(path, f"未知 source_ref: {ref}")


def validate_ref(
    ref: Any,
    expected_prefix: str,
    imports: dict[str, Any],
    local_ids: set[str],
    external_ids: dict[str, set[str]],
    path: Path,
    validation: Validation,
) -> None:
    if not isinstance(ref, str) or not ref:
        validation.error(path, f"引用必须是非空字符串，期望 {expected_prefix}")
        return
    if "#" not in ref:
        if not ref.startswith(expected_prefix):
            validation.error(path, f"引用 {ref} 必须指向 {expected_prefix}")
        elif ref not in local_ids:
            validation.error(path, f"本地引用不存在: {ref}")
        return
    alias, item_ref = ref.split("#", 1)
    if alias not in imports:
        validation.error(path, f"跨 Domain 引用 {ref} 未在 imports 声明别名 {alias}")
        return
    if not item_ref.startswith(expected_prefix):
        validation.error(path, f"跨 Domain 引用 {ref} 必须指向 {expected_prefix}")
    known = external_ids.get(alias)
    if known is not None and item_ref not in known:
        validation.error(path, f"跨 Domain 引用不存在: {ref}")


def validate_value_types(data: dict[str, Any], path: Path, validation: Validation) -> None:
    value_types = data.get("value_types", {})
    if not isinstance(value_types, dict):
        validation.error(path, "value_types 必须是映射")
        return
    for name, item in value_types.items():
        if not isinstance(item, dict):
            validation.error(path, f"value_types.{name} 必须是映射")
            continue
        kind = item.get("kind")
        if kind not in VALUE_KINDS:
            validation.error(path, f"value_types.{name}.kind 非法: {kind!r}")
            continue
        base_type = item.get("base_type")
        if kind in {"SCALAR", "ENUM"} and base_type not in BASE_TYPES:
            validation.error(path, f"value_types.{name}.base_type 非法: {base_type!r}")
        if kind == "ENUM" and not isinstance(item.get("values"), dict):
            validation.error(path, f"ENUM value_types.{name} 必须包含 values 映射")
        if kind == "STRUCT" and not isinstance(item.get("fields"), dict):
            validation.error(path, f"STRUCT value_types.{name} 必须包含 fields 映射")


def validate_objects_and_links(
    loaded: LoadedOntology,
    external_ids: dict[str, set[str]],
    validation: Validation,
) -> None:
    data = loaded.data
    path = loaded.path
    ontology = data.get("ontology", {})
    imports = ontology.get("imports", {}) if isinstance(ontology, dict) else {}
    if not isinstance(imports, dict):
        validation.error(path, "ontology.imports 必须是映射")
        imports = {}

    objects = data.get("object_types", {})
    if not isinstance(objects, dict):
        validation.error(path, "object_types 必须是映射")
        objects = {}
    for name, obj in objects.items():
        if not isinstance(obj, dict):
            validation.error(path, f"object_types.{name} 必须是映射")
            continue
        properties = obj.get("properties")
        identity = obj.get("identity")
        if not isinstance(properties, dict):
            validation.error(path, f"object_types.{name}.properties 必须是映射")
            properties = {}
        if not isinstance(identity, dict) or not isinstance(identity.get("property_ref"), str):
            validation.error(path, f"object_types.{name} 必须声明 identity.property_ref")
        else:
            identity_ref = identity["property_ref"]
            if identity_ref not in loaded.ids:
                validation.error(path, f"object_types.{name} 的身份属性不存在: {identity_ref}")
            identity_property = next(
                (prop for prop in properties.values() if isinstance(prop, dict) and prop.get("id") == identity_ref),
                None,
            )
            if isinstance(identity_property, dict) and identity_property.get("mutable") is not False:
                validation.error(path, f"身份属性 {identity_ref} 必须 mutable: false")
        for prop_name, prop in properties.items():
            if not isinstance(prop, dict):
                validation.error(path, f"object_types.{name}.properties.{prop_name} 必须是映射")
                continue
            validate_ref(
                prop.get("value_type_ref"),
                "value-types.",
                imports,
                loaded.ids,
                external_ids,
                path,
                validation,
            )
            cardinality = prop.get("cardinality")
            if cardinality not in CARDINALITIES:
                validation.error(path, f"属性 {prop.get('id', prop_name)} 的 cardinality 非法: {cardinality!r}")

    links = data.get("link_types", {})
    if not isinstance(links, dict):
        validation.error(path, "link_types 必须是映射")
        links = {}
    for name, link in links.items():
        if not isinstance(link, dict):
            validation.error(path, f"link_types.{name} 必须是映射")
            continue
        from_side = link.get("from", {})
        to_side = link.get("to", {})
        if not isinstance(from_side, dict) or not isinstance(to_side, dict):
            validation.error(path, f"link_types.{name} 必须包含 from/to 映射")
            continue
        validate_ref(
            from_side.get("object_type_ref"),
            "objects.",
            imports,
            loaded.ids,
            external_ids,
            path,
            validation,
        )
        validate_ref(
            to_side.get("object_type_ref"),
            "objects.",
            imports,
            loaded.ids,
            external_ids,
            path,
            validation,
        )
        cardinality = link.get("cardinality")
        if not isinstance(cardinality, dict):
            validation.error(path, f"link_types.{name}.cardinality 必须是映射")
            continue
        for direction in ("from_to", "to_from"):
            if cardinality.get(direction) not in CARDINALITIES:
                validation.error(
                    path,
                    f"link_types.{name}.cardinality.{direction} 非法: {cardinality.get(direction)!r}",
                )


def validate_ontology_file(path: Path, validation: Validation) -> LoadedOntology | None:
    data = load_yaml(path, validation)
    if data is None:
        return None
    if data.get("schema_version") != "1.0":
        validation.error(path, "schema_version 必须为字符串 '1.0'")
    ontology = require_mapping(data, "ontology", path, validation)
    ontology_id = ontology.get("id")
    if not isinstance(ontology_id, str) or not ontology_id:
        validation.error(path, "ontology.id 必须是非空字符串")
    version = ontology.get("version")
    if not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
        validation.error(path, f"ontology.version 必须是语义化版本: {version!r}")
    status = ontology.get("status")
    if status not in DOMAIN_STATUSES:
        validation.error(path, f"ontology.status 非法: {status!r}")
    if status == "CONFIRMED":
        confirmation = ontology.get("confirmation")
        if not isinstance(confirmation, dict) or not confirmation.get("confirmed_by") or not confirmation.get("confirmed_at"):
            validation.error(path, "CONFIRMED 发布版本必须包含 confirmation.confirmed_by 和 confirmed_at")
    ids = collect_ids(data, path, validation)
    validate_statuses(data, path, validation)
    validate_source_refs(data, path, validation)
    validate_value_types(data, path, validation)
    return LoadedOntology(path=path, data=data, ids=ids)


def load_project(root: Path, validation: Validation) -> list[LoadedOntology]:
    manifest_path = root / "manifest.yaml"
    manifest = load_yaml(manifest_path, validation)
    if manifest is None:
        return []
    if manifest.get("schema_version") != "1.0":
        validation.error(manifest_path, "schema_version 必须为字符串 '1.0'")
    domains = manifest.get("domains")
    if not isinstance(domains, dict):
        validation.error(manifest_path, "domains 必须是映射")
        return []
    loaded: list[LoadedOntology] = []
    for domain_id, config in domains.items():
        if not isinstance(config, dict):
            validation.error(manifest_path, f"domains.{domain_id} 必须是映射")
            continue
        version = config.get("latest")
        relative_path = config.get("path")
        if not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
            validation.error(manifest_path, f"domains.{domain_id}.latest 必须是语义化版本")
            continue
        if not isinstance(relative_path, str) or not relative_path:
            validation.error(manifest_path, f"domains.{domain_id}.path 必须是非空字符串")
            continue
        releases_dir = root / relative_path / "releases"
        release_paths = sorted(releases_dir.glob("*.yaml"))
        if not release_paths:
            validation.error(manifest_path, f"domains.{domain_id} 没有发布版本文件")
            continue
        latest_found = False
        for release_path in release_paths:
            item = validate_ontology_file(release_path, validation)
            if item is None:
                continue
            if item.ontology_id != domain_id:
                validation.error(release_path, f"ontology.id {item.ontology_id!r} 与 manifest Domain {domain_id!r} 不一致")
            if release_path.stem != item.version:
                validation.error(release_path, f"文件名版本 {release_path.stem!r} 与 ontology.version {item.version!r} 不一致")
            if item.version == version:
                latest_found = True
            loaded.append(item)
        if not latest_found:
            validation.error(manifest_path, f"domains.{domain_id}.latest 对应版本文件不存在: {version}")
    return loaded


def resolve_external_ids(loaded: LoadedOntology, project: list[LoadedOntology], validation: Validation) -> dict[str, set[str]]:
    imports = loaded.data.get("ontology", {}).get("imports", {})
    if not isinstance(imports, dict):
        return {}
    by_key = {(item.ontology_id, item.version): item for item in project}
    external: dict[str, set[str]] = {}
    for alias, config in imports.items():
        if not isinstance(config, dict):
            validation.error(loaded.path, f"imports.{alias} 必须是映射")
            continue
        ontology_id = config.get("ontology")
        version = config.get("version")
        if not isinstance(ontology_id, str) or not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
            validation.error(loaded.path, f"imports.{alias} 必须声明 ontology 和精确语义化 version")
            continue
        target = by_key.get((ontology_id, version))
        if project and target is None:
            validation.error(loaded.path, f"imports.{alias} 无法解析 {ontology_id}@{version}")
            continue
        if target is not None:
            external[alias] = target.ids
    return external


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 业务本体 V1 YAML")
    parser.add_argument("path", type=Path, help="Domain YAML 文件或 ontology 根目录")
    args = parser.parse_args()

    target = args.path.resolve()
    validation = Validation()
    if target.is_dir():
        project = load_project(target, validation)
        for loaded in project:
            external = resolve_external_ids(loaded, project, validation)
            validate_objects_and_links(loaded, external, validation)
    elif target.is_file():
        loaded = validate_ontology_file(target, validation)
        if loaded is not None:
            external = resolve_external_ids(loaded, [], validation)
            validate_objects_and_links(loaded, external, validation)
    else:
        validation.error(target, "路径不存在")

    if validation.errors:
        for error in validation.errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"校验失败：{len(validation.errors)} 个错误", file=sys.stderr)
        return 1
    print("校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
