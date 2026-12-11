# L1-Ticket: SSH-Brute-Force auf 1001 (root)

[← Zurück zur Timeline](../README.md)

**Title:** SSH-Anmeldeversuche als `root` auf `web-server-prod` (1001), serverseitig abgewiesen

**Severity:** Low
*Begründung: Angriff erfolglos, bereits vor der Authentifizierung abgewiesen; keine Massen-Versuche, kein Zugriff.*

**Classification:** True Positive (realer Angriffsversuch) – kein Schaden

**MITRE ATT&CK:** T1110.001 – Brute Force: Password Guessing (Taktik: Credential Access)

**Affected Host:** `web-server-prod` (1001), `10.0.30.101`, VLAN 30

**Source IP:** `10.0.50.122` (Kali, VLAN 50)

---

## Timeline (alle Zeiten UTC – Logs auf 1001 laufen in UTC)

| Zeit (UTC) | Ereignis | Beleg (`auth.log`) |
|---|---|---|
| 11:39:05 | Einzelner SSH-Verbindungsversuch als `root`, vor Anmeldung geschlossen | `Connection closed by authenticating user root 10.0.50.122 port 49090 [preauth]` |
| 11:47:17 | Automatisierter Versuch (hydra, Passwortliste) als `root`, vor Anmeldung getrennt | `Received disconnect … Bye Bye [preauth]` / `Disconnected from authenticating user root 10.0.50.122 port 58120 [preauth]` |

---

## Summary

Von der IP `10.0.50.122` wurde versucht, sich per SSH als Benutzer `root` an
`web-server-prod` (1001) anzumelden – zuerst ein einzelner Versuch, danach ein
automatisierter Lauf mit einer Passwortliste (Werkzeug `hydra`, 5 Passwörter).
Alle Versuche wurden **vor der Authentifizierung** abgewiesen; kein Login kam
zustande. Wer hinter der Quelle steckt, ist aus dem Log nicht ersichtlich –
belegt sind nur Quell-IP und der als Ziel verwendete Benutzer `root`.

## Evidence

`auth.log` auf 1001, gefiltert mit `sudo grep "10.0.50.122" /var/log/auth.log`:

```
Dec 11 11:39:05 web-server-prod sshd[1691]: Connection closed by authenticating user root 10.0.50.122 port 49090 [preauth]
Dec 11 11:47:17 web-server-prod sshd[1697]: Received disconnect from 10.0.50.122 port 58120:11: Bye Bye [preauth]
Dec 11 11:47:17 web-server-prod sshd[1697]: Disconnected from authenticating user root 10.0.50.122 port 58120 [preauth]
```

hydra-Ausgabe auf Kali (zur Einordnung, nicht aus dem Host-Log):

```
[ERROR] target ssh://10.0.30.101:22/ does not support password authentication (method reply 4).
```

**Wichtiger Befund:** Der Brute-Force-Lauf hinterließ **kein** klassisches
`Failed password`-Muster. Grund: 1001 ist gehärtet (`PasswordAuthentication no`,
`PermitRootLogin without-password`). Der Server lehnt die Passwort-Anmeldung
schon im Vorgespräch ab, hydra bricht sofort ab und probiert die Passwörter
gar nicht erst durch. Der Angriff ist dadurch im Host-Log **nur als
abgebrochene Verbindung** sichtbar, nicht als Rateserie.

## Actions Taken

- Angriff auf eigener Cyber Range ausgelöst (Kali → 1001), Host-Log live
  mitgelesen (`tail -f`), relevante Zeilen per `grep` auf die Quell-IP gefiltert.
- Eigene Analysten-Spuren (Schlüssel-Login des Benutzers `ansible` von
  `10.0.10.75`, eigener `sudo`-Aufruf) erkannt und vom Angriff abgegrenzt.

## Recommendations

- Härtung bestätigt wirksam: Passwort-Anmeldung und root-Passwort-Login sind
  abgeschaltet. Beibehalten.
- Für Sichtbarkeit solcher leisen Versuche einen Host-Sensor ergänzen
  (Wazuh / fail2ban), der auch abgebrochene `[preauth]`-Verbindungen zählt und
  bei Häufung Alarm schlägt. → geplant Q2 (Block 2.4 Wazuh).

**Status:** Closed – True Positive, erfolglos, keine Eskalation nötig.

---

[← Zurück zur Timeline](../README.md)
