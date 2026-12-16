"""Synthetic domain-compromise scenario written as real .evtx files (see evtx_writer)."""
from datetime import datetime, timedelta

import evtx_writer as w

DC = "DC01.corp.local"
T0 = datetime(2026, 10, 18, 1, 0, 0)


def t(minutes, seconds=0):
    return (T0 + timedelta(minutes=minutes, seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%S")


def security_events():
    S = lambda eid, ts, **d: w.ev(eid, "Security", DC, ts, **d)
    ev = []
    # 1. password spray from 203.0.113.50 against 12 accounts, then success for jdoe
    for i in range(12):
        ev.append(S(4625, t(0, i * 5), TargetUserName=f"user{i}", IpAddress="203.0.113.50", LogonType="3",
                    Status="0xc000006d", WorkstationName="KALI"))
    for i in range(6):
        ev.append(S(4625, t(2, i), TargetUserName="jdoe", IpAddress="203.0.113.50", LogonType="3", Status="0xc000006a"))
    ev.append(S(4624, t(3), TargetUserName="jdoe", TargetDomainName="CORP", IpAddress="203.0.113.50", LogonType="10",
                AuthenticationPackageName="Negotiate", WorkstationName="KALI"))
    # 2. Kerberoasting: jdoe asks RC4 tickets for 4 service accounts ; AS-REP roast
    for svc in ("svc_sql", "svc_web", "svc_backup", "svc_iis"):
        ev.append(S(4769, t(10), TargetUserName="jdoe@CORP.LOCAL", ServiceName=svc, TicketEncryptionType="0x17",
                    Status="0x0", IpAddress="::ffff:10.0.0.25"))
    ev.append(S(4769, t(10, 30), TargetUserName="alice@CORP.LOCAL", ServiceName="FS01$", TicketEncryptionType="0x12",
                Status="0x0", IpAddress="10.0.0.30"))
    ev.append(S(4768, t(11), TargetUserName="legacy_app", PreAuthType="0", Status="0x0", IpAddress="10.0.0.25"))
    # 3. lateral movement: svc_sql network logons to 6 hosts within 20 minutes
    for i in range(6):
        ev.append(w.ev(4624, "Security", f"SRV{i:02d}.corp.local", t(20 + i * 3), TargetUserName="svc_sql",
                       LogonType="3", IpAddress="10.0.0.25", AuthenticationPackageName="NTLM", KeyLength="0"))
    ev.append(S(4624, t(25), TargetUserName="svc_sql", LogonType="9", LogonProcessName="seclogo",
                IpAddress="::1", AuthenticationPackageName="Negotiate"))
    # 4. privilege escalation + persistence
    ev.append(S(4728, t(30), TargetUserName="Domain Admins", MemberName="CN=svc_sql,OU=Service,DC=corp,DC=local",
                SubjectUserName="svc_sql"))
    ev.append(S(4720, t(31), TargetUserName="helpdesk2", SubjectUserName="svc_sql"))
    ev.append(S(4698, t(32), SubjectUserName="svc_sql", TaskName="\\Updater",
                TaskContent="<Task><Actions><Exec><Command>powershell.exe</Command><Arguments>-nop -w hidden -enc "
                            "SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoAZQBjAHQAIABOAGUAdAAuAFcAZQBiAEMAbABpAGUAbgB0ACkA</Arguments>"
                            "</Exec></Actions></Task>"))
    # 5. DCSync by a user account (and a normal DC replication that must NOT alert)
    ev.append(S(4662, t(40), SubjectUserName="svc_sql", ObjectName="%{c3a8b7a2-1111-2222-3333-444455556666}",
                Properties="%%7688 {1131f6aa-9c07-11d1-f79f-00c04fc2dcd2} {1131f6ad-9c07-11d1-f79f-00c04fc2dcd2}"))
    ev.append(S(4662, t(40, 5), SubjectUserName="DC02$", ObjectName="%{c3a8b7a2-1111-2222-3333-444455556666}",
                Properties="%%7688 {1131f6ad-9c07-11d1-f79f-00c04fc2dcd2}"))
    ev.append(S(5136, t(41), SubjectUserName="svc_sql", ObjectDN="CN=AdminSDHolder,CN=System,DC=corp,DC=local",
                AttributeLDAPDisplayName="nTSecurityDescriptor", AttributeValue="O:DAG:DAD:(A;;GA;;;S-1-5-21-1-2-3-1105)"))
    # 6. evasion
    ev.append(S(1102, t(50), SubjectUserName="svc_sql"))
    # benign noise
    for i in range(20):
        ev.append(S(4624, t(5 + i), TargetUserName="alice", LogonType="2", IpAddress="127.0.0.1"))
    ev.sort(key=lambda e: e["ts"])
    return ev


def system_events():
    return [w.ev(7045, "System", "SRV03.corp.local", t(22), provider="Service Control Manager",
                 ServiceName="PSEXESVC", ImagePath="%SystemRoot%\\PSEXESVC.exe", AccountName="LocalSystem"),
            w.ev(7045, "System", "SRV03.corp.local", t(23), provider="Service Control Manager",
                 ServiceName="Spooler2", ImagePath="C:\\Windows\\System32\\spoolsv.exe", AccountName="LocalSystem"),
            w.ev(104, "System", DC, t(51), provider="Microsoft-Windows-Eventlog", SubjectUserName="svc_sql", Channel="System")]


def sysmon_events():
    s = lambda eid, ts, **d: w.ev(eid, "Microsoft-Windows-Sysmon/Operational", "SRV03.corp.local", ts,
                                  provider="Microsoft-Windows-Sysmon", **d)
    return [s(10, t(24), SourceImage="C:\\Users\\Public\\x.exe", TargetImage="C:\\Windows\\system32\\lsass.exe",
              GrantedAccess="0x1010", SourceUser="CORP\\svc_sql"),
            s(10, t(24, 5), SourceImage="C:\\Windows\\system32\\svchost.exe", TargetImage="C:\\Windows\\system32\\lsass.exe",
              GrantedAccess="0x1010"),
            s(1, t(26), Image="C:\\Windows\\System32\\ntdsutil.exe",
              CommandLine="ntdsutil \"ac i ntds\" \"ifm\" \"create full c:\\temp\\x\" q q", User="CORP\\svc_sql",
              ParentImage="C:\\Windows\\System32\\cmd.exe"),
            s(1, t(15), Image="C:\\Windows\\System32\\net.exe", CommandLine="net group \"domain admins\" /domain",
              User="CORP\\jdoe")]


def write_all(folder):
    from pathlib import Path
    folder = Path(folder)
    return [w.write(folder / "Security.evtx", security_events()),
            w.write(folder / "System.evtx", system_events()),
            w.write(folder / "Sysmon.evtx", sysmon_events())]
