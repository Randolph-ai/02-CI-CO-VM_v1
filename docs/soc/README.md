# Cyber Range – Timeline der Übungen

> [← Zurück zur README](../../README.md#-cyber-range)

**Cyber Range – das Übungsgelände für Angriff und Abwehr.** Hier steht jede
Übung in der eigenen Cyber Range, nummeriert und in zeitlicher Reihenfolge.
Jede Übung wird aus Sicht eines SOC-Analysten (L1) ausgewertet und als
Incident-Ticket dokumentiert – mit MITRE-ATT&CK-Zuordnung.

**Lernweg:** Jeder Themenblock wird mindestens **dreimal** geübt –
① vorgezeigt · ② selbst geführt mit Hilfe · ③ allein – erst danach gilt er
als sicher beherrscht.

## Timeline

| Nr | Datum | Block | Was geübt | Bericht | Status |
|---|---|---|---|---|---|
| 001 | 01.11.2026 | Admin-Aktion im Server finden · ① vorgezeigt | Admin installiert `nmap` auf web-server-prod und entfernt es wieder; Spuren in drei Logs gefunden | [Bericht](berichte/2026-11-01_admin-installiert-tool.md) | ✅ |
| 002 | 06.11.2026 | Admin-Aktion im Server finden · ② selbst geführt | Gleiche Übung mit `socat`; Untersuchung selbst geführt, Ticket mit ATT&CK-Zeile | [Bericht](berichte/2026-11-06_admin-installiert-tool-socat.md) | ✅ |
| 003 | 07.11.2026 | Admin-Aktion im Server finden · ③ allein | `chisel` per `curl` installiert (an `apt` vorbei) – Spur nur in `auth.log`, nicht in `apt/history.log`/`dpkg.log`; zeigt die Lücke der apt-Erkennung; Ticket mit ATT&CK-Zeile, Login per `gh run list` geklärt | [Bericht](berichte/2026-11-07_curl-chisel-ohne-apt.md) | ✅ |
| 004 | 06.12.2026 | S2 Portscan abschließen · ① Wireshark-Filter | SYN-Scan Kali → web-server-prod (Mitschnitt vom 28.10.) in Wireshark ausgewertet: 2000 Anklopf-Pakete in ca. 5 s; 22/80 open, 443 closed (Firewall lässt unnötig durch), 997 filtered; nmap-Ergebnis im Mitschnitt belegt | [Bericht](berichte/2026-12-06_s2-portscan.md) | ✅ |
| 005 | 08.12.2026 | S2 Portscan abschließen · ③ andere Scan-Option | Connect-Scan (`nmap -sT`) statt SYN-Scan: vollständiger Handshake an Port 22 im Mitschnitt belegt, Kali legt sofort mit `RST` auf; keine Spur in `auth.log` und SSH-Journal → Portscans sieht man im Netz, nicht im Host-Log | [Bericht](berichte/2026-12-08_s2-portscan-connect-scan.md) | ✅ |
| 006 | 11.12.2026 | S3 SSH-Brute-Force echt · ① vorgezeigt | Kali greift web-server-prod per SSH-Brute-Force als `root` an (hydra, Passwortliste); Server weist vor der Authentifizierung ab (`PasswordAuthentication no`) – nur `[preauth]`-Spuren im `auth.log`, kein `Failed password`; Ticket mit ATT&CK T1110.001 | [Bericht](berichte/2026-12-11_s3-ssh-bruteforce.md) | ✅ |
| 007 | 12.12.2026 | S3 SSH-Brute-Force · ② langsamer Angriff | Test-VM 100 für die Übung auf Passwort-Login geöffnet; hydra erst schnell (`-t 4`), dann low and slow (`-t 1 -c 60`, 1 Versuch/Minute) gegen Konto `opfer` → `Accepted password` nach 4 Fehlversuchen; Regel „5 in 1 Minute“ hätte nicht angeschlagen, das `auth.log` zeigt das Muster trotzdem; Severity High, T1110.001; danach zurückgebaut | [Bericht](berichte/2026-12-12_s3-low-and-slow-bruteforce.md) | ✅ |
| 008 | 17.12.2026 | S3 SSH-Brute-Force · ③ mehrere Quell-IPs | Passwortraten auf Konto `opfer` (Test-VM 100), verteilt auf zwei Quell-IPs (zweite Adresse per `ip addr add`, `ssh -b`); 7 Fehlversuche, kein Login; Regel „5 pro Quell-IP“ hätte nicht angeschlagen (4 + 3), pro Zielkonto gezählt wird das Muster sichtbar; Severity Medium, T1110.001; danach zurückgebaut | [Bericht](berichte/2026-12-17_s3-bruteforce-mehrere-quell-ips.md) | ✅ |
| 009 | 19.12.2026 | IaC-Brücke SSH-Härtung · Angriff auf gehärtete VM | Brute-Force von Kali auf Test-VM 100 wiederholt, diesmal ohne vorher etwas zu öffnen: hydra bricht ab, kein `Failed password`; root wird selbst mit gültigem Schlüssel abgewiesen (`ROOT LOGIN REFUSED`); Vorher/Nachher-Vergleich zu 007/008, Einstellung per `sshd -T` belegt; Severity Low, T1110.001 | [Bericht](berichte/2026-12-19_ssh-bruteforce-gehaertete-vm.md) | ✅ |
| 010 | 22.12.2026 | IaC-Brücke SSH-Härtung · Befund → Härtung → Nachweis | Beim Prüfen gefunden (20.12.): Auf db-server-prod war Root-Login mit Schlüssel noch erlaubt, weil er aus dem alten Golden Image stammt; Sperre per Ansible über PR #28 ausgerollt; Root-Login mit passendem Schlüssel danach abgewiesen (`ROOT LOGIN REFUSED`), Einstellung per `sshd -T` belegt; Fehlkonfiguration, Severity Medium | [Bericht](berichte/2026-12-22_befund-db-server-root-sperre.md) | ✅ |

**Legende:** ✅ abgeschlossen · 🔄 läuft · 🔁 wird wiederholt

## Regeln der Cyber Range

- Angriffe nur gegen **eigene VMs** im eigenen Netz.
- Keine Mitschnitte (`.pcap`), Passwörter oder Schlüssel im Repo; Log-Auszüge nur kurz.
