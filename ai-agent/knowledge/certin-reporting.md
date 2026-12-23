# CERT-In incident reporting and compliance (summary)

Summary of the CERT-In Directions under section 70B(6) of the IT Act, dated 28 April 2022, as commonly applied. Check the official text from cert-in.org.in (it can be downloaded as a knowledge pack) for the exact wording.

## Must do
- **Report within 6 hours** of noticing, or being told of, a reportable cyber incident. Send to incident@cert-in.org.in (formats and details on the CERT-In website).
- **Keep logs of all ICT systems for 180 days**, securely and within Indian jurisdiction, and give them to CERT-In when asked.
- **Synchronise clocks** of all ICT systems to the NTP servers of the National Informatics Centre (NIC) or the National Physical Laboratory (NPL), or to servers traceable to them.
- **Name a point of contact** for CERT-In and keep the details up to date.
- Provide information and assistance to CERT-In when directed.

## Reportable incidents include
Targeted scanning or probing of critical networks; compromise of critical systems or information; unauthorised access to IT systems or data; website defacement or malicious code on websites; malicious code attacks (virus, worm, trojan, bots, spyware, ransomware, cryptominers); attacks on servers (database, mail, DNS) and network devices (routers); identity theft, spoofing and phishing; denial of service and DDoS; attacks on critical infrastructure, SCADA / OT and wireless networks; attacks on e-governance, e-commerce and application systems; data breach and data leak; attacks on IoT devices; attacks or incidents affecting digital payment systems; attacks through malicious mobile apps; fake mobile apps; unauthorised access to social media accounts; attacks or malicious activity affecting cloud systems; attacks on AI / ML systems, Big Data, blockchain, virtual assets, robotics and 3D/4D printing systems; attacks on drones.

## What to put in the report
Organisation and contact, time of occurrence and of detection, incident type, affected systems (IP, host, OS, application), indicators (IPs, domains, hashes, URLs), what was observed, impact, actions already taken, and whether help is needed.

## For compromised systems (typical CERT-In recommendations)
Isolate affected systems; preserve logs and images; reset all credentials used on the system; check for persistence and new accounts; patch the exploited vulnerability; block shared indicators at perimeter, DNS, proxy and EDR; scan the whole network for the same indicators; enable MFA for remote and privileged access; review firewall rules and close unused ports; keep monitoring and report status back to CERT-In.
