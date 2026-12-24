# Snow stake pictures. Aybars starts it by double-clicking "Snow stakes.cmd"; nothing else may start it (no timer, no Claude run).
# Enter alone opens one page, his own OpenSnow favorite cams, where he is signed in; typed names open the resorts' public pages (backup).
# Each page opens once in the normal browser, then it waits and takes a picture of the main screen. It never clicks, scrolls, retries,
# or gets past anything: a login, a block or a cookie banner is what the picture shows. Windows PowerShell 5.1; plain ASCII only.

# The one page. OpenSnow's terms bar automated reading, so it stays a page he opens and photographs himself, up to $MaxPictures times.
$OnePage = @{ Key = 'opensnow'; Name = 'OpenSnow cams'; Sec = 20; Url = 'https://opensnow.com/user/favorites/cams' }   # not opened by the builder
$MaxPictures = 4

# The backup, one page per resort. Short name | name on the sheet | page | seconds before the picture. "yes" = page opened and checked Dec 24 2026; "search" = seen in search
# results only, not opened (those sites bar bots); "no stake" = the resort's cam page, but no stake cam was found named on it.
$Pages = @(
    @{ Key = 'winterpark'; Name = 'Winter Park';     Sec = 25; Url = 'https://www.winterparkresort.com/the-mountain/mountain-cams' }                  # search
    @{ Key = 'abasin';     Name = 'A-Basin';         Sec = 25; Url = 'https://www.arapahoebasin.com/mountain-cams/' }                                 # search
    @{ Key = 'copper';     Name = 'Copper';          Sec = 20; Url = 'https://www.coppercolorado.com/the-mountain/webcams/webcam-modal/#snow-stake-cam' }  # yes
    @{ Key = 'steamboat';  Name = 'Steamboat';       Sec = 25; Url = 'https://www.steamboat.com/the-mountain/live-cams/mid-mountain-snow-stake-cam' } # search
    @{ Key = 'alta';       Name = 'Alta';            Sec = 25; Url = 'https://www.alta.com/weather' }                                                 # search
    @{ Key = 'snowbird';   Name = 'Snowbird';        Sec = 20; Url = 'https://www.snowbird.com/the-mountain/webcams/view-all-webcams/webcam-modal/#snowstake' }  # yes
    @{ Key = 'snowmass';   Name = 'Snowmass';        Sec = 25; Url = 'https://www.aspensnowmass.com/our-mountains/snowmass/mountain-cams' }           # search
    @{ Key = 'highlands';  Name = 'Aspen Highlands'; Sec = 25; Url = 'https://www.aspensnowmass.com/our-mountains/aspen-highlands/mountain-cams' }    # search
    @{ Key = 'jackson';    Name = 'Jackson Hole';    Sec = 25; Url = 'https://www.jacksonhole.com/live-mountain-cams' }                               # no stake
)
$Browsers = 'chrome', 'msedge', 'firefox', 'brave', 'opera', 'vivaldi', 'arc'

# What he typed -> the pages. Enter alone is the one OpenSnow page; an unknown name returns nothing, so he is asked again.
function Select-Pages([string]$Typed) {
    $want = @($Typed.ToLower() -split '[,\s]+' | Where-Object { $_ })
    if (-not $want) { return $OnePage }
    if ($want -contains 'all') { return $Pages }
    if ($want | Where-Object { $Pages.Key -notcontains $_ }) { return }
    $Pages | Where-Object { $want -contains $_.Key }
}

# Where each picture goes: 1 = whole sheet, 2 = side by side, 3 or 4 = two by two. One alone keeps its full size.
function Get-SheetLayout([int]$Count, [int]$Width, [int]$Height, [int]$MaxWidth = 1920, [int]$Label = 70) {
    $cols = [int][Math]::Ceiling([Math]::Sqrt($Count))
    if ($Count -eq 1) { $MaxWidth = $Width }
    $w = [Math]::Min($Width, $MaxWidth); $h = [int]($Height * $w / $Width)
    $cells = for ($i = 0; $i -lt $Count; $i++) {
        [pscustomobject]@{ X = ($i % $cols) * $w; Y = [int][Math]::Floor($i / $cols) * ($h + $Label); W = $w; H = $h }
    }
    [pscustomobject]@{ Width = $cols * $w; Height = [int][Math]::Ceiling($Count / $cols) * ($h + $Label); Label = $Label; Cells = @($cells) }
}

# One sheet from the shots (Name, Time, File or $null, Note). One good picture is the sheet itself, untouched.
function New-Sheet($Shots, [int]$Width, [int]$Height, [string]$Out) {
    $Shots = @($Shots)
    if ($Shots.Count -eq 1 -and $Shots[0].File -and -not $Shots[0].Note) { Copy-Item $Shots[0].File $Out; return }
    $lay = Get-SheetLayout $Shots.Count $Width $Height
    $sheet = New-Object System.Drawing.Bitmap $lay.Width, $lay.Height
    $g = [System.Drawing.Graphics]::FromImage($sheet)
    $font = New-Object System.Drawing.Font 'Segoe UI', 36, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
    try {
        $g.Clear([System.Drawing.Color]::Black)
        $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        for ($i = 0; $i -lt $Shots.Count; $i++) {
            $s = $Shots[$i]; $c = $lay.Cells[$i]
            $g.DrawString("$($s.Name)  $($s.Time)  $($s.Note)", $font, [System.Drawing.Brushes]::Yellow, [single]($c.X + 12), [single]($c.Y + 10))
            if (-not $s.File) { continue }
            $img = [System.Drawing.Image]::FromFile($s.File)
            try { $g.DrawImage($img, $c.X, $c.Y + $lay.Label, $c.W, $c.H) } finally { $img.Dispose() }
        }
        $sheet.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
    } finally { $font.Dispose(); $g.Dispose(); $sheet.Dispose() }
}

# A picture of the main screen. Returns a warning if it looks wrong. Windows refuses (an error) when the PC is locked.
function Save-Screen($Bounds, [string]$File) {
    $bmp = New-Object System.Drawing.Bitmap $Bounds.Width, $Bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    try {
        $g.CopyFromScreen($Bounds.Location, [System.Drawing.Point]::Empty, $Bounds.Size)
        $bmp.Save($File, [System.Drawing.Imaging.ImageFormat]::Png)
        $lit = 0
        for ($x = 0; $x -lt 40; $x++) { for ($y = 0; $y -lt 40; $y++) {
            if ($bmp.GetPixel([int]($x * $Bounds.Width / 40), [int]($y * $Bounds.Height / 40)).GetBrightness() -gt 0.05) { $lit++ } } }
        if ($lit -eq 0) { return 'ALL BLACK: was the screen off or locked?' }
    } finally { $g.Dispose(); $bmp.Dispose() }
    $front = [IntPtr]::Zero; $id = 0
    try { $front = [Stakes.Win]::GetForegroundWindow(); [void][Stakes.Win]::GetWindowThreadProcessId($front, [ref]$id) } catch { return }
    $app = (Get-Process -Id $id -ErrorAction SilentlyContinue).ProcessName
    if ($Browsers -notcontains $app) { return "the browser was not in front ($app)" }
    if (-not [System.Windows.Forms.Screen]::FromHandle($front).Primary) { return 'the browser was on the other monitor' }
}

if ($MyInvocation.InvocationName -eq '.') { return }   # loaded by the test: functions only
if ([Console]::IsInputRedirected) { Write-Host 'This is started by hand: double-click "Snow stakes.cmd".'; exit 1 }
$ErrorActionPreference = 'Stop'

try { Add-Type -Namespace Stakes -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int id);
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);
'@
    [void][Stakes.Win]::SetProcessDPIAware()                       # real pixels on a scaled screen; must come before anything asks the screen size
    [void][Stakes.Win]::SetThreadExecutionState([uint32]2147483651)  # keep the screen on until this script ends
} catch { Write-Host "  (Windows screen settings not available: $($_.Exception.Message))" }
Add-Type -AssemblyName System.Drawing
try { Add-Type -AssemblyName System.Windows.Forms } catch { }

Write-Host "`nSNOW STAKE PICTURES`n"
Write-Host 'Your OpenSnow cams page opens in your browser, then the whole main screen is photographed. Close anything private first.'
Write-Host 'While the page is up: scroll so the stakes show, and close a cookie banner if there is one.'
Write-Host 'Tip: if the pictures are too small to read the inch marks, click a cam to enlarge it, or zoom the browser with Ctrl +.'
Write-Host "One beep = 5 seconds left. Then leave it alone until the picture is saved. Nothing is clicked for you.`n"
Write-Host "Backup, one page per resort: $($Pages.Key -join ', '), or all"
do { $list = @(Select-Pages (Read-Host 'Press Enter for your OpenSnow cams page, or type resort names'))
     if (-not $list) { Write-Host '  I do not know one of those names. Try again.' } } until ($list)

$started = Get-Date
$dir = Join-Path (Split-Path (Split-Path $PSScriptRoot)) ('stake-shots/' + $started.ToString('yyyy-MM-dd_HHmm'))
[void](New-Item -ItemType Directory -Force $dir)
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$shots = @(); $links = @()
foreach ($p in $list) {
    for ($n = 1; $n -le $MaxPictures; $n++) {
        $more = if ($n -gt 1) { " $n" } else { '' }
        $shot = @{ Name = $p.Name + $more; Time = ''; File = $null; Note = '' }
        try {
            if ($n -eq 1) {
                Write-Host "`n$($p.Name): opening the page, picture in $($p.Sec) seconds."
                Start-Process $p.Url
                Start-Sleep -Seconds ($p.Sec - 5)
            } else { Write-Host '  Click the browser now: picture in 5 seconds.' }
            [Console]::Beep(); Start-Sleep -Seconds 5
            $file = Join-Path $dir "$($p.Key)$($more.Trim()).png"
            $shot.Time = (Get-Date).ToString('MMM d h:mm tt')
            $shot.Note = [string](Save-Screen $bounds $file); $shot.File = $file
            Write-Host "  Picture saved ($($bounds.Width) x $($bounds.Height))."
        } catch { $shot.Note = 'NO PICTURE'; Write-Host "  $($_.Exception.Message)" }
        if ($shot.Note) { Write-Host "  Problem: $($shot.Note). Look yourself: $($p.Url)"; $links += "$($shot.Name): $($p.Url)" }
        $shots += $shot
        if ($p.Key -ne $OnePage.Key -or $n -eq $MaxPictures) { break }
        if ((Read-Host 'Another picture? Scroll the page, then press Enter here; type d when done') -like 'd*') { break }
    }
}
if ($links) { $links | Set-Content (Join-Path $dir 'look-yourself.txt') }

$out = Join-Path $dir 'sheet.png'
New-Sheet $shots $bounds.Width $bounds.Height $out
Write-Host "`nSheet: $out"
try { $img = [System.Drawing.Image]::FromFile($out); [System.Windows.Forms.Clipboard]::SetImage($img); $img.Dispose()
      Write-Host 'It is copied: click in a chat and press Ctrl+V.' } catch { Write-Host 'Could not copy it. Drag the sheet file into the chat instead.' }
try { Invoke-Item $out } catch { Write-Host 'Could not open it; open the file above.' }
Write-Host "Took $([int]((Get-Date) - $started).TotalSeconds) seconds. The cam tabs are still open in your browser; close them when you like."
