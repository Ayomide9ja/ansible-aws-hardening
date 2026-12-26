# Author: Ayomide Olaniran Timothy (@Ayomide9ja)
"""CIS tags used in tasks are documented, and documented tags exist."""
import re

from conftest import ROOT, ROLES


def test_cis_tags_documented_and_used():
    doc = (ROOT / "docs/cis-mapping.md").read_text()
    documented = set(re.findall(r"cis_\d", doc))
    used = set()
    for role in ROLES:
        used |= set(re.findall(r"cis_\d", (ROOT / "roles" / role / "tasks/main.yml").read_text()))
    assert used, "no CIS tags found in role tasks"
    assert used <= documented, f"undocumented CIS tags: {used - documented}"
    assert documented <= used, f"documented but unused CIS tags: {documented - used}"
