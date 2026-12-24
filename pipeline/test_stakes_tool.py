#!/usr/bin/env python3
"""tools/stakes: the limits Aybars set for it, and the sheet's layout (run in PowerShell where there is one; skipped, and said so, where not).
Not covered: anything only Windows can show (the screen picture, scaling, the clipboard)."""
import os
import pathlib
import re
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
PS1 = ROOT / "tools/stakes/stakes.ps1"
raw = PS1.read_bytes()
text = raw.decode()
cmd = (ROOT / "tools/stakes/Snow stakes.cmd").read_bytes()

# The pictures never get into git
assert subprocess.run(["git", "check-ignore", "-q", "stake-shots/2026-12-24_0400/copper.png"], cwd=ROOT).returncode == 0
# Windows PowerShell 5.1 misreads anything but ASCII in a file with no marker; cmd wants Windows line ends
assert raw.isascii() and cmd.isascii()
assert cmd.count(b"\n") == cmd.count(b"\r\n") > 0
# Pages only, opened in the normal browser: no picture or player address, no download, no headless browser, no timer
urls = re.findall(r"Url = '([^']+)'", text)
assert len(urls) == 9 and len(set(urls)) == 9
for u in urls:
    assert u.startswith("https://") and not re.search(r"\.(jpe?g|png|m3u8|mp4)|hdrelay|ipcamlive|youtube|/api/", u), u
code = "\n".join(line.split("#")[0] if not re.search(r"Url = '", line) else "" for line in text.splitlines())
for bad in ("Invoke-WebRequest", "Invoke-RestMethod", "WebClient", "HttpClient", "curl", "headless", "ScheduledTask", "schtasks", "SendKeys", "Stop-Process", "UserAgent"):
    assert bad.lower() not in code.lower(), bad
assert code.count("Start-Process") == 1
assert "IsInputRedirected" in code and "Read-Host" in code     # a person has to press Enter

pwsh = os.environ.get("PWSH") or shutil.which("pwsh")
if not pwsh:
    print("ok (no PowerShell here: the layout and the start guard were not run)")
    raise SystemExit
CHECK = r"""
$ErrorActionPreference = 'Stop'
. '%s'
function Same($a, $b) { if ("$a" -ne "$b") { throw "got $a, wanted $b" } }
Same ((Select-Pages '').Name -join ',') 'Winter Park,A-Basin,Copper'
Same ((Select-Pages 'Alta, snowbird').Name -join ',') 'Alta,Snowbird'
Same @(Select-Pages 'all').Count 9
Same @(Select-Pages 'alta vail').Count 0
Same (($Pages | Where-Object { $Usual -contains $_.Key } | ForEach-Object { $_.Sec } | Measure-Object -Sum).Sum -le 80) $true
$one = Get-SheetLayout 1 1920 1080; Same "$($one.Width)x$($one.Height)" '1920x1150'
$two = Get-SheetLayout 2 1920 1080; Same "$($two.Width)x$($two.Height) $($two.Cells[1].X),$($two.Cells[1].Y)" '3840x1150 1920,0'
$three = Get-SheetLayout 3 3840 2160; Same "$($three.Width)x$($three.Height) $($three.Cells[2].X),$($three.Cells[2].Y) $($three.Cells[2].W)x$($three.Cells[2].H)" '3840x2300 0,1150 1920x1080'
foreach ($n in 1..9) { $l = Get-SheetLayout $n 2560 1440; Same $l.Cells.Count $n
    foreach ($c in $l.Cells) { if ($c.X + $c.W -gt $l.Width -or $c.Y + $l.Label + $c.H -gt $l.Height) { throw "a picture falls off the sheet of $n" } } }
'layout ok'
""" % PS1
env = {**os.environ, "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1"}
r = subprocess.run([pwsh, "-NoProfile", "-Command", CHECK], capture_output=True, text=True, env=env)
assert r.returncode == 0 and "layout ok" in r.stdout, r.stdout + r.stderr
# Started by a program instead of a person: it stops before opening anything
r = subprocess.run([pwsh, "-NoProfile", "-File", str(PS1)], input="\n", capture_output=True, text=True, env=env)
assert r.returncode == 1 and "started by hand" in r.stdout and "opening" not in r.stdout, r.stdout + r.stderr
print("ok")
