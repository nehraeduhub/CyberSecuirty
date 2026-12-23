# SOC alert triage and escalation playbook

## Purpose
How a SOC analyst takes an alert from "new" to "closed" or "escalated", the same way every time.

## Triage in five questions
1. **Is it real?** Check the raw event, not only the rule title. Look for a known false-positive pattern: a scanner the team runs, a backup job, an admin during a change window, a trusted network address.
2. **What is affected?** Identify the host, user and data. A domain controller, mail server, firewall, finance system or a privileged account raises the priority by one level.
3. **Is it still happening?** Look for activity in the last hour from the same source IP, user or host. Ongoing activity is P1.
4. **How far did it get?** Map it to MITRE ATT&CK. Reconnaissance or a failed attempt is lower than execution, persistence, credential access, lateral movement or exfiltration.
5. **What else is linked?** Pivot on the IP, user, host, hash and domain across all imported logs for 7 days before the first event.

## Priority
- **P1 (critical)**: confirmed compromise, ransomware, data exfiltration, domain admin misuse, active C2. Act within 15 minutes; inform the incident manager; start the incident response plan.
- **P2 (high)**: likely compromise of one host or account, successful brute force, malware execution blocked late. Act within 1 hour.
- **P3 (medium)**: suspicious but contained (blocked exploit, single phishing mail reported, policy violation). Act within 1 working day.
- **P4 (low)**: informational, scanning from the internet, known false positive. Tune the rule.

## Escalate when
- A privileged account, domain controller or security tool is involved.
- More than one host shows the same indicator.
- Data may have left the network.
- It is a reportable incident under CERT-In Directions (report within 6 hours of noticing).

## Closing an alert
Write: what happened, the evidence, the verdict (true positive / false positive / benign true positive), actions taken, and any rule tuning. A closure note without evidence is not accepted.

## Containment quick actions
- Isolate the host from the network (EDR isolation or switch port shutdown); do not switch it off (memory evidence is lost).
- Disable the account and revoke its sessions and tokens; reset the password from a clean machine.
- Block the IP / domain / hash at firewall, proxy, DNS, mail gateway and EDR.
- Preserve logs first: export the relevant logs before anyone reboots or reimages.
