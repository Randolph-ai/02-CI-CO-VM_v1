# L1-Ticket: SSH-Brute-Force von mehreren Quell-IPs auf test-vm-temp (100)

[← Zurück zur Timeline](../README.md)

**Title:** SSH-Passwortraten auf Konto `opfer` (`test-vm-temp`) von zwei Quell-IPs, erfolglos

**Severity:** Medium
*Begründung: kein erfolgreicher Login, Konto ohne `sudo`-Rechte. Höher als Low, weil die Versuche auf zwei Quellen verteilt sind; mit dieser Begründung wäre auch High vertretbar.*

**Classification:** True Positive (realer Angriffsversuch) – kein Schaden

**MITRE ATT&CK:** T1110.001 – Brute Force: Password Guessing (Taktik: Credential Access)

**Affected Host:** `test-vm-temp` (100), `10.0.30.80`, VLAN 30 – Konto `opfer`

**Source IPs:** `10.0.50.122` und `10.0.50.200` (beide Kali, VLAN 50)

---

## Übungsaufbau (Laborbedingung)

- Auf der Wegwerf-Test-VM 100 wurde die Passwort-Anmeldung **absichtlich**
  geöffnet (`/etc/ssh/sshd_config.d/01-labor.conf`, Vorgehen wie in Timeline 007)
  und ein Testkonto `opfer` ohne `sudo`-Rechte angelegt.
- Kali bekam eine zweite Adresse auf derselben Netzwerkkarte:
  `sudo ip addr add 10.0.50.200/24 dev eth0`. Mit `ssh -b 10.0.50.200 …` wird
  festgelegt, von welcher Adresse der Versuch kommt.
- Die Versuche wurden **von Hand** eingegeben, nicht mit hydra.

Im Labor steckt also **ein** Rechner hinter beiden Adressen. Im Log sieht es aus
wie zwei Quellen – genau das ist der Zweck der Übung.

## Timeline (alle Zeiten UTC, Ortszeit = +1 h)

| Zeit (UTC) | Quell-IP | Ereignis | Versuche |
|---|---|---|---|
| 10:00:42 | `10.0.50.200` | `Failed password for opfer` | 1 |
| 10:01:29 | `10.0.50.200` | `message repeated 2 times` | 2 |
| 10:02:12 | `10.0.50.200` | `Failed password for opfer` | 1 |
| 10:07:14 | `10.0.50.122` | `Failed password for opfer` | 1 |
| 10:07:24 | `10.0.50.122` | `message repeated 2 times` | 2 |

**Summe:** 4 Versuche von `10.0.50.200`, 3 von `10.0.50.122` = **7 Versuche in knapp 7 Minuten** auf dasselbe Konto.

---

## Summary

Das Konto `opfer` wurde per SSH-Passwortraten angegriffen, verteilt auf zwei
Quell-IPs. Alle Versuche schlugen fehl. Eine Regel „5 Fehlversuche **pro
Quell-IP**“ hätte nicht angeschlagen, weil jede Adresse für sich darunter bleibt
(4 und 3). Zählt man dagegen **pro Zielkonto**, sind es 7 Versuche, und das
Muster wird sichtbar.

## Evidence

Auszug aus `/var/log/auth.log` auf VM 100 (gekürzt):

```
Dec 17 10:00:42 ... Failed password for opfer from 10.0.50.200 port 58123 ssh2
Dec 17 10:01:29 ... message repeated 2 times: [ Failed password for opfer from 10.0.50.200 ... ]
Dec 17 10:02:12 ... Failed password for opfer from 10.0.50.200 ...
Dec 17 10:07:14 ... Failed password for opfer from 10.0.50.122 port 48414 ssh2
Dec 17 10:07:24 ... message repeated 2 times: [ Failed password for opfer from 10.0.50.122 ... ]
```

- **Richtig zählen:** Es sind 5 Zeilen, aber 7 Versuche. Der Server fasst gleiche
  Meldungen zu `message repeated 2 times` zusammen. Wer nur Zeilen zählt, kommt
  auf zu wenig.
- **Angriff oder Passwort vergessen?** Ein normaler Benutzer versucht es meist
  von einer Adresse. Zwei Quell-IPs in kurzer Zeit auf dasselbe Konto sprechen
  eher für einen Angriff.

**Grenze der Quelle:** Erste Versuche wurden am Client mit Ctrl+C abgebrochen und
hinterließen nur `Connection closed by … [preauth]`, obwohl die Passwort-Anmeldung
offen war. `[preauth]` allein beweist also nicht, dass der Server gehärtet ist.

## Actions Taken

- Beide Quell-IPs, das Zielkonto und die Zahl der Versuche aus dem `auth.log`
  ermittelt.
- Labor-Öffnung zurückgenommen: `01-labor.conf` gelöscht, `ssh` neu geladen,
  `sshd -T` → `passwordauthentication no` ✅.
- Konto `opfer` samt Home-Verzeichnis gelöscht (`userdel -r`).
- Zweite Adresse auf Kali entfernt, Kontrolle: nur noch `10.0.50.122`.

## Recommendations

- SIEM-Regel zusätzlich **pro Zielkonto** zählen lassen, nicht nur pro Quell-IP
  (z. B. 5 Fehlversuche in 10 Minuten auf dasselbe Konto).
- Im Ernstfall zwei getrennte Maßnahmen: Quell-IPs an der **Firewall** sperren ·
  Konto **auf dem Server** sperren (`passwd -l`). Eine IP-Sperre allein reicht
  nicht, weil der Angreifer die Adresse wechseln kann.
- Konten mit `sudo`-Rechten (hier `ansible`) höher einstufen: gleicher Angriff,
  aber deutlich größerer Schaden bei Erfolg.
- Passwort-Anmeldung dauerhaft aus (wie im Golden Image).

**Status:** Closed – True Positive, erfolglos, Laborumgebung zurückgebaut.

---

## Vergleich der drei S3-Übungen

| Timeline | Angriff | Warum er schwer auffällt |
|---|---|---|
| [006](2026-12-11_s3-ssh-bruteforce.md) | hydra auf `root`, gehärteter Server | nur `[preauth]`, kein `Failed password` |
| [007](2026-12-12_s3-low-and-slow-bruteforce.md) | low and slow, 1 Versuch/Minute | bleibt unter der Schwelle **pro Minute** |
| 008 | zwei Quell-IPs | bleibt unter der Schwelle **pro Quell-IP** |

---

[← Zurück zur Timeline](../README.md)
