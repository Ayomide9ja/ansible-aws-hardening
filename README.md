# ansible-aws-hardening

CIS-aligned Ansible roles that harden a fresh EC2 instance the same way
every time: key-only SSH, audit logging, kernel/network sysctls, a
default-deny host firewall, and the boring basics (time sync, patching,
password ageing, login banner) that audits actually check. Idempotent,
tagged by CIS section, and safe to run in `--check --diff` mode first so
you see every change before it lands.

I'm Ayomide Olaniran Timothy ([@Ayomide9ja](https://github.com/Ayomide9ja)),
an AWS Cloud / DevOps engineer. Most of my AWS work starts with Terraform
for the platform and Ansible for what runs on the box — this repo is the
second half of that pattern, the hardening pass I want on every EC2 host
before it takes traffic. It complements my
[aws-landing-zone-guardrails](https://github.com/Ayomide9ja/aws-landing-zone-guardrails)
(account-level guardrails) and
[terraform-aws-eks-platform](https://github.com/Ayomide9ja/terraform-aws-eks-platform)
(the platform itself): guardrails stop bad things being created, this
stops a good instance being left soft.

## Architecture

```mermaid
flowchart LR
    INV["Inventory<br/>aws_ec2 plugin or static hosts"] --> SITE["playbooks/site.yml"]
    SITE --> C["common<br/>patching · time · banner<br/>password ageing"]
    SITE --> S["ssh_hardening<br/>key-only · AllowGroups<br/>strong crypto"]
    SITE --> A["audit_logging<br/>auditd + CIS watch rules"]
    SITE --> K["kernel_hardening<br/>sysctl network + kernel"]
    SITE --> FW["host_firewall<br/>default-deny · admin CIDRs only"]
    AUD["playbooks/audit.yml<br/>--check --diff"] -.->|"report drift, change nothing"| SITE
```

Each role is independent and tagged (`cis_1`, `cis_5`, …) so you can run
one control family at a time. The mapping from every task to its CIS
Benchmark section lives in [docs/cis-mapping.md](docs/cis-mapping.md);
the operational notes (lockout risks, reboot needs, rollback) are in
[docs/runbook.md](docs/runbook.md).

## Roles

| Role | What it does |
|---|---|
| `common` | Package updates, chrony time sync, login banner, `login.defs` password ageing, removes legacy clients (telnet/rsh), disables unused services |
| `ssh_hardening` | Full managed `sshd_config`: key-only auth, no root login, `AllowGroups`, MaxAuthTries, idle timeout, modern ciphers/MACs/KEX, validated with `sshd -t` before reload |
| `audit_logging` | auditd installed and enabled, CIS watch rules for identity files, sudoers, SSH config, time changes and kernel modules |
| `kernel_hardening` | sysctl set: ASLR, `kptr_restrict`, rp_filter, SYN cookies, no ICMP redirects/source routing, protected hardlinks/symlinks |
| `host_firewall` | UFW (Debian family) or firewalld (RedHat family), default-deny inbound, SSH only from your admin CIDRs, optional HTTP/HTTPS |

## Quick start

```bash
git clone https://github.com/Ayomide9ja/ansible-aws-hardening.git
cd ansible-aws-hardening
pip install ansible-core
ansible-galaxy collection install -r requirements.yml

# 1. Point it at your instances (dynamic AWS inventory or static file)
cp inventory/aws_ec2.yml.example inventory/aws_ec2.yml   # edit region/tags
#    or: cp inventory/hosts.ini.example inventory/hosts.ini

# 2. Set YOUR admin CIDR first — the firewall role refuses to run without it
$EDITOR inventory/group_vars/all.yml     # hardening_admin_cidrs: ["203.0.113.10/32"]

# 3. Dry run: see every change, apply nothing
ansible-playbook playbooks/audit.yml -i inventory/aws_ec2.yml

# 4. Apply
ansible-playbook playbooks/site.yml -i inventory/aws_ec2.yml

# Run one control family only
ansible-playbook playbooks/site.yml -i inventory/aws_ec2.yml --tags cis_5
```

> **Lockout warning:** `host_firewall` and `ssh_hardening` can cut off
> your own access if `hardening_admin_cidrs` / `ssh_hardening_allow_groups` are
> wrong. Always run the audit playbook first, keep an existing SSH
> session open while applying, and test a second login before closing
> the first. See [docs/runbook.md](docs/runbook.md).

## Design decisions

- **Check mode is a first-class path.** `playbooks/audit.yml` is the same
  roles with `--check --diff` baked into the instructions, so drift
  reporting and remediation can never diverge — there is one codebase.
- **Fail closed on the dangerous defaults.** The firewall role asserts
  `hardening_admin_cidrs` is non-empty and not `0.0.0.0/0` before it
  touches anything; SSH password auth defaults off and root login is
  `prohibit-password` at most.
- **Managed files, validated before reload.** `sshd_config` and audit
  rules are templates; sshd config is validated with `sshd -t` in the
  template task itself, so a bad render never reaches a running daemon.
- **No agent, no secrets.** Everything is stock Ansible modules over SSH.
  No credentials live in this repo; AWS inventory uses your normal
  credential chain.
- **Ubuntu/Debian and Amazon Linux/RHEL families** are both supported;
  package/service names switch on `ansible_os_family`, nothing is
  hard-coded to one distro.

## Testing

```bash
make test        # pytest: structure, safe defaults, CIS mapping coverage
make lint        # yamllint + ansible-lint
make syntax      # ansible-playbook --syntax-check for both playbooks
```

CI runs all three on every push and pull request.

## Layout

```
playbooks/    site.yml (apply) · audit.yml (check-mode drift report)
roles/        common · ssh_hardening · audit_logging · kernel_hardening · host_firewall
inventory/    aws_ec2 dynamic inventory example · static hosts example · group_vars
docs/         cis-mapping.md · runbook.md
tests/        pytest guardrails for defaults and mapping coverage
```

## Author

Ayomide Olaniran Timothy — AWS Cloud / DevOps engineer
([@Ayomide9ja](https://github.com/Ayomide9ja)). Corrections and issues
welcome; if a control breaks your workload, that is exactly the feedback
I want.
