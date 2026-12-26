# Author: Ayomide Olaniran Timothy (@Ayomide9ja)
"""Dangerous settings must default to the safe value."""
import yaml

from conftest import ROOT


def defaults(role):
    return yaml.safe_load((ROOT / "roles" / role / "defaults/main.yml").read_text())


def test_ssh_defaults_are_key_only():
    d = defaults("ssh_hardening")
    assert d["ssh_hardening_password_authentication"] == "no"
    assert d["ssh_hardening_permit_root_login"] == "no"
    assert d["ssh_hardening_x11_forwarding"] == "no"
    assert d["ssh_hardening_allow_tcp_forwarding"] == "no"
    assert d["ssh_hardening_max_auth_tries"] <= 4
    assert d["ssh_hardening_allow_groups"], "SSH must be group-restricted by default"


def test_firewall_defaults_closed():
    d = defaults("host_firewall")
    assert d["host_firewall_allow_http"] is False
    assert d["host_firewall_allow_https"] is False
    assert "hardening_admin_cidrs" not in d, "admin CIDRs must be operator-supplied, never defaulted"


def test_group_vars_admin_cidr_not_world_open():
    gv = yaml.safe_load((ROOT / "inventory/group_vars/all.yml").read_text())
    assert gv["hardening_admin_cidrs"]
    assert "0.0.0.0/0" not in gv["hardening_admin_cidrs"]


def test_kernel_defaults_harden_network():
    s = defaults("kernel_hardening")["kernel_hardening_sysctl_settings"]
    assert s["net.ipv4.ip_forward"] == "0"
    assert s["net.ipv4.conf.all.accept_redirects"] == "0"
    assert s["net.ipv4.tcp_syncookies"] == "1"
    assert s["kernel.randomize_va_space"] == "2"


def test_audit_immutable_is_opt_in():
    assert defaults("audit_logging")["audit_logging_immutable_rules"] is False
