# Author: Ayomide Olaniran Timothy (@Ayomide9ja)
"""Every role ships the full skeleton and every YAML file parses."""
import yaml

from conftest import ROOT, ROLES


def test_role_skeleton():
    for role in ROLES:
        for part in ("defaults/main.yml", "tasks/main.yml", "handlers/main.yml", "meta/main.yml"):
            assert (ROOT / "roles" / role / part).is_file(), f"{role} missing {part}"


def test_all_yaml_parses():
    for path in ROOT.rglob("*.yml"):
        if ".github" in path.parts:
            continue
        yaml.safe_load(path.read_text()), path


def test_playbooks_reference_all_roles():
    site = yaml.safe_load((ROOT / "playbooks/site.yml").read_text())
    roles = [r["role"] for r in site[0]["roles"]]
    assert roles == ROLES


def test_no_secrets_or_keys_committed():
    banned = ("BEGIN " + "RSA PRIVATE KEY", "BEGIN " + "OPENSSH PRIVATE KEY", "AK" + "IA", "aws_secret_" + "access_key")
    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix not in (".pyc",):
            text = path.read_text(errors="ignore")
            for marker in banned:
                assert marker not in text, f"{marker} found in {path}"
