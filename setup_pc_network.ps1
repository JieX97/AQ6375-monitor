# Auto-config: set the wired NIC (cable to AQ6375) to static 192.168.1.20/24 with gateway 192.168.1.1, verify ping/TCP.
# ASCII-only content on purpose (Windows PowerShell 5.1 reads BOM-less files as ANSI).
# Optional params (the GUI uses this same script): -IP, -Prefix, -Gateway, -ResultFile
param(
    [string]$IP = '192.168.1.20',
    [int]$Prefix = 24,
    [string]$Gateway = '192.168.1.1',
    [string]$ResultFile = ''
)
$ErrorActionPreference = 'Continue'
$log = Join-Path $PSScriptRoot 'setup_pc_network.log'
function Log($m) { Add-Content -Path $log -Value ("[" + (Get-Date -Format 'HH:mm:ss') + "] " + $m) -Encoding UTF8 }
function Write-Result($s) {
    if ($ResultFile) {
        try { Set-Content -Path $ResultFile -Value $s -Encoding UTF8 } catch {}
    }
}

Set-Content -Path $log -Value "=== setup_pc_network ===" -Encoding UTF8
try {
    # Locate the physical wired NIC that is up with an APIPA (169.254.x) address
    $cands = @(Get-NetAdapter -Physical | Where-Object { $_.Status -eq 'Up' -and $_.InterfaceDescription -notlike '*Wi-Fi*' -and $_.InterfaceDescription -notlike '*Wireless*' })
    if ($cands.Count -eq 0) { Log "ERROR: no physical wired adapter is Up"; Write-Result "ERR|no physical wired adapter is Up"; exit 2 }
    foreach ($c in $cands) {
        $ips = @(Get-NetIPAddress -InterfaceIndex $c.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue)
        Log ("Adapter: ifIndex=" + $c.ifIndex + " desc=" + $c.InterfaceDescription + " ips=" + (($ips | ForEach-Object { $_.IPAddress + '/' + $_.PrefixLength }) -join ','))
    }
    $ad = $null
    foreach ($c in $cands) {
        $ips = @(Get-NetIPAddress -InterfaceIndex $c.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue)
        if (@($ips | Where-Object { $_.IPAddress -like '169.254.*' }).Count -gt 0) { $ad = $c; break }
    }
    if ($null -eq $ad) { $ad = $cands[0] }
    $idx = $ad.ifIndex
    Log ("Selected ifIndex=" + $idx)

    # Record current state
    (Get-NetIPConfiguration -InterfaceIndex $idx | Out-String) | ForEach-Object { Log $_ }

    Set-NetIPInterface -InterfaceIndex $idx -Dhcp Disabled -ErrorAction Stop
    Get-NetIPAddress -InterfaceIndex $idx -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object { $_.IPAddress -ne '127.0.0.1' } |
        Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue
    $ipArgs = @{ InterfaceIndex = $idx; IPAddress = $IP; PrefixLength = $Prefix; ErrorAction = 'Stop' }
    if ($Gateway) { $ipArgs['DefaultGateway'] = $Gateway }
    New-NetIPAddress @ipArgs | Out-Null
    Start-Sleep -Seconds 2

    $ips = @(Get-NetIPAddress -InterfaceIndex $idx -AddressFamily IPv4 -ErrorAction SilentlyContinue | ForEach-Object { $_.IPAddress + '/' + $_.PrefixLength })
    $gws = @(Get-NetRoute -InterfaceIndex $idx -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | ForEach-Object { $_.NextHop })
    Log ("New IPv4: " + ($ips -join ','))
    Log ("New gateway: " + ($gws -join ','))
    Write-Result ("OK|" + ($ips -join ',') + "|" + ($gws -join ','))

    $ok = Test-Connection -ComputerName 192.168.1.9 -Count 2 -Quiet
    Log ("Ping 192.168.1.9 = " + $ok)

    $tcp = Test-NetConnection -ComputerName 192.168.1.9 -Port 10001 -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
    Log ("TCP 192.168.1.9:10001 = " + $tcp.TcpTestSucceeded)

    if ($tcp.TcpTestSucceeded) {
        $py = Get-Command python -ErrorAction SilentlyContinue
        if ($py) {
            Log "Running aq6375_control.py --ip 192.168.1.9 --check ..."
            $out = & $py.Source (Join-Path $PSScriptRoot 'aq6375_control.py') --ip 192.168.1.9 --check 2>&1 | Out-String
            Log ("CONTROL CHECK: " + $out.Trim())
        } else {
            Log "python not found in PATH; run the check manually: python aq6375_control.py --ip 192.168.1.9 --check"
        }
    } else {
        Log "Port 10001 not reachable. On the OSA: press DONE to apply the TCP/IP setting; check REMOTE INTERFACE = ETHERNET (or NETWORK SOCKET) and REMOTE PORT NO. = 10001 on pages 2/4-4/4."
    }
    Log "DONE"
} catch {
    Log ("ERROR: " + $_.Exception.Message)
    Write-Result ("ERR|" + $_.Exception.Message)
    exit 1
}
