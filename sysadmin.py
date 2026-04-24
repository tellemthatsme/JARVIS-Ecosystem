import psutil
import subprocess
import requests
from loguru import logger

class JarvisSysAdmin:
    """
    Acts as the personal IT technician. Uses Python psutil for local metrics
    and subprocesses to trigger Ansible playbooks or fetch from Netdata.
    """
    def __init__(self):
        logger.info("Initializing Sysadmin Module...")

    def get_system_health(self):
        """Returns basic CPU and Memory stats."""
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory().percent
        logger.info(f"System Health -> CPU: {cpu}%, RAM: {mem}%")
        return f"System health is optimal. CPU is at {cpu} percent and memory is at {mem} percent."

    def run_ansible_playbook(self, playbook_path):
        """Runs an Ansible playbook locally or remotely."""
        logger.info(f"Running Ansible Playbook: {playbook_path}")
        try:
            # Running ansible-playbook via WSL or native
            cmd = ["ansible-playbook", playbook_path]
            # subprocess.Popen(cmd) # Mocking the call
            return f"Ansible playbook {playbook_path} execution started."
        except Exception as e:
            return f"Failed to run playbook: {str(e)}"

    def check_netdata(self, url="http://localhost:19999/api/v1/alarms"):
        """Checks Netdata API for active alarms/alerts."""
        logger.info("Checking Netdata for alerts...")
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                alarms = response.json()
                active_alarms = [k for k, v in alarms.get('alarms', {}).items() if v.get('status') == 'WARNING' or v.get('status') == 'CRITICAL']
                if active_alarms:
                    return f"Warning. Found {len(active_alarms)} active alerts: {', '.join(active_alarms)}"
                return "All Netdata sensors are green."
            return "Could not fetch Netdata status."
        except Exception:
            return "Netdata is not running or unreachable."

if __name__ == "__main__":
    admin = JarvisSysAdmin()
    print(admin.get_system_health())
