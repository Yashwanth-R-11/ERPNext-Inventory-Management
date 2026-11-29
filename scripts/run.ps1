param([ValidateSet('start','load','verify','stop','backup')][string]$Action='start')
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function Docker-Run { & docker @args; if ($LASTEXITCODE -ne 0) { throw "Docker command failed (exit $LASTEXITCODE). Keep this window open and read the error above." } }
try {
    Docker-Run info --format '{{.ServerVersion}}'
    Docker-Run compose version
    if ($Action -eq 'start') {
        Docker-Run compose config --quiet
        Docker-Run compose up -d
        Write-Host 'Waiting for ERPNext site creation. First download/setup can take 10-30 minutes.'
        $ready=$false
        for ($i=0; $i -lt 180; $i++) {
            try { $r=Invoke-WebRequest 'http://localhost:8080/login' -UseBasicParsing -TimeoutSec 8; if ($r.StatusCode -eq 200) {$ready=$true;break} } catch {}
            Start-Sleep 5
        }
        if (-not $ready) { Docker-Run compose logs --tail 60 create-site; throw 'Site not ready yet. See docs/TROUBLESHOOTING.md and rerun START.' }
        Start-Process 'http://localhost:8080'
        Write-Host 'Login: Administrator / admin. Finish the setup wizard using README-FIRST.md before LOAD-DEMO.'
    } elseif ($Action -eq 'stop') {
        Docker-Run compose stop
    } elseif ($Action -eq 'backup') {
        Docker-Run compose exec -T backend bench --site frontend backup --with-files
        Docker-Run compose cp backend:/home/frappe/frappe-bench/sites/frontend/private/backups ./outputs/backups
    } else {
        Docker-Run compose exec -T --user root backend chown -R frappe /home/frappe/frappe-bench/ebs_project/outputs
        $task=if ($Action -eq 'load') {'seed'} else {'verify'}
        Docker-Run compose exec -T backend /home/frappe/frappe-bench/env/bin/python /home/frappe/frappe-bench/ebs_project/scripts/runner.py $task
        Docker-Run compose cp backend:/home/frappe/frappe-bench/ebs_project/outputs/. ./outputs
        Write-Host 'Done. Results are in outputs.'
    }
} catch { Write-Host $_ -ForegroundColor Red; exit 1 }
