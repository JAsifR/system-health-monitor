#!/usr/bin/env python3
"""
Advanced System Health Monitor
Real-time monitoring of CPU, RAM, Disk, Network and Processes
with per-core stats, top process tracking and CSV logging.
Author: [Jahid]
"""

import psutil
import datetime
import time
import os
import csv
import platform

# Colour output
class C:
    RED    = '\033[91m'
    GREEN  = '\033[92m'
    YELLOW = '\033[93m'
    CYAN   = '\033[96m'
    BOLD   = '\033[1m'
    END    = '\033[0m'

def get_size(bytes):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes < 1024:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024

def colour_percent(value, warn=70, crit=85):
    if value >= crit:
        return f"{C.RED}{C.BOLD}{value}%{C.END}"
    elif value >= warn:
        return f"{C.YELLOW}{value}%{C.END}"
    else:
        return f"{C.GREEN}{value}%{C.END}"

def get_system_info():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  SYSTEM INFORMATION{C.END}")
    print(f"{'='*60}")
    print(f"  OS        : {platform.system()} {platform.release()}")
    print(f"  Machine   : {platform.machine()}")
    print(f"  Processor : {platform.processor()[:50]}")
    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime    = datetime.datetime.now() - boot_time
    hours, rem = divmod(int(uptime.total_seconds()), 3600)
    mins       = rem // 60
    print(f"  Uptime    : {hours}h {mins}m")

    # Battery
    try:
        battery = psutil.sensors_battery()
        if battery:
            plugged = "Plugged in" if battery.power_plugged else "On battery"
            print(f"  Battery   : {colour_percent(battery.percent)} — {plugged}")
    except:
        pass

def check_cpu():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  CPU{C.END}")
    print(f"{'='*60}")

    total_cpu = psutil.cpu_percent(interval=1)
    per_core  = psutil.cpu_percent(interval=0, percpu=True)
    freq      = psutil.cpu_freq()
    cores     = psutil.cpu_count(logical=False)
    threads   = psutil.cpu_count(logical=True)

    print(f"  Total Usage  : {colour_percent(total_cpu)}")
    print(f"  Cores/Threads: {cores} cores / {threads} threads")
    if freq:
        print(f"  Frequency    : {freq.current:.0f} MHz (max {freq.max:.0f} MHz)")

    print(f"\n  Per-Core Usage:")
    for i, usage in enumerate(per_core):
        bar_len = int(usage / 5)
        bar     = "█" * bar_len + "░" * (20 - bar_len)
        colour  = C.RED if usage >= 85 else C.YELLOW if usage >= 70 else C.GREEN
        print(f"  Core {i:<2} [{colour}{bar}{C.END}] {usage}%")

    return total_cpu

def check_ram():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  MEMORY (RAM){C.END}")
    print(f"{'='*60}")

    ram  = psutil.virtual_memory()
    swap = psutil.swap_memory()

    print(f"  RAM Used   : {colour_percent(ram.percent)} ({get_size(ram.used)} / {get_size(ram.total)})")
    print(f"  RAM Free   : {get_size(ram.available)}")
    print(f"  Swap Used  : {colour_percent(swap.percent)} ({get_size(swap.used)} / {get_size(swap.total)})")

    return ram.percent

def check_disk():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  DISK{C.END}")
    print(f"{'='*60}")

    alerts = []
    partitions = psutil.disk_partitions()
    for p in partitions:
        try:
            usage = psutil.disk_usage(p.mountpoint)
            status = colour_percent(usage.percent, warn=70, crit=85)
            print(f"  {p.mountpoint:<15} {status} used — {get_size(usage.used)} / {get_size(usage.total)} free: {get_size(usage.free)}")
            if usage.percent >= 85:
                alerts.append(f"Disk {p.mountpoint} is {usage.percent}% full!")
        except:
            pass

    # Disk I/O
    try:
        io = psutil.disk_io_counters()
        print(f"\n  Read  Total : {get_size(io.read_bytes)}")
        print(f"  Write Total : {get_size(io.write_bytes)}")
    except:
        pass

    return alerts

def check_network():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  NETWORK{C.END}")
    print(f"{'='*60}")

    # Snapshot for speed calculation
    net1 = psutil.net_io_counters()
    time.sleep(1)
    net2 = psutil.net_io_counters()

    sent_speed = net2.bytes_sent - net1.bytes_sent
    recv_speed = net2.bytes_recv - net1.bytes_recv

    print(f"  Upload Speed   : {get_size(sent_speed)}/s")
    print(f"  Download Speed : {get_size(recv_speed)}/s")
    print(f"  Total Sent     : {get_size(net2.bytes_sent)}")
    print(f"  Total Received : {get_size(net2.bytes_recv)}")
    print(f"  Packets Sent   : {net2.packets_sent:,}")
    print(f"  Packets Recv   : {net2.packets_recv:,}")

def check_top_processes():
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  TOP 5 PROCESSES BY CPU{C.END}")
    print(f"{'='*60}")
    print(f"  {'PID':<8} {'NAME':<25} {'CPU%':<8} {'RAM'}")

    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
        try:
            procs.append(p.info)
        except:
            pass

    # Sort by CPU
    top_cpu = sorted(procs, key=lambda x: x['cpu_percent'] or 0, reverse=True)[:5]
    for p in top_cpu:
        ram = get_size(p['memory_info'].rss) if p['memory_info'] else 'N/A'
        cpu = p['cpu_percent'] or 0
        colour = C.RED if cpu >= 50 else C.YELLOW if cpu >= 20 else C.GREEN
        print(f"  {p['pid']:<8} {(p['name'] or 'Unknown')[:24]:<25} {colour}{cpu:<8}{C.END} {ram}")

    print(f"\n{C.BOLD}  TOP 5 PROCESSES BY RAM{C.END}")
    print(f"{'='*60}")
    print(f"  {'PID':<8} {'NAME':<25} {'CPU%':<8} {'RAM'}")

    top_ram = sorted(procs, key=lambda x: x['memory_info'].rss if x['memory_info'] else 0, reverse=True)[:5]
    for p in top_ram:
        ram = get_size(p['memory_info'].rss) if p['memory_info'] else 'N/A'
        cpu = p['cpu_percent'] or 0
        print(f"  {p['pid']:<8} {(p['name'] or 'Unknown')[:24]:<25} {cpu:<8} {C.CYAN}{ram}{C.END}")

def save_log(cpu, ram, disk_alerts):
    os.makedirs("health_logs", exist_ok=True)
    log_file = "health_logs/system_health_log.csv"
    file_exists = os.path.exists(log_file)
    with open(log_file, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "CPU%", "RAM%", "Alerts"])
        writer.writerow([
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            cpu, ram,
            "; ".join(disk_alerts) if disk_alerts else "None"
        ])

def print_summary(cpu, ram, disk_alerts, all_alerts):
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  HEALTH SUMMARY{C.END}")
    print(f"{'='*60}")

    all_alerts = list(all_alerts)
    if cpu >= 85:
        all_alerts.append(f"CPU critically high: {cpu}%")
    if ram >= 85:
        all_alerts.append(f"RAM critically high: {ram}%")
    all_alerts += disk_alerts

    if all_alerts:
        print(f"  {C.RED}{C.BOLD}⚠  ALERTS:{C.END}")
        for alert in all_alerts:
            print(f"  {C.RED}  • {alert}{C.END}")
    else:
        print(f"  {C.GREEN}✅ All systems healthy — no issues detected{C.END}")

    print(f"{'='*60}\n")

def run_monitor(interval=15, runs=3):
    print(f"\n{C.BOLD}{'='*60}{C.END}")
    print(f"{C.BOLD}  ADVANCED SYSTEM HEALTH MONITOR{C.END}")
    print(f"  Press Ctrl+C to stop at any time")
    print(f"{'='*60}")

    get_system_info()

    try:
        for i in range(runs):
            print(f"\n\n{C.CYAN}{C.BOLD}  ── SCAN {i+1} of {runs} — {datetime.datetime.now().strftime('%H:%M:%S')} ──{C.END}")

            cpu         = check_cpu()
            ram         = check_ram()
            disk_alerts = check_disk()
            check_network()
            check_top_processes()
            print_summary(cpu, ram, disk_alerts, [])
            save_log(cpu, ram, disk_alerts)

            print(f"  📄 Log saved to: {C.CYAN}health_logs/system_health_log.csv{C.END}")

            if i < runs - 1:
                print(f"\n  Next scan in {interval} seconds... (Ctrl+C to stop)\n")
                time.sleep(interval)

    except KeyboardInterrupt:
        print(f"\n\n  {C.YELLOW}Monitor stopped by user.{C.END}\n")

run_monitor(interval=15, runs=3)
