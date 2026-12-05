#!/bin/sh
# Carga nocturna del ETL (cron 02:00). Instalar con:  crontab etl/crontab.txt
cd "$(dirname "$0")/.." || exit 1
echo "== $(date '+%Y-%m-%d %H:%M:%S') inicio" >> logs/etl_cron.log
.venv/bin/python etl/etl_elite_retail.py >> logs/etl_cron.log 2>&1
echo "== $(date '+%Y-%m-%d %H:%M:%S') fin (código $?)" >> logs/etl_cron.log
