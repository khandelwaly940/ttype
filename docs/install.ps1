& {
    $ErrorActionPreference = 'Stop'
    $root = Join-Path $env:LOCALAPPDATA 'ttype'
    $python = Join-Path $root 'venv\Scripts\python.exe'
    $editor = Join-Path $root 'ttype'
    $launcher = Join-Path $root 'ttype.cmd'

    if (!(Test-Path $python)) {
        if (Get-Command py.exe -ErrorAction SilentlyContinue) {
            py.exe -3.12 -m venv "$root\venv"
        } else {
            python.exe -m venv "$root\venv"
        }
        if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 with venv and run the installer again.' }
    }
    & $python -m pip install --quiet --only-binary=:all: windows-curses
    if ($LASTEXITCODE -ne 0) { throw 'Could not install windows-curses for this Python version.' }

    $tempFile = Join-Path $root ([IO.Path]::GetRandomFileName())
    try {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/khandelwaly940/ttype/main/ttype' -OutFile $tempFile
        & $python $tempFile --version
        if ($LASTEXITCODE -ne 0) { throw 'The downloaded editor could not start.' }
        & $python -c 'import os,sys; os.replace(sys.argv[1],sys.argv[2])' $tempFile $editor
        if ($LASTEXITCODE -ne 0) { throw 'Could not install ttype.' }
    } finally {
        Remove-Item $tempFile -ErrorAction SilentlyContinue
    }
    Set-Content -LiteralPath $launcher -Encoding Ascii -Value '@"%~dp0venv\Scripts\python.exe" "%~dp0ttype" %*'
    $userPath = [string][Environment]::GetEnvironmentVariable('Path', 'User')
    if (($userPath -split ';') -notcontains $root) {
        [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ';' + $root), 'User')
    }
    if (($env:Path -split ';') -notcontains $root) { $env:Path = "$root;$env:Path" }

    $action = New-ScheduledTaskAction -Execute "$root\venv\Scripts\pythonw.exe" -Argument ('"' + $editor + '" --update')
    $trigger = New-ScheduledTaskTrigger -Daily -At '12:00'
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
    $user = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-ScheduledTaskPrincipal -UserId $user.Name -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName "ttype update $($user.User.Value)" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
    Write-Host 'Installed ttype with daily updates. Run ttype to start.'
}
