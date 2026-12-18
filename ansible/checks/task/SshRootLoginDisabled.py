# =============================================================================
# Datei:    SshRootLoginDisabled.py
# Check-ID: CKV_ANSIBLE_CUSTOM_2
# Autor:    Randolph Bluming (mit Claude, 18.12.2026)
# Projekt:  02-CI-CO-VM_v1 – IaC-Brücke PermitRootLogin (Block 1.5)
#
# Zweck:
#   Prüft copy-Tasks, die eine Datei nach sshd_config.d/ legen (playbook.yml,
#   PLAY 1, "Root-Login per SSH verbieten"). Im Inhalt muss
#   "PermitRootLogin no" stehen, sonst FAILED.
#
# Grenze:
#   Wird der ganze Task gelöscht, gibt es nichts zu prüfen. Das erkennt nur
#   eine Prüfung am laufenden Server (sshd -T).
#
# Ablageort: ansible/checks/task/SshRootLoginDisabled.py
# =============================================================================
from __future__ import annotations
from typing import Any

from checkov.ansible.checks.base_ansible_task_value_check import BaseAnsibleTaskValueCheck
from checkov.common.models.enums import CheckResult, CheckCategories


class SshRootLoginDisabled(BaseAnsibleTaskValueCheck):
    """Prüft, ob die per Ansible verteilte SSH-Konfiguration den Root-Login verbietet."""

    # ===== TEIL 1 + 2: AUSWEIS UND ZUSTÄNDIGKEIT =====
    def __init__(self) -> None:
        super().__init__(
            name="Ensure SSH root login is disabled in deployed sshd config",
            id="CKV_ANSIBLE_CUSTOM_2",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_modules=("ansible.builtin.copy", "copy"),
            missing_block_result=CheckResult.FAILED,
        )

    # Pflichtmethoden der Basisklasse (die Logik steht in scan_conf)
    def get_inspected_key(self) -> str:
        return "content"

    def get_expected_value(self) -> Any:
        return None

    # ===== TEIL 3: URTEIL =====
    def scan_conf(self, conf: dict[str, Any]) -> tuple[CheckResult, dict[str, Any]]:
        dest = str(conf.get("dest", ""))
        content = str(conf.get("content", ""))

        # Schritt 1: Bin ich zuständig? Andere Dateien (z.B. index.html) durchlassen
        if "sshd_config.d" not in dest:
            return CheckResult.PASSED, self.entity_conf

        # Schritt 2: Zeile für Zeile lesen, der erste Wert gewinnt (wie bei sshd)
        for line in content.splitlines():
            words = line.lower().split()
            if words[:1] == ["permitrootlogin"]:
                if words[1:2] == ["no"]:
                    return CheckResult.PASSED, self.entity_conf
                return CheckResult.FAILED, self.entity_conf

        # Keine Zeile gefunden: FAILED (im Zweifel rot)
        return CheckResult.FAILED, self.entity_conf


# Instanz für die automatische Registrierung bei Checkov
check = SshRootLoginDisabled()
