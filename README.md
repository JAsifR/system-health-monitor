# Advanced System Health Monitor

A real-time system monitoring tool that tracks CPU, RAM, disk, network and running processes with alerts, per-core stats and CSV logging.

## Features
- Real-time CPU usage with per-core breakdown and visual bar chart
- RAM and swap memory monitoring
- Disk usage across all partitions with I/O stats
- Live network upload/download speed
- Top 5 processes by CPU and RAM usage
- Colour coded alerts for high usage thresholds
- Logs all metrics to CSV for historical analysis
- System info including OS, uptime and battery status

## Technologies
- Python 3
- psutil
- datetime, csv, os, platform

## Usage
```bash
pip install psutil
python system_health.py
```

## Skills Demonstrated
- System administration and monitoring
- Python automation
- Data logging and CSV reporting
- IT support diagnostics and troubleshooting
