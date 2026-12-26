# Runbook

Author: Ayomide Olaniran Timothy (@Ayomide9ja)

## Before first run

1. Set `hardening_admin_cidrs` in `inventory/group_vars/all.yml` to the
   CIDRs you actually SSH from (office/VPN egress). The firewall role
   refuses to run without it and refuses `0.0.0.0/0`.
2. Make sure the users who need SSH are in `ssh_hardening_allow_groups`
   (`sshusers` by default) — the role creates the group but does not add
   users to it; membership is your identity decision.
3. Run the audit playbook and read the diff:
   `ansible-playbook playbooks/audit.yml -i <inventory>`

## Applying safely

- Keep one existing SSH session open while applying, and verify a
  *second* fresh login works before closing it. If you lock yourself
  out, recovery is EC2 Instance Connect / SSM Session Manager / stopping
  the instance and fixing the volume from another host.
- `sshd_config` is validated with `sshd -t` before reload and a backup
  copy is kept beside it (`backup: true`).
- Audit rules reload via `augenrules --load`. If you enable
  `audit_logging_immutable_rules`, rule changes afterwards need a reboot —
  that is the point of the setting, opt in deliberately.

## Drift checks

Run `playbooks/audit.yml` on a schedule (cron/CI with read-only AWS
credentials for inventory). Any `changed` task is drift from baseline.
Pair it with AWS Config / Security Hub for the account-level view —
this repo covers the host, those cover the account.

## Rollback

Every managed file keeps a timestamped backup on the host. To roll back
a role, restore the backup or re-run with the previous variable values;
the roles are idempotent, so re-running converges instead of stacking
changes.
