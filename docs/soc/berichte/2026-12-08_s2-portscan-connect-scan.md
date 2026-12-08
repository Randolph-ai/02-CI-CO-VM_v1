# Incident-Ticket: Portscan (Connect-Scan) von Kali auf web-server-prod (S2)

> [← Zurück zur Timeline](../README.md)

**Übung 005 · Block 1.3 „S2 Portscan abschließen“ · ③ Scan mit anderer Option**
Scan und Auswertung: 08.12.2026 · Analyst: Randolph (L1) · Host: web-server-prod

In dieser Übung wiederholt die Kali-VM den Portscan aus Übung
[004](2026-12-06_s2-portscan.md), diesmal als **Connect-Scan** (`nmap -sT`).
Anders als der SYN-Scan baut er bei offenen Ports den **vollständigen
TCP-Handshake** auf. Leitfrage: **Hinterlässt ein vollständiger Handshake
eine Spur in den Logs des Web-Servers?**

---

## Ticket

| Feld | Inhalt |
|---|---|
| **Title** | Portscan (Connect-Scan) von 10.0.50.122 auf web-server-prod |
| **Severity** | Low – Aufklärung (Reconnaissance) ohne Login-Versuch. Der Scan zeigt dem Angreifer die offenen Türen (22, 80). |
| **Classification** | True Positive – Portscan im Mitschnitt belegt (geplante Übung in der eigenen Cyber Range) |
| **MITRE ATT&CK** | T1046 (Network Service Discovery) |
| **Affected Host** | web-server-prod, 10.0.30.101 (VLAN 30) |
| **Source IP** | 10.0.50.122 (Kali, VLAN 50) |
| **Status** | closed (Übung) |

### Ablauf

| Schritt | Rechner | Was |
|---|---|---|
| 1 | web-server-prod | Vorher-Zustand: `auth.log` enthält keine Einträge von 10.0.50.122 (nur eigene `sudo`-Suchen) |
| 2 | web-server-prod | `sudo tcpdump -i any -w ~/s2-portscan-sT.pcap host 10.0.50.122` – Aufnahme nur des Verkehrs von/zu Kali |
| 3 | Kali | `nmap -sT 10.0.30.101` – Connect-Scan (kein `sudo` nötig), 08.12.2026 00:38 UTC, Dauer 5,49 s |
| 4 | web-server-prod | Aufnahme beendet: **2028 Pakete** · Logs geprüft (siehe Evidence) |
| 5 | Laptop | Mitschnitt über den Admin-Server kopiert, Auswertung in Wireshark |

### Summary

Am 08.12.2026 um 00:38 UTC scannte die Kali-VM **10.0.50.122** den Web-Server
**10.0.30.101** mit einem Connect-Scan. Ergebnis wie beim SYN-Scan: **22 (SSH)
und 80 (HTTP) open**, **443 closed**, **997 filtered**. Im Mitschnitt ist bei
Port 22 der **vollständige Handshake** zu sehen – danach beendet **Kali** die
Verbindung sofort mit `RST`, in weniger als einer Millisekunde. Weil kein
Login-Versuch stattfindet, steht der Scan **weder im `auth.log` noch im
SSH-Journal**. Nur der Netzwerkverkehr zeigt ihn.

### Evidence

| # | Frage | Quelle / Befehl | Ergebnis |
|---|---|---|---|
| 1 | Spur im `auth.log`? | `sudo grep "10.0.50.122" /var/log/auth.log \| grep -v "sudo:"` | **keine Zeile** |
| 2 | Spur im SSH-Journal? | `sudo journalctl -u ssh --since "00:37" --until "00:40"` | **No entries** |
| 3 | Was passiert an Port 22? | Wireshark: `tcp.port == 22` | 4 Pakete, siehe unten |

**Port 22 im Mitschnitt (Filter `tcp.port == 22`):**

| Paket | Von → An | Flags | Bedeutung |
|---|---|---|---|
| 54 | Kali → Web-Server | `SYN` | „Ich will verbinden“ |
| 58 | Web-Server → Kali | `SYN, ACK` | „Port offen“ |
| 60 | Kali → Web-Server | `ACK` | Handshake **vollständig** |
| 61 | **Kali** → Web-Server | `RST, ACK` | Kali legt sofort auf |

**Vergleich mit Übung 004:**

| | SYN-Scan `-sS` (004) | Connect-Scan `-sT` (005) |
|---|---|---|
| Ablauf an offenem Port | `SYN` → `SYN, ACK` → `RST` | `SYN` → `SYN, ACK` → `ACK` → `RST, ACK` |
| Handshake vollständig? | nein | **ja** |
| `sudo` auf Kali nötig? | ja | nein |
| Pakete im Mitschnitt | 2011 | 2028 |
| Spur im `auth.log` | keine | **keine** |
| sichtbar im Mitschnitt | ja | ja |

**Hinweis zur Methode:** Eine Suche nur nach der IP trifft auch die eigenen
Suchbefehle, denn `sudo` schreibt den ganzen Befehl (mit IP) ins `auth.log`.
Darum werden die `sudo:`-Zeilen mit `grep -v` herausgefiltert.

### Actions Taken

- Vorher-Zustand im `auth.log` festgehalten.
- Scan mitgeschnitten, zwei Log-Quellen geprüft (`auth.log`, SSH-Journal).
- Handshake an Port 22 in Wireshark belegt und mit Übung 004 verglichen.
- Keine Eindämmung nötig (eigene Übung, kein Zugriff).

### Recommendations

1. **Netz-Sensor einsetzen:** Beide Scan-Arten sind auf dem Host unsichtbar. Ein Sensor wie **Suricata** sieht den Verkehr und kann Portscans selbst melden.
2. **Port 443 im Golden Image schließen** (wie in 004) – Firewall-Regeln pro Rolle per Packer.
3. **VLAN-Regel schärfen** (wie in 004): Kali erreicht jeden Port im Server-VLAN.
4. **Nächste Übung S3:** Port 22 ist offen – ein echter Login-Versuch (SSH-Brute-Force) **würde** im `auth.log` stehen.

---

## Lernpunkt dieser Übung

**Ein vollständiger Handshake ist noch kein Login.** Der Connect-Scan baut die
Verbindung auf und reißt sie sofort wieder ab – der SSH-Dienst hat nichts zu
melden. **Portscans sieht man im Netz, nicht im Host-Log.**

> [← Zurück zur Timeline](../README.md)
