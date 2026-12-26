"""Offline install preview. Reuse client dispatch, but never call a writer or a native tool."""

import json
import shutil
import tomllib
from pathlib import Path

from .addon_source import BUNDLE_PATHS
from .installer import Installer


class InstallPreview(Installer):
    @property
    def STATA_CLI(self):
        # The preview reports destinations, not generated environment values.
        return None

    def install_from_cli(self, cli_bin, command):
        if not shutil.which(cli_bin):
            return False  # Follow the same file fallback as a real installation.
        client = "claude-code" if cli_bin == "claude" else cli_bin
        key = self.find_default_index(client)
        location = self.find_config_path(client)
        print(f"[NATIVE]\tWould try {cli_bin} {' '.join(command[:2])} for stata-mcp (not run).")
        print(f"[FALLBACK]\tIf the native command fails: {location} :: {self._key(key)}")
        return True  # Do not predict the outcome or inspect a conditional fallback.

    @staticmethod
    def _key(key):
        return ".".join([*([key] if isinstance(key, str) else key), "stata-mcp"])

    @staticmethod
    def _report(path, key, present, *, backups=True):
        exists = path.exists()
        action = "SKIP" if present else "UPDATE" if exists else "CREATE"
        # Most legacy writers back up existing files *before* checking for a match.
        note = " (real install also makes a backup)" if exists and backups else ""
        print(f"[{action}]\t{path} :: {key}{note}")

    def install_to_json_config(self, config_path, key="mcpServers", custom_config=None, exit_if_exists=True):
        path = Path(config_path)
        try:
            cursor = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"{path}: invalid JSON; dry-run will not prompt to overwrite it") from exc
        for segment in [key] if isinstance(key, str) else key:
            if not isinstance(cursor, dict):
                raise ValueError(f"{path}: expected a JSON object at the selected key")
            cursor = cursor.get(segment, {})
        if not isinstance(cursor, dict):
            raise ValueError(f"{path}: expected a JSON object at the selected key")
        present = "stata-mcp" in cursor
        self._report(path, self._key(key), present)
        return not present

    def install_to_toml_config(self, config_path, key="mcpServers"):
        path = Path(config_path)
        try:
            doc = tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (UnicodeError, tomllib.TOMLDecodeError) as exc:
            raise ValueError(f"{path}: invalid TOML; cannot safely preview an append") from exc
        servers = doc.get(key, {})
        if not isinstance(servers, dict):
            raise ValueError(f"{path}: expected a TOML table at {key}")
        self._report(path, self._key(key), "stata-mcp" in servers)

    def install_to_yaml_config(self, config_path, key="mcpServers"):
        path = Path(config_path)
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        # The Hermes writer uses this same textual test, not a general YAML parser.
        self._report(path, self._key(key), "stata-mcp:" in content)

    def install_to_deepseek_harness_config(self, config_path):
        path = Path(config_path)
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        if not self._is_deepseek_harness_patch_sequence(content):
            raise ValueError(f"{path}: expected a top-level YAML list")
        present = self._has_deepseek_harness_stata_entry(content)
        self._report(path, "insert[id=stata-mcp]", present, backups=not present)

    def install_to_pi(self):
        action = "Would run" if self.is_pi_available() else "Pi unavailable; would skip"
        print(f"[ADAPTER]\t{action}: pi install {self.PI_MCP_ADAPTER_SOURCE} (not run)")
        self.install_to_json_config(self.find_config_path("pi"))

    def install_addons(self, client=None, config_path=None, config_index=None):
        if self.addons:
            for group in self.addons.groups:
                print(f"[DEFERRED]\t{client or 'custom-json'}: {BUNDLE_PATHS[group]} "
                      f"@ {self.addons.source.ref}; remote contents not checked or installed")
