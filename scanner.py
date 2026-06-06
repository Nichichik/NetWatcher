import asyncio
import json
import os
import re
from sqlalchemy.orm import Session
from database import SessionLocal
from models import DiscoveredPort
from notifier import send_telegram_message
from config import settings


class NetworkScanner:
    def __init__(self):
        self.target = settings.scan_range
        self.ports = settings.scan_ports
        self.masscan_path = "/opt/homebrew/bin/masscan"
        self.nmap_path = "/opt/homebrew/bin/nmap"

    async def run_masscan(self):
        output_file = "scan_res.json"
        command = [
            "sudo", self.masscan_path,
            self.target, "-p", self.ports,
            "--rate", "500", "--wait", "2", "-oJ", output_file
        ]

        process = await asyncio.create_subprocess_exec(*command)
        await process.wait()

        if os.path.exists(output_file):
            with open(output_file, "r") as f:
                data = f.read()
                return json.loads(data) if data else []
        return []

    async def get_nmap_details(self, ip, port, semaphore):
        async with semaphore:
            try:
                command = [self.nmap_path, "-sV", "--version-intensity", "5", "-p", str(port), ip]
                process = await asyncio.create_subprocess_exec(
                    *command,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )

                stdout, _ = await asyncio.wait_for(process.communicate(), timeout=40)
                output = stdout.decode('utf-8')

                service, banner = "Unknown", "N/A"
                for line in output.split('\n'):
                    if f"{port}/tcp" in line and "open" in line:
                        parts = re.split(r'\s+', line.strip())
                        if len(parts) >= 3:
                            service = parts[2]
                            banner = " ".join(parts[3:]) if len(parts) > 3 else "N/A"

                return {"ip": ip, "port": port, "service": service, "banner": banner}
            except Exception as e:
                return {"ip": ip, "port": port, "service": "Error", "banner": str(e)}

    async def process(self):
        raw_results = await self.run_masscan()
        if not raw_results:
            print("No targets discovered.")
            return

        db: Session = SessionLocal()
        tasks = []
        semaphore = asyncio.Semaphore(20)

        for item in raw_results:
            ip = item['ip']
            for p in item['ports']:
                port = p['port']
                exists = db.query(DiscoveredPort).filter(
                    DiscoveredPort.ip == ip, DiscoveredPort.port == port
                ).first()

                if not exists:
                    tasks.append(self.get_nmap_details(ip, port, semaphore))

        if not tasks:
            print("No new ports identified.")
            db.close()
            return

        print(f"Analyzing {len(tasks)} new ports...")
        final_results = await asyncio.gather(*tasks)

        report_lines = []
        for res in final_results:
            new_entry = DiscoveredPort(
                ip=res['ip'],
                port=res['port'],
                service=res['service'],
                banner=res['banner']
            )
            db.add(new_entry)
            if res['service'] != "Error":
                report_lines.append(f"IP: <code>{res['ip']}:{res['port']}</code> - Service: <b>{res['service']}</b>")

        db.commit()
        db.close()

        if report_lines:
            summary = "<b>NETWORK SCAN REPORT</b>\n\n" + "\n".join(report_lines[:20])
            send_telegram_message(summary)
            print("Notification sent.")


if __name__ == "__main__":
    scanner = NetworkScanner()
    asyncio.run(scanner.process())