# Befund-Ticket: DB-Server db-server-prod (1010) ohne Root-Login-Sperre – gefunden, behoben, nachgewiesen

[← Zurück zur Timeline](../README.md)

**Title:** Root-Login per SSH mit Schlüssel erlaubt auf `db-server-prod`

**Severity:** Medium
*Begründung: produktiver Server, Abweichung von der eigenen Härtung. Der Passwort-Login war gesperrt, ein Angreifer hätte also einen passenden privaten Schlüssel gebraucht. Kein Hinweis auf Ausnutzung bekannt, die alten Logs wurden darauf nicht gezielt durchsucht.*

**Classification:** Fehlkonfiguration (Befund aus eigener Prüfung) – kein Alarm, kein Angriff

**MITRE ATT&CK:** T1021.004 – Remote Services: SSH
*Vorbeugend zugeordnet: die Technik, die durch die Lücke erleichtert worden wäre. Sie wurde nicht beobachtet.*

**Affected Host:** `db-server-prod` (1010), `10.0.30.102`, VLAN 30

**Source IP:** keine (kein Angriff). Nachweistest vom Verwaltungsserver `10.0.10.75`

---

## Der Kreislauf in drei Schritten

| Schritt | Rolle | Was | Datum |
|---|---|---|---|
| 1. Befund | SOC | Lücke beim Prüfen der SSH-Einstellungen gefunden | 20.12.2026 |
| 2. Härtung | IaC | Sperre per Ansible ergänzt, über Pull Request #28 ausgerollt | 22.12.2026 |
| 3. Nachweis | SOC | Root-Login versucht, Abweisung im `auth.log` belegt | 22.12.2026 |

## Timeline (alle Zeiten UTC, Ortszeit = +1 h)

| Zeit (UTC) | Ereignis | Ergebnis |
|---|---|---|
| 20.12., ca. 09:55 | `sshd -T` auf dem DB-Server | `permitrootlogin without-password` → Befund |
| 22.12., 11:35 | Commit `e05d7a3`, danach PR #28 | Aufgabe in PLAY 2 ergänzt |
| 22.12., vor 12:02 | Pipeline-Lauf im Pull Request | Sperre auf dem DB-Server aktiv |
| 22.12., 12:02:11 | SSH als `root` mit passendem Schlüssel | `ROOT LOGIN REFUSED` |
| 22.12., 12:07 | Merge von PR #28, danach Lauf auf `main` | `changed=0`, keine weitere Änderung nötig |

---

## Summary

Nach dem Angriffstest auf die gehärtete Test-VM ([009](2026-12-19_ssh-bruteforce-gehaertete-vm.md))
wurde geprüft, ob dieselbe Härtung auch auf dem DB-Server gilt. Sie galt dort nur
zur Hälfte: Der Passwort-Login war gesperrt, der Root-Login **mit Schlüssel** aber
erlaubt. Die Sperre wurde per Ansible ergänzt. Ein Root-Login mit passendem
Schlüssel wird seitdem abgewiesen.

## Ursache

- Der DB-Server wurde aus dem **alten Golden Image (2000)** geklont, das die
  Root-Sperre noch nicht enthielt. Eine VM ist eine Kopie: Was Packer später in ein
  **neues** Image einbaut, kommt auf laufenden Servern nicht an.
- Die Ansible-Aufgabe gab es bereits, aber nur in PLAY 1 (Web-Server). In PLAY 2
  (DB-Server) fehlte sie.

## Behebung

Neue Aufgabe in [`ansible/playbook.yml`](../../../ansible/playbook.yml), PLAY 2,
dazu ein Handler, der SSH neu lädt:

```yaml
    - name: Root-Login per SSH verbieten
      copy:
        content: "PermitRootLogin no\n"
        dest: /etc/ssh/sshd_config.d/10-hardening.conf
        owner: root
        group: root
        mode: '0644'
      notify: SSH neu laden
```

## Evidence

**Wirksame Einstellung** (`sudo sshd -T`):

| Einstellung | Vorher (20.12.) | Nachher (22.12.) |
|---|---|---|
| `permitrootlogin` | `without-password` (Schlüssel erlaubt) | `no` |
| `passwordauthentication` | `no` | `no` |

**Login-Versuche vom Verwaltungsserver, derselbe Schlüssel:**

| Konto | Ergebnis |
|---|---|
| `root` | `Permission denied (publickey)` |
| `ansible` | Login erfolgreich (Gegentest: der Schlüssel funktioniert) |

**`auth.log` auf dem DB-Server** (gekürzt, zwei Zeilen = **ein** Versuch):

```
12:02:11 … ROOT LOGIN REFUSED FROM 10.0.10.75 port 32782
```

**Pipeline:** Der eigene Checkov-Check `CKV_ANSIBLE_CUSTOM_2` meldet 3 passed,
0 failed. Er stoppt die Pipeline, wenn in dieser Aufgabe nicht `PermitRootLogin no` steht.

**Was beweist was?**

- `sshd -T` belegt die **Einstellung**, der Login-Versuch belegt die **Wirkung**.
- `ROOT LOGIN REFUSED` erscheint erst, **nachdem** der Schlüssel gepasst hat. Bei
  `root` war also ein passender öffentlicher Schlüssel hinterlegt.
- **Grenze:** Vor der Änderung wurde kein Root-Login versucht. Dass er tatsächlich
  gelungen wäre, ist deshalb nicht belegt.

## Actions Taken

- Einstellungen auf dem DB-Server gelesen, Ursache im Playbook gefunden.
- Sperre über Branch, Trockenlauf und Pull Request ausgerollt, nicht von Hand.
- Wirkung am Server, von außen und im Log geprüft.

## Recommendations

- Nach jeder neuen Härtung im Golden Image prüfen, ob die **laufenden** Server sie
  auch haben: **Packer** für alles, was noch gebaut wird, **Ansible** für alles, was
  schon läuft.
- PLAY 3 (Prüfung der Test-VM) um den Root-Login erweitern, am besten über `sshd -T`.
- Den hinterlegten Schlüssel bei `root` prüfen und entfernen, wenn er nicht
  gebraucht wird.

**Status:** Closed – Fehlkonfiguration behoben, Wirkung nachgewiesen.

---

[← Zurück zur Timeline](../README.md)
