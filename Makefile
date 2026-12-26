# Author: Ayomide Olaniran Timothy (@Ayomide9ja)
.PHONY: test lint syntax audit
test:
	python -m pytest tests/ -q
lint:
	yamllint .
	ansible-lint playbooks/ roles/
syntax:
	ansible-playbook --syntax-check playbooks/site.yml -i inventory/hosts.ini.example
	ansible-playbook --syntax-check playbooks/audit.yml -i inventory/hosts.ini.example
audit:
	ansible-playbook playbooks/audit.yml -i inventory/aws_ec2.yml
