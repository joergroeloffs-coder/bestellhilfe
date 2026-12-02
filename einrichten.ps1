# Richtet den Wochenlauf auf diesem PC ein (einmal pro PC ausfuehren).
# Voraussetzungen: Python und Git sind installiert, Git darf zu GitHub hochladen.
# Aufruf in PowerShell:  powershell -ExecutionPolicy Bypass -File einrichten.ps1
# Legt eine eigene Kopie des Repos unter %USERPROFILE%\Bestellhilfe-Abruf\repo an (nicht im OneDrive, nicht in AppData)
# und eine geplante Aufgabe "Bestellhilfe Angebote": Mittwoch 6 Uhr, Nachholen um 9 Uhr und bei jeder Anmeldung;
# war der PC aus, laeuft sie beim naechsten Einschalten. Ohne neue Angebote ist sie nach Sekunden fertig.

$ErrorActionPreference = 'Stop'
$ziel = Join-Path $env:USERPROFILE 'Bestellhilfe-Abruf\repo'
if (-not (Test-Path (Join-Path $ziel '.git'))) {
    New-Item -ItemType Directory -Force (Split-Path $ziel) | Out-Null
    git clone https://github.com/joergroeloffs-coder/bestellhilfe.git $ziel
    if ($LASTEXITCODE -ne 0) { throw 'git clone fehlgeschlagen' }
}

$skript = Join-Path $ziel 'wochenlauf.ps1'
$aktion = New-ScheduledTaskAction -Execute 'powershell.exe' `
    -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$skript`""
$anmeldung = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$anmeldung.Delay = 'PT2M'   # 2 Minuten nach der Anmeldung
$ausloeser = @(
    (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Wednesday -At '06:00'),
    (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Wednesday -At '09:00'),
    $anmeldung
)
# Keine Bedingung "nur mit Netz": wochenlauf.ps1 wartet selbst bis zu 5 Minuten auf das Netz.
$einst = New-ScheduledTaskSettingsSet -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'Bestellhilfe Angebote' -Action $aktion -Trigger $ausloeser -Settings $einst `
    -Description 'Holt mittwochs die aktuellen EDEKA-Angebote und laedt die Bestellhilfe hoch (wochenlauf.ps1).' -Force | Out-Null
Write-Host "Eingerichtet. Repo: $ziel  Protokoll: $(Split-Path $ziel)\lauf.log"
