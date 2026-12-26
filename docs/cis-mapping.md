# CIS Benchmark mapping

Author: Ayomide Olaniran Timothy (@Ayomide9ja)

How each role maps to CIS Benchmark sections (Ubuntu 22.04 / Amazon
Linux 2023 benchmarks; section numbers are close across both). This is
an alignment map, not a claim of full CIS compliance — run a scanner
(CIS-CAT, OpenSCAP, Prowler) for a scored assessment.

| CIS section | Control family | Role | Tag |
|---|---|---|---|
| 1.1–1.4 | Filesystem, updates, banner | `common` | `cis_1` |
| 1.5 | Process hardening (ASLR, core dumps) | `kernel_hardening` | `cis_1` |
| 2.1–2.3 | Remove/disable unused services & clients, time sync | `common` | `cis_2` |
| 3.3 | Network parameters (sysctl) | `kernel_hardening` | `cis_3` |
| 3.4 | Host firewall (default deny) | `host_firewall` | `cis_3` |
| 4.1 | Auditd configuration and rules | `audit_logging` | `cis_4` |
| 5.1 | SSH server configuration | `ssh_hardening` | `cis_5` |
| 5.4 | Password ageing / user defaults | `common` | `cis_5` |

Deliberately out of scope (needs workload-specific decisions): separate
partitions (1.1), bootloader password (1.4.1), mandatory access control
enforcement mode (1.6), log forwarding to a central collector (4.2),
and account lockout policy (5.3). Each is a small role addition once the
workload owner decides.
