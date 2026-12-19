# L1-Ticket: SSH-Brute-Force auf gehärtete VM test-vm-temp (100) – Vorher/Nachher

[← Zurück zur Timeline](../README.md)

**Title:** SSH-Brute-Force auf Konto `ansible` (`test-vm-temp`), vor der Anmeldung abgewiesen

**Severity:** Low
*Begründung: kein Login, kein einziges Passwort wurde geprüft. Der Server bietet die Passwort-Anmeldung nicht an.*

**Classification:** True Positive (realer Angriffsversuch) – kein Schaden

**MITRE ATT&CK:** T1110.001 – Brute Force: Password Guessing (Taktik: Credential Access)

**Affected Host:** `test-vm-temp` (100), `10.0.30.53`, VLAN 30

**Source IP:** `10.0.50.122` (Kali, VLAN 50)

---

## Übungsaufbau

- VM 100 ist aus dem freigegebenen Golden Image **Template 104** gebaut. Anders
  als in [007](2026-12-12_s3-low-and-slow-bruteforce.md) und
  [008](2026-12-17_s3-bruteforce-mehrere-quell-ips.md) wurde **vorher nichts
  geöffnet**: keine Labor-Datei, kein Testkonto.
- Geprüft werden zwei Schlösser: **Passwort-Login** und **Root-Login**.
- Für das zweite Schloss wird ein **gestohlener Schlüssel** angenommen. Dieser
  Versuch kam vom Verwaltungsserver `10.0.10.75`, weil nur dort ein gültiger
  Schlüssel liegt. Er ist ein Härtungstest und gehört nicht zum Angriff von Kali.

## Timeline (alle Zeiten UTC, Ortszeit = +1 h)

| Zeit (UTC) | Quelle | Ereignis | Ergebnis |
|---|---|---|---|
| 05:55:23 | `10.0.50.122` | einzelner SSH-Versuch als `ansible`, ohne Schlüssel | abgewiesen, keine Passwortabfrage |
| 05:59:07 | `10.0.10.75` | Härtungstest: SSH als `root` **mit** Schlüssel | `ROOT LOGIN REFUSED` |
| danach | `10.0.10.75` | Gegentest: **derselbe** Schlüssel, Konto `ansible` | Login erfolgreich |
| 06:08 | `10.0.50.122` | Brute-Force mit `hydra` (5 Passwörter) auf `ansible` | abgebrochen, kein Passwort geprüft |

---

## Summary

Kali versuchte, sich per Passwortliste als `ansible` anzumelden. Der Server nimmt
nur Schlüssel an, deshalb brach `hydra` ab, bevor ein Passwort geprüft wurde. Auch
der direkte Root-Login wurde abgewiesen, obwohl der verwendete Schlüssel für das
Konto `ansible` funktioniert. Beide Schlösser wirken.

## Evidence

**Schloss 1: Passwort-Login**

```
# Kali, einzelner Versuch
Permission denied (publickey).

# Kali, hydra
[ERROR] target ssh://10.0.30.53:22/ does not support password authentication (method reply 4).

# auth.log auf VM 100 (hydra-Zeilen gekürzt)
Dec 19 05:55:23 test-vm-temp sshd[822]: Connection closed by authenticating user ansible 10.0.50.122 port 45992 [preauth]
Dec 19 06:08 … Received disconnect from 10.0.50.122 … Bye Bye [preauth]
Dec 19 06:08 … Disconnected from authenticating user ansible 10.0.50.122 … [preauth]
```

**Schloss 2: Root-Login**

```
Dec 19 05:59:07 test-vm-temp sshd[830]: ROOT LOGIN REFUSED FROM 10.0.10.75 port 46238
Dec 19 05:59:07 test-vm-temp sshd[830]: ROOT LOGIN REFUSED FROM 10.0.10.75 port 46238 [preauth]
```

Zwei Zeilen, aber **ein** Versuch: Uhrzeit, Prozessnummer und Port sind gleich.

**Wirksame Einstellung** (`sudo sshd -T`):

```
permitrootlogin no
passwordauthentication no
```

**Was beweist was?**

- `Permission denied (publickey)` sagt nur, **dass** abgewiesen wurde. Die Meldung
  war in beiden Fällen gleich, mit und ohne Schlüssel. Das **Warum** steht im
  Server-Log.
- `[preauth]` allein beweist keine Härtung, es entsteht auch bei einem Abbruch
  mit Ctrl+C (siehe 008). Erst `sshd -T` belegt die Einstellung.
- **Kein Login heißt nicht keine Spur:** Die Verbindung kommt zustande, erst die
  Anmeldung scheitert. Deshalb kennt `sshd` Quell-IP und Kontonamen.

## Vorher und nachher

| Schloss | Vorher | Nachher | Eingerichtet durch |
|---|---|---|---|
| **Passwort-Login** | VM 100 am 12. und 17.12., für die Übung geöffnet (`01-labor.conf`): Raten möglich, am 12.12. sogar erfolgreich | keine Passwortabfrage, Raten unmöglich | **Packer**, in `/etc/ssh/sshd_config` |
| **Root-Login** | `web-server-prod` (1001) bis 13.12., SSH-Standard: root **mit Schlüssel** erlaubt | root wird auch mit Schlüssel abgewiesen | **Packer** (Golden Image) und **Ansible** (1001), in `/etc/ssh/sshd_config.d/10-hardening.conf` |

Das „Vorher“ stammt von zwei verschiedenen VMs. Der Passwort-Login ist im
Golden Image immer gesperrt, offen war er nur für die Übungen.

**Folge für den Angreifer:** Eine Passwortliste reicht nicht mehr. Er braucht einen
gestohlenen Schlüssel **und** den Namen eines normalen Kontos.

## Actions Taken

- Angriffsspuren im `auth.log` nach Quell-IP gefiltert, eigene `sudo`-Suchen
  erkannt und herausgelassen.
- Beide Schlösser von außen (Kali, Verwaltungsserver) und am Server (`sshd -T`)
  geprüft, Schlüssel per Gegentest bestätigt.

## Recommendations

- Härtung beibehalten. Der Root-Login im Playbook ist zusätzlich durch einen
  eigenen Checkov-Check abgesichert: Ein `PermitRootLogin yes` stoppt die Pipeline.
- `ROOT LOGIN REFUSED` von einer unbekannten Quelle **nicht** als harmlos
  schließen: In dieser Übung erschien die Zeile bei einem Versuch mit gültigem
  Schlüssel. Verdacht auf Schlüsseldiebstahl prüfen und eskalieren.
- **Restrisiko:** Ein gestohlener Schlüssel öffnet weiterhin das Konto `ansible`.
  Dagegen helfen Schlüsselwechsel und getrennte Schlüssel für Mensch und Pipeline.
- Abgebrochene `[preauth]`-Verbindungen zentral zählen und bei Häufung alarmieren
  (Wazuh, geplant).

**Status:** Closed – True Positive, erfolglos, Härtung wirksam.

---

[← Zurück zur Timeline](../README.md)
