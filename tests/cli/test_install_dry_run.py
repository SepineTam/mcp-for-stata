"""Read-only contract for install --dry-run, exercised through the CLI entry point."""

import json
import shutil
import subprocess
import sys

import pytest

from stata_mcp.cli import main
from stata_mcp.utils.installer import Installer
from stata_mcp.utils.installer.addon_source import GitHubSource


def snapshot(home):
    return {p.relative_to(home): (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
            for p in home.rglob("*")}


@pytest.fixture
def cli(tmp_path, monkeypatch, capsys):
    for var in ("HOME", "USERPROFILE", "APPDATA"):
        monkeypatch.setenv(var, str(tmp_path))
    for var in ("XDG_CONFIG_HOME", "CODEX_HOME", "CLAUDE_CONFIG_DIR", "DSH_HOME"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(shutil, "which", lambda *_: None)
    monkeypatch.setattr(Installer, "STATA_CLI", property(lambda _: "/fixture/stata"))

    def forbidden(*args, **kwargs):
        pytest.fail("Preview must not run any subprocess or fetch an add-on")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(GitHubSource, "fetch", forbidden)

    def invoke(*args, code=0, preview=True):
        before = snapshot(tmp_path)
        monkeypatch.setattr(sys, "argv", ["stata-mcp", "install", *(["--dry-run"] if preview else []),
                                          *map(str, args)])
        with pytest.raises(SystemExit) as finished:
            main()
        out, err = capsys.readouterr()
        assert finished.value.code == code, out + err
        if preview:
            assert snapshot(tmp_path) == before
            assert "[DONE]" not in out and "[DRY-RUN]" in out
        return out + err

    return invoke


def test_explicit_json_plan_matches_apply(cli, tmp_path):
    target = tmp_path / "new" / "config.json"
    flags = ("--json-file", target, "--json-index", "custom.servers", "--no-addon")
    assert f"[CREATE]\t{target} :: custom.servers.stata-mcp" in cli(*flags)
    target.parent.mkdir()
    target.write_text('{"unrelated":"SECRET_SENTINEL"}', encoding="utf-8")
    planned = cli(*flags)
    assert "[UPDATE]" in planned and "[DEFERRED]" not in planned
    assert "SECRET_SENTINEL" not in planned
    cli(*flags, preview=False)
    actual = json.loads(target.read_text(encoding="utf-8"))
    assert actual["custom"]["servers"]["stata-mcp"]["command"] == "uvx"
    assert actual["unrelated"] == "SECRET_SENTINEL"
    assert "[SKIP]" in cli(*flags)


@pytest.mark.parametrize("bad", ["{invalid", "[]", '{"mcpServers": 42}'])
def test_invalid_json_fails_without_prompt(cli, tmp_path, monkeypatch, bad):
    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("must not prompt"))
    path = tmp_path / "invalid.json"
    path.write_text(bad, encoding="utf-8")
    assert "[ERROR]" in cli("--json-file", path, code=1)


def test_native_and_codex_home(cli, tmp_path, monkeypatch):
    root = tmp_path / "codex-home"
    monkeypatch.setenv("CODEX_HOME", str(root))
    config = root / "config.toml"
    assert f"[CREATE]\t{config} :: mcp_servers.stata-mcp" in cli("-c", "codex")
    root.mkdir()
    config.write_text('[mcp_servers.stata-mcp]\ncommand = "KEEP_SECRET"\n', encoding="utf-8")
    out = cli("-c", "codex")
    assert "[SKIP]" in out and "KEEP_SECRET" not in out
    monkeypatch.setattr(shutil, "which", lambda cmd: str(tmp_path / cmd))
    out = cli("-c", "codex", "--with-extra", "--addon-ref", "v1")
    assert "[NATIVE]" in out and "codex mcp add" in out and str(config) in out
    assert "plugins/stata-toolbox @ v1" in out and "plugins/external @ v1" in out
    assert "KEEP_SECRET" not in out


@pytest.mark.parametrize("alias", ["dsh", "deepseek-harness"])
def test_dsh_patch_and_alias(cli, tmp_path, monkeypatch, alias):
    root = tmp_path / "dsh-home"
    monkeypatch.setenv("DSH_HOME", str(root))
    path = root / "profiles/web/cordis.patch.yml"
    flags = ("-c", alias, "--json-file", tmp_path / "ignored.json", "--no-addon")
    out = cli(*flags)
    assert "ignored" in out and f"[CREATE]\t{path} :: insert[id=stata-mcp]" in out
    path.parent.mkdir(parents=True)
    path.write_text("- insert:\n    - id: other\n", encoding="utf-8")
    assert "[UPDATE]" in cli(*flags)
    path.write_text("- insert:\n    - id: stata-mcp\n", encoding="utf-8")
    assert "[SKIP]" in cli(*flags)
    path.write_text("wrong: SECRET_SENTINEL", encoding="utf-8")
    out = cli(*flags, code=1)
    assert "top-level YAML list" in out and "SECRET_SENTINEL" not in out


def test_pi_is_opt_in_and_shows_conditional_adapter(cli, tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda cmd: str(tmp_path / cmd))
    flags = ("--no-addon", "--with-extra")
    # Claude Desktop is unsupported on Linux; --all still visits later clients.
    code = int(sys.platform.startswith("linux"))
    bare = cli(*flags, code=code)
    assert bare == cli("--all", *flags, code=code)
    assert "[ADAPTER]" not in bare and "plugins/stata-toolbox" not in bare
    assert bare.count("dsh: plugins/external") == 1
    out = cli("-c", "pi", *flags)
    assert "Would run: pi install npm:pi-mcp-adapter" in out
    assert str(tmp_path / ".pi/agent/mcp.json") in out


def test_invalid_json_index_and_default_nested_key(cli, tmp_path):
    assert "must be used together" in cli("--json-index", "a.b", code=1)
    out = cli("-c", "openclaw", "--json-file", tmp_path / "custom.json")
    assert "mcp.servers.stata-mcp" in out and "plugins/stata-toolbox" in out
