#!/usr/bin/env python3
"""Run bounded, deterministic static checks over one local HTML document.

The inspector does not execute JavaScript, render CSS, drive a browser, run an
assistive technology, sanitize markup, or establish accessibility conformance.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

BOUNDARY = (
    "STATIC_INSPECTION_ONLY: no JavaScript execution, browser rendering, "
    "assistive-technology behavior, usability, security, sanitization, or "
    "accessibility-conformance claim is established."
)
_RUNTIME_REFERENCES = {
    ("script", "src"),
    ("img", "src"),
    ("iframe", "src"),
    ("audio", "src"),
    ("video", "src"),
    ("source", "src"),
    ("embed", "src"),
    ("input", "src"),
    ("link", "href"),
    ("form", "action"),
}
_VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
_MOTION_RE = re.compile(r"(?i)(?:^|[;{])\s*(?:animation(?:-[a-z-]+)?|transition(?:-[a-z-]+)?)\s*:")
_REDUCED_MOTION_RE = re.compile(r"(?i)prefers-reduced-motion")
_REMOTE_CSS_RE = re.compile(r"(?i)(?:@import\s+(?:url\()?['\"]?\s*(?:https?:)?//|url\(\s*['\"]?(?:https?:)?//)")


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    line: int
    message: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "line": self.line,
            "message": self.message,
        }


@dataclass
class InspectionReport:
    target: str
    root: str
    findings: list[Finding] = field(default_factory=list)
    checked_local_references: int = 0
    offline: bool = False

    def add(self, severity: str, code: str, line: int, message: str) -> None:
        self.findings.append(Finding(severity, code, line, message))

    @property
    def errors(self) -> list[Finding]:
        return [item for item in self.sorted_findings() if item.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [item for item in self.sorted_findings() if item.severity == "warning"]

    @property
    def valid(self) -> bool:
        return not self.errors

    def sorted_findings(self) -> list[Finding]:
        rank = {"error": 0, "warning": 1}
        return sorted(
            set(self.findings),
            key=lambda item: (rank.get(item.severity, 9), item.line, item.code, item.message),
        )

    def as_dict(self) -> dict[str, Any]:
        findings = self.sorted_findings()
        return {
            "format": "cd-static-html-inspection/v1",
            "target": self.target,
            "root": self.root,
            "valid": not any(item.severity == "error" for item in findings),
            "error_count": sum(item.severity == "error" for item in findings),
            "warning_count": sum(item.severity == "warning" for item in findings),
            "checked_local_references": self.checked_local_references,
            "findings": [item.as_dict() for item in findings],
            "boundary": BOUNDARY,
        }


def read_utf8(path: Path) -> str:
    raw = path.read_bytes()
    if b"\x00" in raw:
        raise ValueError(f"NUL byte in text file: {path}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"not strict UTF-8: {path}: {exc}") from exc
    if text.startswith("\ufeff"):
        raise ValueError(f"UTF-8 BOM is not permitted: {path}")
    return text


class StaticHtmlParser(HTMLParser):
    def __init__(self, report: InspectionReport) -> None:
        super().__init__(convert_charrefs=True)
        self.report = report
        self.doctype_html = False
        self.html_lang: str | None = None
        self.title_parts: list[str] = []
        self.in_title = False
        self.has_charset = False
        self.has_viewport = False
        self.main_lines: list[int] = []
        self.headings: list[tuple[int, int]] = []
        self.ids: dict[str, list[int]] = {}
        self.id_text: dict[str, list[str]] = {}
        self.element_stack: list[tuple[str, str]] = []
        self.labelledby: list[tuple[int, list[str]]] = []
        self.label_for: set[str] = set()
        self.label_depth = 0
        self.form_controls: list[dict[str, Any]] = []
        self.name_controls: list[dict[str, Any]] = []
        self.active_name_controls: list[tuple[str, int]] = []
        self.references: list[tuple[int, str, str, str]] = []
        self.style_parts: list[str] = []
        self.in_style = False

    def handle_decl(self, declaration: str) -> None:
        if declaration.strip().casefold() == "doctype html":
            self.doctype_html = True

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag.casefold(), attrs, self_closing=False)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag.casefold(), attrs, self_closing=True)

    def _start(self, tag: str, attrs: list[tuple[str, str | None]], *, self_closing: bool) -> None:
        line = self.getpos()[0]
        names = [name.casefold() for name, _ in attrs]
        for duplicate in sorted({name for name in names if names.count(name) > 1}):
            self.report.add("error", "duplicate-attribute", line, f"<{tag}> repeats attribute {duplicate!r}")
        attributes = {name.casefold(): (value or "") for name, value in attrs}

        if tag == "html" and self.html_lang is None:
            self.html_lang = attributes.get("lang", "").strip()
        elif tag == "title":
            self.in_title = True
        elif tag == "style":
            self.in_style = True
        elif tag == "main":
            self.main_lines.append(line)
        elif re.fullmatch(r"h[1-6]", tag):
            self.headings.append((int(tag[1]), line))

        element_id = attributes.get("id", "").strip()
        if element_id:
            self.ids.setdefault(element_id, []).append(line)
            self.id_text.setdefault(element_id, []).append(attributes.get("aria-label", ""))
        if not self_closing and tag not in _VOID_TAGS:
            self.element_stack.append((tag, element_id))
        if attributes.get("aria-labelledby", "").strip():
            self.labelledby.append((line, attributes["aria-labelledby"].split()))
        if tag == "label":
            target = attributes.get("for", "").strip()
            if target:
                self.label_for.add(target)
            self.label_depth += 1

        if tag == "meta":
            if "charset" in attributes and attributes["charset"].strip():
                self.has_charset = True
            name = attributes.get("name", "").strip().casefold()
            if name == "viewport" and attributes.get("content", "").strip():
                self.has_viewport = True
            if attributes.get("http-equiv", "").strip().casefold() == "refresh":
                self.report.add("error", "meta-refresh", line, "meta refresh can unexpectedly navigate or reload")

        if tag == "img":
            if "alt" not in attributes:
                self.report.add("error", "image-alt-missing", line, "image lacks an alt attribute")
            elif attributes["alt"].strip():
                for _, active_id in self.element_stack:
                    if active_id: self.id_text[active_id].append(attributes["alt"])
                for _, index in self.active_name_controls:
                    self.name_controls[index]["text"].append(attributes["alt"])

        if tag == "input" and attributes.get("type", "text").casefold() == "image" and "alt" not in attributes:
            self.report.add("error", "image-input-alt-missing", line, "image input lacks an alt attribute")

        if tag in {"input", "select", "textarea"}:
            control_type = attributes.get("type", "text").casefold()
            if control_type not in {"hidden", "button", "submit", "reset", "image"}:
                self.form_controls.append(
                    {
                        "tag": tag,
                        "line": line,
                        "id": element_id,
                        "wrapped": self.label_depth > 0,
                        "aria": bool(
                            attributes.get("aria-label", "").strip()
                            or attributes.get("aria-labelledby", "").strip()
                        ),
                    }
                )

        if tag == "button" or (tag == "a" and "href" in attributes):
            index = len(self.name_controls)
            self.name_controls.append(
                {
                    "tag": tag,
                    "line": line,
                    "text": [],
                    "aria": bool(
                        attributes.get("aria-label", "").strip()
                        or attributes.get("aria-labelledby", "").strip()
                    ),
                }
            )
            if not self_closing and tag not in _VOID_TAGS:
                self.active_name_controls.append((tag, index))

        for name in names:
            if name.startswith("on"):
                self.report.add("error", "inline-event-handler", line, f"<{tag}> uses inline handler {name!r}")
        if "autofocus" in attributes:
            self.report.add("warning", "autofocus", line, f"<{tag}> uses autofocus")
        tabindex = attributes.get("tabindex", "").strip()
        if tabindex:
            try:
                if int(tabindex) > 0:
                    self.report.add("error", "positive-tabindex", line, f"<{tag}> uses positive tabindex")
            except ValueError:
                self.report.add("error", "invalid-tabindex", line, f"<{tag}> has non-integer tabindex")

        if tag == "a" and attributes.get("target", "").casefold() == "_blank":
            rel = {token.casefold() for token in attributes.get("rel", "").split()}
            if "noopener" not in rel:
                self.report.add("error", "target-blank-no-noopener", line, "_blank link lacks rel=noopener")

        for attribute in ("href", "src", "action"):
            value = attributes.get(attribute, "").strip()
            if value:
                self.references.append((line, tag, attribute, value))
                split = urlsplit(value)
                scheme = split.scheme.casefold()
                if scheme == "javascript" or value.casefold().startswith("data:text/html"):
                    self.report.add("error", "unsafe-url-scheme", line, f"{tag}[{attribute}] uses an unsafe URL scheme")
                remote = scheme in {"http", "https"} or (not scheme and bool(split.netloc))
                if remote and (tag, attribute) in _RUNTIME_REFERENCES:
                    if not (tag == "link" and attributes.get("rel", "").casefold() == "canonical"):
                        self.report.add(
                            "error" if self.report.offline else "warning",
                            "remote-runtime-dependency",
                            line,
                            f"{tag}[{attribute}] depends on a remote runtime resource",
                        )

        if tag == "script" and not attributes.get("src", "").strip():
            self.report.add("warning", "inline-script-not-executed", line, "inline script was not executed")
        if tag == "style" and self_closing:
            self.in_style = False

    def handle_endtag(self, tag: str) -> None:
        tag = tag.casefold()
        for position in range(len(self.element_stack) - 1, -1, -1):
            if self.element_stack[position][0] == tag:
                del self.element_stack[position:]
                break
        if tag == "title":
            self.in_title = False
        elif tag == "style":
            self.in_style = False
        elif tag == "label" and self.label_depth:
            self.label_depth -= 1
        for position in range(len(self.active_name_controls) - 1, -1, -1):
            if self.active_name_controls[position][0] == tag:
                del self.active_name_controls[position]
                break

    def handle_data(self, data: str) -> None:
        for _, active_id in self.element_stack:
            if active_id: self.id_text[active_id].append(data)
        if self.in_title:
            self.title_parts.append(data)
        if self.in_style:
            self.style_parts.append(data)
        if data.strip():
            for _, index in self.active_name_controls:
                self.name_controls[index]["text"].append(data)


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _check_document(parser: StaticHtmlParser, report: InspectionReport) -> None:
    if not parser.doctype_html:
        report.add("error", "doctype-missing", 1, "document lacks <!doctype html>")
    if not parser.html_lang:
        report.add("error", "html-lang-missing", 1, "<html> lacks a non-empty lang attribute")
    if not "".join(parser.title_parts).strip():
        report.add("error", "title-missing", 1, "document lacks a non-empty <title>")
    if not parser.has_charset:
        report.add("error", "charset-missing", 1, "document lacks a charset declaration")
    if not parser.has_viewport:
        report.add("error", "viewport-missing", 1, "document lacks viewport metadata")
    if len(parser.main_lines) != 1:
        report.add("error", "main-count", parser.main_lines[0] if parser.main_lines else 1, "document must contain exactly one <main>")

    h1_lines = [line for level, line in parser.headings if level == 1]
    if len(h1_lines) != 1:
        report.add("error", "h1-count", h1_lines[0] if h1_lines else 1, "document must contain exactly one <h1>")
    previous_level = 0
    for level, line in parser.headings:
        if previous_level and level > previous_level + 1:
            report.add("warning", "heading-level-skip", line, f"heading level jumps from h{previous_level} to h{level}")
        previous_level = level

    for element_id, lines in sorted(parser.ids.items(), key=lambda pair: pair[0].casefold()):
        if len(lines) > 1:
            report.add("error", "duplicate-id", lines[1], f"id {element_id!r} appears {len(lines)} times")

    for line, targets in parser.labelledby:
        missing = [target for target in targets if target not in parser.ids]
        if missing:
            report.add("error", "aria-labelledby-missing-target", line, "aria-labelledby targets absent: " + ", ".join(missing))
        elif not any("".join(parser.id_text.get(target, [])).strip() for target in targets):
            report.add("warning", "aria-labelledby-no-static-text", line, "referenced labels have no static text; inspect the rendered accessible name")

    for control in parser.form_controls:
        if not (control["wrapped"] or control["aria"] or (control["id"] and control["id"] in parser.label_for)):
            report.add(
                "error",
                "form-label-missing",
                control["line"],
                f"<{control['tag']}> has no explicit, wrapping, or ARIA label",
            )
    for control in parser.name_controls:
        if not (control["aria"] or "".join(control["text"]).strip()):
            report.add(
                "error",
                "accessible-name-missing",
                control["line"],
                f"<{control['tag']}> has no statically detectable accessible name",
            )


def _check_local_references(
    parser: StaticHtmlParser,
    report: InspectionReport,
    html_path: Path,
    root: Path,
) -> str:
    css_text_parts = ["\n".join(parser.style_parts)]
    seen: set[Path] = set()
    for line, tag, attribute, raw in parser.references:
        if "\\" in raw:
            report.add("error", "backslash-url", line, f"{tag}[{attribute}] uses a backslash URL")
            continue
        split = urlsplit(raw)
        scheme = split.scheme.casefold()
        if scheme or split.netloc:
            continue
        if not split.path:
            if split.fragment and tag == "a":
                _check_fragment(split.fragment, parser.ids, report, line)
            continue
        decoded = unquote(split.path)
        posix = PurePosixPath(decoded)
        if any(part == ".." for part in posix.parts):
            report.add("error", "parent-path-reference", line, f"{tag}[{attribute}] contains a parent traversal")
            continue
        if decoded.startswith("/"):
            target = root.joinpath(*posix.parts[1:])
        else:
            target = html_path.parent.joinpath(*posix.parts)
        resolved = target.resolve(strict=False)
        if not _is_within(resolved, root):
            report.add("error", "escaping-local-reference", line, f"{tag}[{attribute}] escapes the inspection root")
            continue
        report.checked_local_references += 1
        if not target.exists():
            report.add("error", "broken-local-reference", line, f"{tag}[{attribute}] target does not exist: {decoded}")
            continue
        if target.is_symlink():
            report.add("error", "symlink-local-reference", line, f"{tag}[{attribute}] resolves through a symbolic link")
            continue
        if split.fragment and tag == "a" and target.suffix.casefold() in {".html", ".htm"}:
            linked = StaticHtmlParser(InspectionReport(str(target), str(root)))
            try:
                linked.feed(read_utf8(target)); linked.close()
                _check_fragment(split.fragment, linked.ids, report, line)
            except (OSError, ValueError) as exc:
                report.add("warning", "fragment-target-unreadable", line, str(exc))
        if target.suffix.casefold() == ".css" and target not in seen:
            seen.add(target)
            try:
                css_text_parts.append(read_utf8(target))
            except (OSError, ValueError) as exc:
                report.add("error", "css-read-failed", line, str(exc))
    css_text = "\n".join(css_text_parts)
    if _REMOTE_CSS_RE.search(css_text):
        report.add("error" if report.offline else "warning", "remote-css-dependency", 1, "CSS references a remote runtime resource")
    if _MOTION_RE.search(css_text) and not _REDUCED_MOTION_RE.search(css_text):
        report.add(
            "warning",
            "reduced-motion-not-detected",
            1,
            "motion declarations were detected without a prefers-reduced-motion query",
        )
    return css_text


def _check_fragment(fragment, ids, report, line):
    fragment = unquote(fragment).split(":~:text=", 1)[0]
    if not fragment or fragment.lower() == "top":
        return
    if fragment in ids:
        return
    if "=" in fragment or fragment.startswith(("/", "!")):
        report.add("warning", "dynamic-fragment-unobserved", line, "hash route requires runtime navigation: " + fragment)
    else:
        report.add("error", "broken-fragment-reference", line, "static fragment target absent: " + fragment)


def inspect_html(path: Path, root: Path | None = None, *, offline: bool = False) -> InspectionReport:
    html_path = path.resolve()
    inspection_root = (root or path.parent).resolve()
    report = InspectionReport(target=str(html_path), root=str(inspection_root), offline=offline)
    if path.is_symlink():
        report.add("error", "html-symlink", 1, "HTML target must not be a symbolic link")
        return report
    if not _is_within(html_path, inspection_root):
        report.add("error", "html-outside-root", 1, "HTML target is outside the inspection root")
        return report
    try:
        text = read_utf8(html_path)
    except (OSError, ValueError) as exc:
        report.add("error", "html-read-failed", 1, str(exc))
        return report

    parser = StaticHtmlParser(report)
    try:
        parser.feed(text)
        parser.close()
    except Exception as exc:
        report.add("error", "html-parse-failed", parser.getpos()[0], str(exc))
        return report
    _check_document(parser, report)
    _check_local_references(parser, report, html_path, inspection_root)
    return report


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run bounded static checks over local HTML.")
    parser.add_argument("html", type=Path)
    parser.add_argument("--root", type=Path, help="Containment root for local references; defaults to the HTML directory.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--offline", action="store_true", help="Require self-contained runtime assets; otherwise remote dependencies are warnings.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    report = inspect_html(args.html, args.root, offline=args.offline)
    if args.json:
        print(json.dumps(report.as_dict(), ensure_ascii=True, indent=2, sort_keys=True))
    else:
        status = "PASS" if report.valid else "FAIL"
        print(f"{status} static HTML: errors={len(report.errors)} warnings={len(report.warnings)}")
        for finding in report.sorted_findings():
            print(f"{finding.severity.upper()} {finding.code} line={finding.line}: {finding.message}")
        print(f"BOUNDARY: {BOUNDARY}")
    return 0 if report.valid else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
