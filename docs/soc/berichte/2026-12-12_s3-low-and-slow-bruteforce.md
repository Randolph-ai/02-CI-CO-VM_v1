# L1-Ticket: Low-and-Slow-SSH-Brute-Force auf test-vm-temp (100)

[← Zurück zur Timeline](../README.md)

**Title:** Erfolgreicher SSH-Passwort-Brute-Force auf Konto `opfer` (`test-vm-temp`), langsam unter der Alarmschwelle

**Severity:** High
*Begründung: Konto nachweislich kompromittiert (`Accepted password`, Sitzung geöffnet). Nicht Critical, weil `opfer` keine `sudo`-Rechte hat und keine Folgeaktionen belegt sind.*

**Classification:** True Positive (erfolgreicher Angriff)

**MITRE ATT&CK:** T1110.001 – Brute Force: Password Guessing (Taktik: Credential Access)

**Affected Host:** `test-vm-temp` (100), `10.0.30.60`, VLAN 30 – Konto `opfer`

**Source IP:** `10.0.50.122` (Kali, VLAN 50)

---

## Übungsaufbau (Laborbedingung)

1001 ist so gehärtet, dass ein Passwort-Brute-Force im Log fast unsichtbar
bleibt (Timeline 006). Für diese Übung wurde auf der Wegwerf-Test-VM 100 die
Passwort-Anmeldung **absichtlich** geöffnet:

- Testkonto `opfer` mit schwachem Passwort angelegt (`useradd`, `chpasswd`).
- Zusatzdatei `/etc/ssh/sshd_config.d/01-labor.conf` mit
  `PasswordAuthentication yes` – wird vor `60-cloudimg-settings.conf` und der
  Hauptdatei gelesen, **der erste Wert gewinnt**. Hauptdatei nicht verändert.
- Geprüft mit `sudo sshd -T | grep passwordauthentication` → `yes`.
  (`grep` zeigt, was in den Dateien steht – `sshd -T` zeigt, was gilt.)

## Timeline (alle Zeiten UTC – Kali zeigt Ortszeit, also +1 h)

| Zeit (UTC) | Ereignis | Beleg |
|---|---|---|
| 07:14:00–07:14:01 | **Schneller** Lauf (hydra `-t 4`, 4 Versuche parallel): Fehlversuche aus mehreren Quell-Ports, dann Erfolg | `auth.log`: `Failed password for opfer …`, `Accepted password for opfer …`, `session opened` |
| 07:18 | Einzelner Fehlversuch aus einem abgebrochenen Lauf | `auth.log`: `Failed password` – fällt aus dem Minutentakt |
| 07:19:10–07:22 | **Langsamer** Lauf (hydra `-t 1 -c 60`, Start 08:18:57 Ortszeit): je **ein** Fehlversuch pro Minute | `auth.log`: 4× `Failed password for opfer from 10.0.50.122` |
| 07:23:11 | Erfolgreiche Anmeldung | `auth.log`: `Accepted password for opfer from 10.0.50.122` |
| 07:23–07:24:11 | Sitzung geöffnet und wieder geschlossen | `auth.log`: `session opened` / `session closed for user opfer` |

---

## Summary

Von `10.0.50.122` wurde das Konto `opfer` per SSH-Passwortraten angegriffen –
zuerst schnell, danach **low and slow** mit einem Versuch pro Minute. Beim
fünften Passwort der Liste war der Angreifer erfolgreich. Eine typische
SIEM-Regel „5 Fehlversuche in 1 Minute“ hätte den langsamen Lauf **nicht**
gemeldet, weil in keiner Minute mehr als ein Versuch lag. Im Host-Log ist das
Muster trotzdem klar zu sehen: gleiche Quelle, gleiches Konto, gleichmäßiger
Takt, am Ende `Accepted`.

## Evidence

- `sudo grep -E "Failed password|Accepted password" /var/log/auth.log | tail -n 8`
  → Fehlversuche im Minutentakt, danach `Accepted password` (Zeiten oben).
  Verschiedene Quell-Ports = jeder Versuch eine eigene Verbindung.
- `sudo grep "opfer" /var/log/auth.log | grep session` → zwei Sitzungen
  (07:14 und 07:23–07:24:11), passend zu den beiden Treffern.
- `who` → zum Prüfzeitpunkt nur `ansible` angemeldet, `opfer` nicht mehr aktiv.
- Zählung gegengeprüft: 5 statt der erwarteten 4 Fehlversuche – der fünfte
  stammt aus einem abgebrochenen Lauf (07:18). Lehre: Der Analyst sieht
  **alle** Versuche, auch verpatzte.

**Grenze der Quelle:** Was in der Sitzung getan wurde, zeigt `auth.log` nicht –
`opfer` hat kein `sudo`, also keine `COMMAND=`-Zeilen. Dafür bräuchte es
`auditd` / Wazuh.

## Actions Taken

- Prüfung auf aktive Sitzung (`who`) – keine.
- Labor-Öffnung zurückgenommen: `01-labor.conf` gelöscht, `ssh` neu geladen,
  `sshd -T` → `passwordauthentication no` ✅.
- Konto `opfer` samt Home-Verzeichnis gelöscht (`userdel -r`).
- VM 100 gestoppt (nicht gelöscht – kein Drift im Terraform-State).

## Recommendations

- Im Ernstfall: Konto sperren, Passwort zurücksetzen, Quell-IP blockieren,
  an L2 eskalieren.
- SIEM-Regel mit **längerem Zeitfenster** ergänzen (z. B. 5 Fehlversuche pro
  Stunde und Quell-IP) – erfasst auch langsame Angriffe.
- Host-Sensor (Wazuh / fail2ban) → geplant Q2 (Block 2.4 Wazuh).
- Passwort-Anmeldung dauerhaft aus (wie im Golden Image ab Template 108).

**Status:** Closed – True Positive, Laborumgebung zurückgebaut.

---

[← Zurück zur Timeline](../README.md)
