#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-start}" in
start) docker compose config --quiet; docker compose up -d; echo 'Wait for: docker compose logs -f create-site. Then open http://localhost:8080 (Administrator / admin). Complete setup wizard per README-FIRST.md.' ;;
load|verify)
 docker compose cp . backend:/home/frappe/frappe-bench/ebs_project
 task=seed; [[ "$1" == verify ]] && task=verify
 docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python /home/frappe/frappe-bench/ebs_project/scripts/runner.py "$task"
 docker compose cp backend:/home/frappe/frappe-bench/ebs_project/outputs/. ./outputs ;;
stop) docker compose stop ;;
backup) docker compose exec -T backend bench --site frontend backup --with-files; docker compose cp backend:/home/frappe/frappe-bench/sites/frontend/private/backups ./outputs/backups ;;
*) echo 'Usage: bash run.sh start|load|verify|stop|backup'; exit 2 ;;
esac
