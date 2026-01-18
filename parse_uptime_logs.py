#!/usr/bin/env python3
"""
parse_uptime_logs.py

Script para analisar logs de uptime/incidentes e gerar métricas por hora.

Este script lê um arquivo de log de uptime no formato:
YYYY-MM-DD HH:MM:SS <host>: <status>

onde <status> pode ser "UP" ou "DOWN". Ele calcula, para cada host,
o número de ocorrências UP e DOWN por hora e gera um CSV de saída.

Uso:
    python parse_uptime_logs.py --input logs.txt --output metrics.csv

Parâmetros:
    --input: caminho para o arquivo de log de entrada.
    --output: caminho para o arquivo CSV de saída. Se omitido, gera "metrics_<data>.csv".
    --encoding: (opcional) encoding do arquivo de log (default 'utf-8').

Criado em 2026-01-18.
"""

import argparse
import csv
from collections import defaultdict
from datetime import datetime
import os


def parse_arguments():
    parser = argparse.ArgumentParser(description="Gerar métricas por hora a partir de logs de uptime")
    parser.add_argument("--input", "-i", required=True, help="Arquivo de log de entrada")
    parser.add_argument("--output", "-o", help="Arquivo CSV de saída (default: metrics_<data>.csv)")
    parser.add_argument("--encoding", "-e", default="utf-8", help="Encoding do arquivo de log")
    return parser.parse_args()


def parse_log_line(line):
    # Espera formato: 'YYYY-MM-DD HH:MM:SS host: STATUS'
    try:
        timestamp_str, rest = line.strip().split(" ", 1)
        # Recolhe a hora completa (YYYY-MM-DD HH:MM:SS)
        time_part, remainder = rest.split(" ", 1)
        timestamp_str += " " + time_part
        host_part, status = remainder.rsplit(":", 1)
        host = host_part.strip()
        status = status.strip().upper()
        timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        return host, timestamp, status
    except ValueError:
        return None


def process_log_file(path, encoding):
    metrics = defaultdict(lambda: defaultdict(lambda: {"UP": 0, "DOWN": 0}))
    with open(path, "r", encoding=encoding) as f:
        for line in f:
            parsed = parse_log_line(line)
            if not parsed:
                continue
            host, timestamp, status = parsed
            hour_key = timestamp.replace(minute=0, second=0, microsecond=0)
            if status not in ("UP", "DOWN"):
                continue
            metrics[host][hour_key][status] += 1
    return metrics


def export_metrics(metrics, output_path):
    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["host", "hour", "up_count", "down_count"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for host, hours in metrics.items():
            for hour, counts in sorted(hours.items()):
                writer.writerow({
                    "host": host,
                    "hour": hour.strftime("%Y-%m-%d %H:%M:%S"),
                    "up_count": counts["UP"],
                    "down_count": counts["DOWN"],
                })


def main():
    args = parse_arguments()
    output = args.output
    if not output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = f"metrics_{timestamp}.csv"
    metrics = process_log_file(args.input, args.encoding)
    export_metrics(metrics, output)
    print(f"Métricas exportadas para: {output}")


if __name__ == "__main__":
    main()
