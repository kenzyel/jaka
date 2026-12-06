$ErrorActionPreference = "Stop"
$baseDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$vbsTarget = Join-Path $baseDir "JAKA-Desktop.vbs"
$iconPath = Join-Path $baseDir "jaka\assets\jaka.ico"

if (-not (Test-Path $vbsTarget)) {
    Write-Error "JAKA-Desktop.vbs not found in $baseDir"
    exit 1
}

$wsh = New-Object -ComObject WScript.Shell
$locations = @(
    (Join-Path ([Environment]::GetFolderPath("Desktop")) "JAKA Studio.lnk"),
    (Join-Path ([Environment]::GetFolderPath("Programs")) "JAKA Studio.lnk")
)

foreach ($lnkPath in $locations) {
    $sc = $wsh.CreateShortcut($lnkPath)
    $sc.TargetPath = "wscript.exe"
    $sc.Arguments = "`"$vbsTarget`""
    $sc.WorkingDirectory = $baseDir
    $sc.Description = "JAKA — Local Video Studio & AI Clipper"
    if (Test-Path $iconPath) {
        $sc.IconLocation = $iconPath
    }
    $sc.Save()
    Write-Host "Created shortcut: $lnkPath"
}
