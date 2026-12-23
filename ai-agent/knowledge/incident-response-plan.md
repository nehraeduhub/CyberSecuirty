# Incident response plan (IR planner)

## Phases (NIST SP 800-61 aligned)
1. **Preparation**: contact list, on-call rota, evidence kit, log retention (CERT-In: 180 days), clocks synchronised to NTP, tested backups, playbooks.
2. **Detection and analysis**: confirm the incident, classify its type and severity, define scope (hosts, accounts, data), start the incident log (who did what, when, UTC times).
3. **Containment**: short term (isolate hosts, disable accounts, block indicators) then long term (rebuild, segment, extra monitoring). Preserve evidence before changing systems.
4. **Eradication**: remove malware, persistence (services, scheduled tasks, Run keys, WMI, new accounts, GPO changes), close the entry point (patch, MFA, firewall rule).
5. **Recovery**: restore from known-good backups, reset credentials (including KRBTGT twice for a domain compromise), monitor closely for 30 days.
6. **Post-incident**: lessons learned within 2 weeks, root cause, timeline, what worked, what to change; update policy and detection rules.

## Roles
- Incident manager: decisions, priorities, communication with management.
- Technical lead: analysis, containment, eradication.
- Forensic examiner: evidence collection, chain of custody, timeline.
- Communications / legal: CERT-In reporting, regulators, users, media.
- System owners: execute changes on their systems.

## Severity
- **Critical**: domain-wide compromise, ransomware, loss of critical service, large data breach.
- **High**: compromise of a server or privileged account, confirmed data theft from one system.
- **Medium**: one workstation compromised, contained malware, successful phishing without spread.
- **Low**: attempted attacks, policy violations.

## Reporting
- CERT-In: report within 6 hours of noticing a reportable incident (incident@cert-in.org.in), with the incident type, affected systems, indicators and actions taken.
- Internal: management briefing at start, every 24 hours for critical incidents, and at closure.

## Evidence and chain of custody
Record for each item: what, from where, who collected it, when (UTC), how (tool and command), SHA-256 hash, where it is stored. Work only on copies.

## Communication rules
Use an out-of-band channel if the mail or domain may be compromised. Share indicators on a need-to-know basis. Never contact the attacker.
