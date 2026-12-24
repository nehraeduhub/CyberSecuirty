<#
.SYNOPSIS
  Forensic triage collector for a suspected compromised Windows system (SOC portal companion).

.DESCRIPTION
  Collects, read-only, into one folder (default C:\TG-Forensics\<HOST>_<UTC time>) and a .zip next to it:
    system    OS, hardware, time zone, uptime, users, sessions, domain membership (domain or workgroup,
              domain controller, Azure AD / hybrid join, GPO result), local admins
    network   IP configuration, routing table, traffic route (tracert to gateway / DNS / chosen target),
              active connections with the owning process, DNS cache, ARP, proxy, VPN, firewall, Wi-Fi, shares, hosts
    software  installed programs (with install date), Store apps, install / uninstall history (MSI events),
              services, drivers, scheduled tasks, autoruns
    activity  downloads (with the web address each file came from), recent files, programs run
              (Prefetch, UserAssist, BAM), PowerShell history, USB devices, running processes with SHA-256
    browsers  history and download databases of Chrome, Edge, Brave, Opera, Vivaldi and Firefox, every user
    eventlogs Security, System, Application, PowerShell, Sysmon, RDP, Defender, Task Scheduler, WMI, BITS,
              firewall, DNS client ... as .evtx
    registry  SYSTEM, SOFTWARE, SAM, SECURITY hives, Amcache, each user's NTUSER.DAT / UsrClass.dat, SRUM
  Every file is hashed (SHA-256) in manifest.json and chain-of-custody.txt. Nothing on the system is changed,
  apart from writing the output folder. Run as Administrator (the EXE / MSI ask for it).

  Import the .zip in the portal: Endpoint Activity -> Import collection (or add it as evidence in Case Builder).

.PARAMETER OutRoot      Folder that receives the collection (default C:\TG-Forensics).
.PARAMETER Destination  Optional UNC path / folder; the finished .zip is also copied there (e.g. \\soc-server\collections).
.PARAMETER CaseRef      Case / ticket reference written into the manifest.
.PARAMETER Examiner     Name of the person collecting (chain of custody). Default: the signed-in user.
.PARAMETER Days         Only export event-log records from the last N days (0 = everything, default).
.PARAMETER TraceTarget  Extra host / IP to trace the route to (in addition to the gateway and DNS servers).
.PARAMETER NoHives      Skip registry hives, Amcache and SRUM (smaller, faster).
.PARAMETER NoZip        Do not create the .zip.
.PARAMETER Quiet        No prompts (for GPO / SCCM / MSI runs).
#>
[CmdletBinding()]
param(
    [string]$OutRoot = "$env:SystemDrive\TG-Forensics",
    [string]$Destination = "",
    [string]$CaseRef = "",
    [string]$Examiner = "",
    [int]$Days = 0,
    [string]$TraceTarget = "",
    [switch]$NoHives,
    [switch]$NoZip,
    [switch]$Quiet
)

$ErrorActionPreference = "Continue"
if ($CaseRef -eq "-") { $CaseRef = "" }          # MSI passes "-" for an empty property
if ($Destination -eq "-") { $Destination = "" }
$ProgressPreference = "SilentlyContinue"
$CollectorVersion = "1.0.0"
$started = (Get-Date).ToUniversalTime()
$hostName = $env:COMPUTERNAME
$stamp = $started.ToString("yyyyMMdd-HHmmss") + "Z"
$root = Join-Path $OutRoot ("{0}_{1}" -f $hostName, $stamp)
$errors = New-Object System.Collections.ArrayList
$steps = New-Object System.Collections.ArrayList

function Test-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    return (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}
$isAdmin = Test-Admin
if (-not $Examiner) { $Examiner = "$env:USERDOMAIN\$env:USERNAME" }

New-Item -ItemType Directory -Force -Path $root | Out-Null
foreach ($d in "system", "network", "software", "activity", "browsers", "eventlogs", "registry", "files") {
    New-Item -ItemType Directory -Force -Path (Join-Path $root $d) | Out-Null
}
$logFile = Join-Path $root "collection.log"

function Log([string]$msg) {
    $line = "{0}  {1}" -f (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm:ss"), $msg
    Add-Content -Path $logFile -Value $line -Encoding UTF8
    if (-not $Quiet) { Write-Host $line }
}

function Step([string]$name, [scriptblock]$block) {
    $t0 = Get-Date
    Log "-> $name"
    try { & $block } catch {
        [void]$errors.Add(@{ step = $name; error = "$($_.Exception.Message)" })
        Log "   ! $name failed: $($_.Exception.Message)"
    }
    [void]$steps.Add(@{ step = $name; seconds = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1) })
}

function Save-Json($obj, [string]$rel) {
    # dictionaries are written as one JSON object, everything else as a JSON array ([] when empty)
    $p = Join-Path $root $rel
    if ($obj -is [System.Collections.IDictionary]) { $json = ConvertTo-Json -InputObject $obj -Depth 5 -Compress }
    else {
        $items = @($obj | Where-Object { $null -ne $_ })
        if ($items.Count -eq 0) { $json = "[]" } else { $json = ConvertTo-Json -InputObject $items -Depth 5 -Compress }
    }
    [IO.File]::WriteAllText($p, $json, (New-Object Text.UTF8Encoding($false)))
}

function Save-Text([string]$text, [string]$rel) {
    [IO.File]::WriteAllText((Join-Path $root $rel), [string]$text, (New-Object Text.UTF8Encoding($false)))
}

function Run([string]$exe, [string]$cmdArgs, [string]$rel) {
    try {
        $out = & cmd.exe /c "$exe $cmdArgs 2>&1"
        Save-Text (($out | Out-String)) $rel
    } catch { [void]$errors.Add(@{ step = "$exe $cmdArgs"; error = "$($_.Exception.Message)" }) }
}

function Copy-Locked([string]$src, [string]$dst) {
    # Normal copy first; locked files (browser DBs, hives) through esentutl (shadow copy when admin).
    New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
    try { Copy-Item -LiteralPath $src -Destination $dst -Force -ErrorAction Stop; return $true } catch { }
    $null = & esentutl.exe /y "$src" /d "$dst" /o 2>&1
    if (Test-Path -LiteralPath $dst) { return $true }
    if ($isAdmin) {
        $null = & esentutl.exe /y "$src" /vss /d "$dst" /o 2>&1
        if (Test-Path -LiteralPath $dst) { return $true }
    }
    [void]$errors.Add(@{ step = "copy"; error = "could not copy $src" })
    return $false
}

function To-Iso($dt) { if ($dt) { try { return ([datetime]$dt).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ") } catch { } } return $null }

function Get-UserProfiles {
    Get-CimInstance Win32_UserProfile -ErrorAction SilentlyContinue |
        Where-Object { -not $_.Special -and $_.LocalPath -and (Test-Path $_.LocalPath) } |
        ForEach-Object {
            $name = Split-Path $_.LocalPath -Leaf
            $acct = $null
            try { $acct = (New-Object Security.Principal.SecurityIdentifier($_.SID)).Translate([Security.Principal.NTAccount]).Value } catch { }
            [pscustomobject]@{ Name = $name; Path = $_.LocalPath; SID = $_.SID; Account = $acct; LastUse = (To-Iso $_.LastUseTime) }
        }
}

if (-not $isAdmin) { Log "WARNING: not running as Administrator - Security log, hives, locked files and some process details will be missing." }
Log "Forensic collector $CollectorVersion on $hostName -> $root"
$profiles = @(Get-UserProfiles)

# ------------------------------------------------------------------ system & domain
Step "System information" {
    $os = Get-CimInstance Win32_OperatingSystem
    $cs = Get-CimInstance Win32_ComputerSystem
    $bios = Get-CimInstance Win32_BIOS
    $tz = Get-TimeZone
    Save-Json ([ordered]@{
        hostname = $hostName; os = $os.Caption; version = $os.Version; build = $os.BuildNumber; arch = $os.OSArchitecture
        install_date = (To-Iso $os.InstallDate); last_boot = (To-Iso $os.LastBootUpTime); local_time = (Get-Date).ToString("o")
        utc_time = $started.ToString("yyyy-MM-ddTHH:mm:ssZ"); timezone = $tz.Id; utc_offset = $tz.BaseUtcOffset.ToString()
        manufacturer = $cs.Manufacturer; model = $cs.Model; serial = $bios.SerialNumber; memory_gb = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
        logged_on_user = $cs.UserName; collector_user = "$env:USERDOMAIN\$env:USERNAME"; admin = $isAdmin
        profiles = $profiles
    }) "system\systeminfo.json"
    Run "systeminfo" "" "system\systeminfo.txt"
    Run "w32tm" "/query /status" "system\time_sync.txt"
}

Step "Domain membership" {
    $cs = Get-CimInstance Win32_ComputerSystem
    $roles = @{ 0 = "Standalone workstation"; 1 = "Member workstation"; 2 = "Standalone server"; 3 = "Member server"; 4 = "Backup domain controller"; 5 = "Primary domain controller" }
    $dsreg = (& dsregcmd.exe /status 2>&1 | Out-String)
    $azure = ($dsreg -match "AzureAdJoined\s*:\s*YES")
    $dc = ""
    if ($cs.PartOfDomain) { $dc = (& nltest.exe /dsgetdc:$($cs.Domain) 2>&1 | Out-String) }
    $state = "Workgroup (not in a domain)"
    if ($cs.PartOfDomain -and $azure) { $state = "Hybrid joined (on-premises domain + Azure AD)" }
    elseif ($cs.PartOfDomain) { $state = "Domain joined" }
    elseif ($azure) { $state = "Azure AD joined (no on-premises domain)" }
    Save-Json ([ordered]@{
        part_of_domain = [bool]$cs.PartOfDomain; domain = $cs.Domain; workgroup = $cs.Workgroup; role = $roles[[int]$cs.DomainRole]
        state = $state; azure_ad_joined = [bool]$azure; logon_server = $env:LOGONSERVER; dns_domain = $env:USERDNSDOMAIN
        domain_controller = $dc.Trim()
    }) "system\domain.json"
    Save-Text $dsreg "system\dsregcmd.txt"
    Run "whoami" "/all" "system\whoami.txt"
    if ($cs.PartOfDomain) {
        Run "gpresult" "/r /scope computer" "system\gpresult.txt"; Run "nltest" "/domain_trusts" "system\trusts.txt"
        Run "nltest" "/sc_verify:$($cs.Domain)" "system\secure_channel.txt"
    }
}

Step "Domain contact history (NETLOGON, network profiles, profile SIDs)" {
    # membership is not contact: 5719 = no DC answered at boot; NetworkList shows every network the PC joined and when
    $nl = Get-WinEvent -FilterHashtable @{ LogName = "System"; ProviderName = "NETLOGON" } -MaxEvents 5000 -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ time = (To-Iso $_.TimeCreated); event_id = $_.Id; message = ($_.Message -replace "\s+", " ").Trim() } }
    Save-Json $nl "system\netlogon_events.json"
    $profiles = Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\NetworkList\Profiles" -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
        $dt = { param($b) if ($b -and $b.Length -ge 16) { try { (Get-Date -Year ([BitConverter]::ToUInt16($b,0)) -Month ([BitConverter]::ToUInt16($b,2)) -Day ([BitConverter]::ToUInt16($b,6)) -Hour ([BitConverter]::ToUInt16($b,8)) -Minute ([BitConverter]::ToUInt16($b,10)) -Second ([BitConverter]::ToUInt16($b,12))).ToString("yyyy-MM-ddTHH:mm:ss") } catch { $null } } }
        [pscustomobject]@{ name = $p.ProfileName; description = $p.Description; category = @{0 = "Public"; 1 = "Private"; 2 = "Domain"}[[int]$p.Category]
            type = @{6 = "Wired"; 23 = "VPN"; 71 = "Wireless"; 243 = "Mobile broadband"}[[int]$p.NameType]
            first_connected = (& $dt $p.DateCreated); last_connected = (& $dt $p.DateLastConnected); guid = $_.PSChildName } }
    Save-Json $profiles "network\network_profiles.json"
    $sids = Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList" -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
        $acct = $null; try { $acct = (New-Object System.Security.Principal.SecurityIdentifier($_.PSChildName)).Translate([System.Security.Principal.NTAccount]).Value } catch { }
        [pscustomobject]@{ sid = $_.PSChildName; profile = $p.ProfileImagePath; account = $acct } }
    Save-Json $sids "system\profile_sids.json"
    foreach ($f in @("$env:SystemRoot\debug\NetSetup.LOG", "$env:SystemRoot\INF\setupapi.dev.log")) {
        if (Test-Path $f) { Copy-Locked $f (Join-Path $root ("system\" + (Split-Path $f -Leaf))) | Out-Null } }
    $tdst = Join-Path $root "files\tasks"
    New-Item -ItemType Directory -Force -Path $tdst | Out-Null
    Get-ChildItem "$env:SystemRoot\System32\Tasks" -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch "\\Tasks\\Microsoft\\" } |
        Select-Object -First 500 | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $tdst (($_.FullName.Substring("$env:SystemRoot\System32\Tasks\".Length)) -replace "[\\/:*?""<>|]", "_")) -ErrorAction SilentlyContinue }
}

Step "Accounts and sessions" {
    $users = Get-LocalUser -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ name = $_.Name; enabled = $_.Enabled; last_logon = (To-Iso $_.LastLogon); password_set = (To-Iso $_.PasswordLastSet); sid = "$($_.SID)"; description = $_.Description } }
    Save-Json $users "system\local_users.json"
    $groups = foreach ($g in "Administrators", "Remote Desktop Users", "Backup Operators", "Remote Management Users") {
        try { Get-LocalGroupMember -Group $g -ErrorAction Stop | ForEach-Object { [pscustomobject]@{ group = $g; member = $_.Name; type = "$($_.ObjectClass)"; source = "$($_.PrincipalSource)" } } } catch { } }
    Save-Json $groups "system\privileged_groups.json"
    Run "query" "user" "system\sessions.txt"
    Run "net" "session" "system\net_sessions.txt"
}

# ------------------------------------------------------------------ network & traffic route
Step "Network configuration and routes" {
    Run "ipconfig" "/all" "network\ipconfig.txt"
    Run "route" "print" "network\route_print.txt"
    Run "arp" "-a" "network\arp.txt"
    Run "netsh" "winhttp show proxy" "network\proxy_winhttp.txt"
    Run "netsh" "advfirewall show allprofiles" "network\firewall_profiles.txt"
    Run "netsh" "wlan show profiles" "network\wifi_profiles.txt"
    Run "net" "share" "network\shares.txt"
    Run "net" "use" "network\mapped_drives.txt"
    $ad = Get-NetIPConfiguration -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ interface = $_.InterfaceAlias; description = $_.InterfaceDescription
            ipv4 = @($_.IPv4Address | ForEach-Object { "$($_.IPAddress)/$($_.PrefixLength)" }); gateway = @($_.IPv4DefaultGateway | ForEach-Object { $_.NextHop })
            dns = @($_.DNSServer | Where-Object { $_.AddressFamily -eq 2 } | ForEach-Object { $_.ServerAddresses }); mac = "$($_.NetAdapter.MacAddress)"; status = "$($_.NetAdapter.Status)" } }
    Save-Json $ad "network\interfaces.json"
    $routes = Get-NetRoute -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ destination = $_.DestinationPrefix; next_hop = $_.NextHop; interface = $_.InterfaceAlias; metric = $_.RouteMetric + $_.InterfaceMetric; protocol = "$($_.Protocol)"; family = "$($_.AddressFamily)" } }
    Save-Json $routes "network\routes.json"
    Copy-Item "$env:SystemRoot\System32\drivers\etc\hosts" (Join-Path $root "network\hosts.txt") -ErrorAction SilentlyContinue
    try { $vpn = @(Get-VpnConnection -AllUserConnection -ErrorAction Stop) + @(Get-VpnConnection -ErrorAction SilentlyContinue)
        Save-Json ($vpn | ForEach-Object { [pscustomobject]@{ name = $_.Name; server = $_.ServerAddress; tunnel = "$($_.TunnelType)"; status = "$($_.ConnectionStatus)"; split_tunnel = $_.SplitTunneling } }) "network\vpn.json" } catch { }
    $ie = Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings" -ErrorAction SilentlyContinue
    if ($ie) { Save-Json ([ordered]@{ user = "$env:USERNAME"; proxy_enable = $ie.ProxyEnable; proxy_server = $ie.ProxyServer; auto_config = $ie.AutoConfigURL; proxy_override = $ie.ProxyOverride }) "network\proxy_user.json" }
}

Step "Traffic route (tracert)" {
    $targets = New-Object System.Collections.ArrayList
    Get-NetIPConfiguration -ErrorAction SilentlyContinue | ForEach-Object {
        foreach ($g in @($_.IPv4DefaultGateway)) { if ($g.NextHop) { [void]$targets.Add($g.NextHop) } }
        foreach ($d in @($_.DNSServer | Where-Object { $_.AddressFamily -eq 2 })) { foreach ($a in $d.ServerAddresses) { [void]$targets.Add($a) } } }
    if ($env:LOGONSERVER) { [void]$targets.Add($env:LOGONSERVER.TrimStart("\")) }
    if ($TraceTarget) { [void]$targets.Add($TraceTarget) }
    $out = ""
    foreach ($t in ($targets | Select-Object -Unique | Select-Object -First 5)) {
        $out += "===== tracert $t =====`r`n" + (& tracert.exe -d -h 12 -w 500 $t 2>&1 | Out-String) + "`r`n"
    }
    Save-Text $out "network\traceroute.txt"
}

Step "Active connections and DNS cache" {
    $procs = @{}
    Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | ForEach-Object { $procs[[int]$_.ProcessId] = $_ }
    $tcp = Get-NetTCPConnection -ErrorAction SilentlyContinue | ForEach-Object {
        $p = $procs[[int]$_.OwningProcess]
        [pscustomobject]@{ proto = "TCP"; local = "$($_.LocalAddress):$($_.LocalPort)"; remote = "$($_.RemoteAddress):$($_.RemotePort)"; remote_ip = "$($_.RemoteAddress)"; remote_port = $_.RemotePort
            state = "$($_.State)"; pid = $_.OwningProcess; process = $(if ($p) { $p.Name } else { "" }); path = $(if ($p) { $p.ExecutablePath } else { "" }); created = (To-Iso $_.CreationTime) } }
    $udp = Get-NetUDPEndpoint -ErrorAction SilentlyContinue | ForEach-Object {
        $p = $procs[[int]$_.OwningProcess]
        [pscustomobject]@{ proto = "UDP"; local = "$($_.LocalAddress):$($_.LocalPort)"; remote = ""; remote_ip = ""; remote_port = 0; state = "LISTEN"; pid = $_.OwningProcess
            process = $(if ($p) { $p.Name } else { "" }); path = $(if ($p) { $p.ExecutablePath } else { "" }); created = (To-Iso $_.CreationTime) } }
    Save-Json (@($tcp) + @($udp)) "network\connections.json"
    Run "netstat" "-anob" "network\netstat.txt"
    $dns = Get-DnsClientCache -ErrorAction SilentlyContinue | ForEach-Object { [pscustomobject]@{ name = $_.Entry; record = $_.RecordName; type = "$($_.Type)"; data = $_.Data; ttl = $_.TimeToLive } }
    Save-Json $dns "network\dns_cache.json"
    Run "ipconfig" "/displaydns" "network\dns_cache.txt"
}

# ------------------------------------------------------------------ software
Step "Installed software" {
    $keys = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*", "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*"
    $list = New-Object System.Collections.ArrayList
    foreach ($k in $keys) {
        Get-ItemProperty $k -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName } | ForEach-Object {
            [void]$list.Add([pscustomobject]@{ name = $_.DisplayName; version = $_.DisplayVersion; publisher = $_.Publisher; install_date = $_.InstallDate
                location = $_.InstallLocation; source = $_.InstallSource; uninstall = $_.UninstallString; scope = "machine"; key = $_.PSChildName }) } }
    # per-user installs of every profile (hives loaded read-only when the user is not signed in)
    foreach ($p in $profiles) {
        $hive = "Registry::HKEY_USERS\$($p.SID)"
        $loaded = Test-Path $hive
        $tmp = $null
        if (-not $loaded -and $isAdmin -and (Test-Path (Join-Path $p.Path "NTUSER.DAT"))) {
            $tmp = "TGC_$($p.Name -replace '[^\w]', '')"
            $null = & reg.exe load "HKU\$tmp" (Join-Path $p.Path "NTUSER.DAT") 2>&1
            $hive = "Registry::HKEY_USERS\$tmp"
        }
        Get-ItemProperty "$hive\Software\Microsoft\Windows\CurrentVersion\Uninstall\*" -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName } | ForEach-Object {
            [void]$list.Add([pscustomobject]@{ name = $_.DisplayName; version = $_.DisplayVersion; publisher = $_.Publisher; install_date = $_.InstallDate
                location = $_.InstallLocation; source = $_.InstallSource; uninstall = $_.UninstallString; scope = "user:$($p.Name)"; key = $_.PSChildName }) }
        if ($tmp) { [gc]::Collect(); $null = & reg.exe unload "HKU\$tmp" 2>&1 }
    }
    Save-Json $list "software\installed.json"
    try { Save-Json (Get-AppxPackage -AllUsers -ErrorAction Stop | ForEach-Object { [pscustomobject]@{ name = $_.Name; version = "$($_.Version)"; publisher = $_.Publisher; location = $_.InstallLocation } }) "software\store_apps.json" } catch { }
    try { Save-Json (Get-HotFix | ForEach-Object { [pscustomobject]@{ id = $_.HotFixID; description = $_.Description; installed = (To-Iso $_.InstalledOn); by = $_.InstalledBy } }) "software\hotfixes.json" } catch { }
}

Step "Install / uninstall history" {
    $ids = 1033, 1034, 1035, 1036, 1037, 11707, 11708, 11724, 11728
    $ev = Get-WinEvent -FilterHashtable @{ LogName = "Application"; ProviderName = "MsiInstaller"; Id = $ids } -ErrorAction SilentlyContinue | ForEach-Object {
        $act = switch ($_.Id) { 1033 { "installed" } 11707 { "installed" } 1034 { "uninstalled" } 11724 { "uninstalled" } 1035 { "reconfigured" } 11728 { "reconfigured" } 1036 { "updated" } 1037 { "update removed" } 11708 { "install failed" } default { "msi" } }
        $user = ""; try { $user = $_.UserId.Translate([Security.Principal.NTAccount]).Value } catch { }
        [pscustomobject]@{ time = (To-Iso $_.TimeCreated); action = $act; event_id = $_.Id; user = $user; message = ($_.Message -replace "\s+", " ").Trim() } }
    Save-Json $ev "software\install_history.json"
    $svc = Get-WinEvent -FilterHashtable @{ LogName = "System"; Id = 7045 } -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ time = (To-Iso $_.TimeCreated); action = "service installed"; event_id = 7045; message = ($_.Message -replace "\s+", " ").Trim() } }
    Save-Json $svc "software\service_installs.json"
}

Step "Services, drivers, tasks, autoruns" {
    Save-Json (Get-CimInstance Win32_Service | ForEach-Object { [pscustomobject]@{ name = $_.Name; display = $_.DisplayName; state = $_.State; start = $_.StartMode; account = $_.StartName; path = $_.PathName } }) "software\services.json"
    Save-Json (Get-CimInstance Win32_SystemDriver | ForEach-Object { [pscustomobject]@{ name = $_.Name; state = $_.State; start = $_.StartMode; path = $_.PathName } }) "software\drivers.json"
    try { Save-Json (Get-ScheduledTask -ErrorAction Stop | ForEach-Object { $i = $_ | Get-ScheduledTaskInfo -ErrorAction SilentlyContinue
        [pscustomobject]@{ name = $_.TaskName; path = $_.TaskPath; state = "$($_.State)"; author = $_.Author; run_as = $_.Principal.UserId
            actions = @($_.Actions | ForEach-Object { "$($_.Execute) $($_.Arguments)".Trim() }); last_run = (To-Iso $i.LastRunTime); next_run = (To-Iso $i.NextRunTime); created = $_.Date } }) "software\scheduled_tasks.json" } catch { }
    Run "schtasks" "/query /fo csv /v" "software\scheduled_tasks.csv"
    $run = New-Object System.Collections.ArrayList
    $rk = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run", "HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run",
          "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run", "HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce"
    foreach ($k in $rk) { $p = Get-ItemProperty $k -ErrorAction SilentlyContinue
        if ($p) { $p.PSObject.Properties | Where-Object { $_.Name -notlike "PS*" } | ForEach-Object { [void]$run.Add([pscustomobject]@{ key = $k; name = $_.Name; command = "$($_.Value)" }) } } }
    $wl = Get-ItemProperty "HKLM:\Software\Microsoft\Windows NT\CurrentVersion\Winlogon" -ErrorAction SilentlyContinue
    if ($wl) { [void]$run.Add([pscustomobject]@{ key = "Winlogon"; name = "Shell"; command = "$($wl.Shell)" }); [void]$run.Add([pscustomobject]@{ key = "Winlogon"; name = "Userinit"; command = "$($wl.Userinit)" }) }
    foreach ($p in $profiles) { Get-ChildItem (Join-Path $p.Path "AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup") -ErrorAction SilentlyContinue | ForEach-Object { [void]$run.Add([pscustomobject]@{ key = "Startup folder ($($p.Name))"; name = $_.Name; command = $_.FullName }) } }
    Get-ChildItem "$env:ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp" -ErrorAction SilentlyContinue | ForEach-Object { [void]$run.Add([pscustomobject]@{ key = "Startup folder (all users)"; name = $_.Name; command = $_.FullName }) }
    try { Get-CimInstance -Namespace root\subscription -ClassName __EventConsumer -ErrorAction Stop | ForEach-Object { [void]$run.Add([pscustomobject]@{ key = "WMI consumer"; name = $_.Name; command = "$($_.CommandLineTemplate)$($_.ScriptText)" }) } } catch { }
    Save-Json $run "software\autoruns.json"
}

# ------------------------------------------------------------------ activity
Step "Running processes" {
    $hashes = @{}
    $list = Get-CimInstance Win32_Process | ForEach-Object {
        $h = ""
        if ($_.ExecutablePath) {
            if ($hashes.ContainsKey($_.ExecutablePath)) { $h = $hashes[$_.ExecutablePath] }
            else { try { $h = (Get-FileHash -LiteralPath $_.ExecutablePath -Algorithm SHA256 -ErrorAction Stop).Hash } catch { }; $hashes[$_.ExecutablePath] = $h } }
        $owner = ""; try { $o = Invoke-CimMethod -InputObject $_ -MethodName GetOwner -ErrorAction Stop; if ($o.User) { $owner = "$($o.Domain)\$($o.User)" } } catch { }
        [pscustomobject]@{ pid = $_.ProcessId; ppid = $_.ParentProcessId; name = $_.Name; path = $_.ExecutablePath; command = $_.CommandLine; user = $owner; started = (To-Iso $_.CreationDate); sha256 = $h } }
    Save-Json $list "activity\processes.json"
}

Step "Downloads (with source address)" {
    $out = New-Object System.Collections.ArrayList
    foreach ($p in $profiles) {
        foreach ($dir in @((Join-Path $p.Path "Downloads"), (Join-Path $p.Path "Desktop"))) {
            Get-ChildItem -LiteralPath $dir -File -Recurse -Depth 2 -Force -ErrorAction SilentlyContinue | Select-Object -First 3000 | ForEach-Object {
                $zone = $null
                try { $zone = Get-Content -LiteralPath $_.FullName -Stream Zone.Identifier -ErrorAction Stop | Out-String } catch { }
                if ($dir -like "*Desktop" -and -not $zone) { return }
                $zid = ""; $url = ""; $ref = ""
                if ($zone) { if ($zone -match "ZoneId=(\d)") { $zid = $Matches[1] }; if ($zone -match "HostUrl=(\S+)") { $url = $Matches[1] }; if ($zone -match "ReferrerUrl=(\S+)") { $ref = $Matches[1] } }
                $h = ""; if ($_.Length -lt 200MB) { try { $h = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256 -ErrorAction Stop).Hash } catch { } }
                [void]$out.Add([pscustomobject]@{ user = $p.Name; file = $_.FullName; name = $_.Name; bytes = $_.Length; created = (To-Iso $_.CreationTime); modified = (To-Iso $_.LastWriteTime)
                    zone = $zid; url = $url; referrer = $ref; sha256 = $h }) } } }
    Save-Json $out "activity\downloads.json"
}

Step "Programs run and files used" {
    $ua = New-Object System.Collections.ArrayList
    $rot = { param($s) -join ($s.ToCharArray() | ForEach-Object { $c = [int]$_; if ($c -ge 65 -and $c -le 90) { [char](65 + ($c - 65 + 13) % 26) } elseif ($c -ge 97 -and $c -le 122) { [char](97 + ($c - 97 + 13) % 26) } else { $_ } }) }
    Get-ChildItem "Registry::HKEY_USERS" -ErrorAction SilentlyContinue | Where-Object { $_.PSChildName -match "^S-1-5-21-[\d-]+$" } | ForEach-Object {
        $sid = $_.PSChildName
        Get-ChildItem "Registry::HKEY_USERS\$sid\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\*\Count" -ErrorAction SilentlyContinue | ForEach-Object {
            $key = $_
            foreach ($v in $key.GetValueNames()) {
                $d = $key.GetValue($v)
                if ($d -is [byte[]] -and $d.Length -ge 68) {
                    $cnt = [BitConverter]::ToInt32($d, 4); $ft = [BitConverter]::ToInt64($d, 60); $last = $null
                    if ($ft -gt 0) { try { $last = [DateTime]::FromFileTimeUtc($ft).ToString("yyyy-MM-ddTHH:mm:ssZ") } catch { } }
                    [void]$ua.Add([pscustomobject]@{ sid = $sid; program = (& $rot $v); run_count = $cnt; last_run = $last }) } } } }
    Save-Json $ua "activity\userassist.json"
    $bam = New-Object System.Collections.ArrayList
    foreach ($b in "HKLM:\SYSTEM\CurrentControlSet\Services\bam\State\UserSettings", "HKLM:\SYSTEM\CurrentControlSet\Services\bam\UserSettings") {
        Get-ChildItem $b -ErrorAction SilentlyContinue | ForEach-Object { $k = $_
            foreach ($v in $k.GetValueNames()) { $d = $k.GetValue($v)
                if ($d -is [byte[]] -and $d.Length -ge 8) { $t = $null; try { $t = [DateTime]::FromFileTimeUtc([BitConverter]::ToInt64($d, 0)).ToString("yyyy-MM-ddTHH:mm:ssZ") } catch { }
                    [void]$bam.Add([pscustomobject]@{ sid = $k.PSChildName; program = $v; last_run = $t }) } } } }
    Save-Json $bam "activity\bam.json"
    $pf = Get-ChildItem "$env:SystemRoot\Prefetch\*.pf" -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ file = $_.Name; program = ($_.BaseName -replace "-[0-9A-F]{8}$", ""); first_run = (To-Iso $_.CreationTime); last_run = (To-Iso $_.LastWriteTime); bytes = $_.Length } }
    Save-Json $pf "activity\prefetch.json"
    if ($isAdmin) { New-Item -ItemType Directory -Force -Path (Join-Path $root "files\prefetch") | Out-Null
        Copy-Item "$env:SystemRoot\Prefetch\*.pf" (Join-Path $root "files\prefetch") -ErrorAction SilentlyContinue }
    $recent = New-Object System.Collections.ArrayList
    $sh = New-Object -ComObject WScript.Shell
    foreach ($p in $profiles) {
        Get-ChildItem (Join-Path $p.Path "AppData\Roaming\Microsoft\Windows\Recent\*.lnk") -ErrorAction SilentlyContinue | Select-Object -First 2000 | ForEach-Object {
            $target = ""; try { $target = $sh.CreateShortcut($_.FullName).TargetPath } catch { }
            [void]$recent.Add([pscustomobject]@{ user = $p.Name; name = $_.BaseName; target = $target; opened = (To-Iso $_.LastWriteTime); first = (To-Iso $_.CreationTime) }) }
        $hist = Join-Path $p.Path "AppData\Roaming\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt"
        if (Test-Path $hist) { Copy-Item $hist (Join-Path $root "activity\powershell_history_$($p.Name).txt") -ErrorAction SilentlyContinue }
    }
    Save-Json $recent "activity\recent_files.json"
    $rb = Get-ChildItem "$env:SystemDrive\`$Recycle.Bin" -Recurse -Force -Filter '$I*' -ErrorAction SilentlyContinue | ForEach-Object {
        try { $b = [IO.File]::ReadAllBytes($_.FullName); $del = [DateTime]::FromFileTimeUtc([BitConverter]::ToInt64($b, 16)).ToString("yyyy-MM-ddTHH:mm:ssZ")
            $name = if ([BitConverter]::ToInt64($b, 0) -ge 2) { [Text.Encoding]::Unicode.GetString($b, 28, $b.Length - 28).TrimEnd([char]0) } else { [Text.Encoding]::Unicode.GetString($b, 24, 520).TrimEnd([char]0) }
            [pscustomobject]@{ sid = $_.Directory.Name; original = $name; bytes = [BitConverter]::ToInt64($b, 8); deleted = $del } } catch { } }
    Save-Json $rb "activity\recycle_bin.json"
}

Step "USB and external devices" {
    $usb = Get-ChildItem "HKLM:\SYSTEM\CurrentControlSet\Enum\USBSTOR\*\*" -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
        $first = $null; $last = $null
        try { $first = (Get-ItemProperty "$($_.PSPath)\Properties\{83da6326-97a6-4088-9453-a1923f573b29}\0064" -ErrorAction Stop)."(default)" } catch { }
        [pscustomobject]@{ device = $p.FriendlyName; id = $_.PSChildName; class = $_.PSParentPath.Split("\")[-1]; first_install = $first } }
    Save-Json $usb "activity\usb_devices.json"
    $pnp = Get-WinEvent -FilterHashtable @{ LogName = "Microsoft-Windows-DriverFrameworks-UserMode/Operational"; Id = 2003, 2100, 2102 } -MaxEvents 2000 -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{ time = (To-Iso $_.TimeCreated); event_id = $_.Id; message = ($_.Message -replace "\s+", " ").Trim() } }
    Save-Json $pnp "activity\usb_events.json"
}

# ------------------------------------------------------------------ browsers
Step "Browser history and downloads" {
    $map = @(
        @{ b = "Chrome"; p = "AppData\Local\Google\Chrome\User Data" }, @{ b = "Edge"; p = "AppData\Local\Microsoft\Edge\User Data" },
        @{ b = "Brave"; p = "AppData\Local\BraveSoftware\Brave-Browser\User Data" }, @{ b = "Vivaldi"; p = "AppData\Local\Vivaldi\User Data" },
        @{ b = "Opera"; p = "AppData\Roaming\Opera Software\Opera Stable" }, @{ b = "ChromeBeta"; p = "AppData\Local\Google\Chrome Beta\User Data" })
    $found = New-Object System.Collections.ArrayList
    foreach ($u in $profiles) {
        foreach ($m in $map) {
            $base = Join-Path $u.Path $m.p
            if (-not (Test-Path $base)) { continue }
            $dirs = @(Get-ChildItem $base -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq "Default" -or $_.Name -like "Profile *" })
            if ($m.b -eq "Opera") { $dirs = @(Get-Item $base) }
            foreach ($d in $dirs) {
                foreach ($f in "History", "Web Data", "Shortcuts", "Top Sites", "Preferences", "Bookmarks") {
                    $src = Join-Path $d.FullName $f
                    if (Test-Path -LiteralPath $src) {
                        $dst = Join-Path $root ("browsers\{0}\{1}\{2}\{3}" -f $u.Name, $m.b, $d.Name, $f)
                        if (Copy-Locked $src $dst) { [void]$found.Add([pscustomobject]@{ user = $u.Name; browser = $m.b; profile = $d.Name; file = $f }) } } } } }
        $ff = Join-Path $u.Path "AppData\Roaming\Mozilla\Firefox\Profiles"
        Get-ChildItem $ff -Directory -ErrorAction SilentlyContinue | ForEach-Object {
            foreach ($f in "places.sqlite", "places.sqlite-wal", "downloads.sqlite", "formhistory.sqlite", "extensions.json") {
                $src = Join-Path $_.FullName $f
                if (Test-Path -LiteralPath $src) {
                    $dst = Join-Path $root ("browsers\{0}\Firefox\{1}\{2}" -f $u.Name, $_.Name, $f)
                    if (Copy-Locked $src $dst) { [void]$found.Add([pscustomobject]@{ user = $u.Name; browser = "Firefox"; profile = $_.Name; file = $f }) } } } }
    }
    Save-Json $found "browsers\index.json"
}

# ------------------------------------------------------------------ event logs
Step "Event logs (.evtx)" {
    $channels = "Security", "System", "Application", "Windows PowerShell", "Microsoft-Windows-PowerShell/Operational", "Microsoft-Windows-Sysmon/Operational",
        "Microsoft-Windows-TerminalServices-LocalSessionManager/Operational", "Microsoft-Windows-TerminalServices-RemoteConnectionManager/Operational",
        "Microsoft-Windows-RemoteDesktopServices-RdpCoreTS/Operational", "Microsoft-Windows-Windows Defender/Operational", "Microsoft-Windows-TaskScheduler/Operational",
        "Microsoft-Windows-WMI-Activity/Operational", "Microsoft-Windows-Bits-Client/Operational", "Microsoft-Windows-Windows Firewall With Advanced Security/Firewall",
        "Microsoft-Windows-DNS-Client/Operational", "Microsoft-Windows-DriverFrameworks-UserMode/Operational", "Microsoft-Windows-NTLM/Operational",
        "Microsoft-Windows-SMBServer/Security", "Microsoft-Windows-WinRM/Operational", "Microsoft-Windows-GroupPolicy/Operational", "Microsoft-Windows-CodeIntegrity/Operational",
        "Microsoft-Windows-AppLocker/EXE and DLL", "Microsoft-Windows-Shell-Core/Operational", "Microsoft-Windows-Kernel-PnP/Configuration", "OpenSSH/Operational", "Directory Service", "DNS Server"
    $q = ""
    if ($Days -gt 0) { $q = "/q:`"*[System[TimeCreated[timediff(@SystemTime) <= $([int64]$Days * 86400000)]]]`"" }
    $done = New-Object System.Collections.ArrayList
    foreach ($c in $channels) {
        $exists = & wevtutil.exe gl "$c" 2>$null
        if (-not $exists) { continue }
        $file = Join-Path $root ("eventlogs\" + (($c -replace "[\\/:*?`"<>| ]", "_")) + ".evtx")
        $null = & cmd.exe /c "wevtutil epl `"$c`" `"$file`" $q /ow:true 2>&1"
        if (Test-Path $file) { [void]$done.Add([pscustomobject]@{ channel = $c; file = (Split-Path $file -Leaf); bytes = (Get-Item $file).Length }) }
    }
    Save-Json $done "eventlogs\index.json"
}

# ------------------------------------------------------------------ registry & system artefacts
if (-not $NoHives -and $isAdmin) {
    Step "Registry hives, Amcache, SRUM" {
        foreach ($h in "SYSTEM", "SOFTWARE", "SAM", "SECURITY") { $null = & reg.exe save "HKLM\$h" (Join-Path $root "registry\$h") /y 2>&1 }
        Copy-Locked "$env:SystemRoot\AppCompat\Programs\Amcache.hve" (Join-Path $root "registry\Amcache.hve") | Out-Null
        Copy-Locked "$env:SystemRoot\System32\sru\SRUDB.dat" (Join-Path $root "registry\SRUDB.dat") | Out-Null
        foreach ($p in $profiles) {
            Copy-Locked (Join-Path $p.Path "NTUSER.DAT") (Join-Path $root "registry\users\$($p.Name)\NTUSER.DAT") | Out-Null
            Copy-Locked (Join-Path $p.Path "AppData\Local\Microsoft\Windows\UsrClass.dat") (Join-Path $root "registry\users\$($p.Name)\UsrClass.dat") | Out-Null
        }
    }
} elseif (-not $isAdmin) { Log "   (registry hives skipped: needs Administrator)" }

Step "Defender status and detections" {
    try { Save-Json (Get-MpComputerStatus -ErrorAction Stop | Select-Object AMServiceEnabled, AntivirusEnabled, RealTimeProtectionEnabled, AntivirusSignatureLastUpdated, QuickScanEndTime, FullScanEndTime, IsTamperProtected) "system\defender_status.json" } catch { }
    try { Save-Json (Get-MpThreatDetection -ErrorAction Stop | ForEach-Object { [pscustomobject]@{ time = (To-Iso $_.InitialDetectionTime); threat_id = $_.ThreatID; action = "$($_.ActionSuccess)"; resources = @($_.Resources); process = $_.ProcessName; user = $_.DomainUser } }) "system\defender_detections.json" } catch { }
    try { Save-Json (Get-MpPreference -ErrorAction Stop | Select-Object ExclusionPath, ExclusionProcess, ExclusionExtension, DisableRealtimeMonitoring) "system\defender_exclusions.json" } catch { }
}

# ------------------------------------------------------------------ manifest, custody, zip
$finished = (Get-Date).ToUniversalTime()
Log "Hashing files..."
$files = Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object { $_.Name -ne "manifest.json" -and $_.Name -ne "chain-of-custody.txt" } | ForEach-Object {
    $h = ""; try { $h = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } catch { }
    [pscustomobject]@{ path = $_.FullName.Substring($root.Length + 1); bytes = $_.Length; sha256 = $h } }
$domainInfo = $null; try { $domainInfo = Get-Content (Join-Path $root "system\domain.json") -Raw -ErrorAction Stop | ConvertFrom-Json } catch { }
$manifest = [ordered]@{
    tool = "TG forensic collector"; format = "tg-collection/1"; version = $CollectorVersion; hostname = $hostName; case_ref = $CaseRef; examiner = $Examiner
    started_utc = $started.ToString("yyyy-MM-ddTHH:mm:ssZ"); finished_utc = $finished.ToString("yyyy-MM-ddTHH:mm:ssZ"); admin = $isAdmin; days = $Days
    domain = $domainInfo; steps = $steps; errors = $errors; files = $files
}
Save-Text (ConvertTo-Json -InputObject $manifest -Depth 6) "manifest.json"
$custody = @"
CHAIN OF CUSTODY - forensic triage collection
Host:            $hostName
Case reference:  $CaseRef
Collected by:    $Examiner (ran as $env:USERDOMAIN\$env:USERNAME, administrator: $isAdmin)
Started (UTC):   $($started.ToString("yyyy-MM-dd HH:mm:ss"))
Finished (UTC):  $($finished.ToString("yyyy-MM-dd HH:mm:ss"))
Tool:            TG forensic collector $CollectorVersion (read-only collection)
Files:           $(@($files).Count), SHA-256 of each listed in manifest.json

Received by: ______________________   Date/time: ____________________   Signature: ______________
"@
Save-Text $custody "chain-of-custody.txt"

$zip = "$root.zip"
if (-not $NoZip) {
    Log "Creating $zip"
    try {
        Add-Type -AssemblyName System.IO.Compression
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        if (Test-Path $zip) { Remove-Item $zip -Force }
        [IO.Compression.ZipFile]::CreateFromDirectory($root, $zip, [IO.Compression.CompressionLevel]::Optimal, $false)
        $zh = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
        Save-Text "$zh  $(Split-Path $zip -Leaf)`r`n" "..\$(Split-Path $zip -Leaf).sha256"
        Log "ZIP SHA-256: $zh"
        if ($Destination) {
            try { Copy-Item $zip $Destination -Force -ErrorAction Stop; Copy-Item "$zip.sha256" $Destination -Force -ErrorAction SilentlyContinue; Log "Copied to $Destination" }
            catch { Log "! could not copy to ${Destination}: $($_.Exception.Message)" }
        }
    } catch { Log "! zip failed: $($_.Exception.Message)" }
}
Log ("Done in {0:N0} s - {1} files, {2} errors. Folder: {3}" -f ($finished - $started).TotalSeconds, @($files).Count, $errors.Count, $root)
if (-not $Quiet) { Write-Host ""; Write-Host "Import $zip in the portal: Endpoint Activity -> Import collection." -ForegroundColor Green }
