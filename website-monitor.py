import requests
import smtplib
import os
import paramiko
import linode_api4
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()
EMAIL_ADDRESS = os.environ.get('EMAIL_ADDRESS')
EMAIL_PWD = os.environ.get('EMAIL_PWD')
LINODE_TOKEN = os.environ.get('LINODE_TOKEN')
LINODE_ID = os.environ.get('LINODE_ID')

# Configuration
URL = 'http://172-232-111-123.ip.linodeusercontent.com:8080/'
SSH_HOST = '172.232.111.123'
CONTAINER_ID = 'db9ae153fe17'
MY_EMAIL = "anthonyzottor@gmail.com"

def send_alert(message):
    """Sends email notification of actions taken."""
    msg = f"Subject: INFRASTRUCTURE ALERT: Recovery Action Taken\n\n{message}"
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PWD) 
            server.sendmail(EMAIL_ADDRESS, MY_EMAIL, msg)
            print("Alert email sent.")
    except Exception as e:
        print(f"Failed to send email: {e}")

def reboot_linode():
    """Level 2: Full Hardware Reboot via Linode Management API."""
    print("Escalating to Linode Hardware Reboot...")
    try:
        client = linode_api4.LinodeClient(LINODE_TOKEN)
        # Ensure ID is an integer
        my_linode = client.load(linode_api4.Instance, int(LINODE_ID))
        my_linode.reboot()
        return "SUCCESS: Linode hardware reboot initiated."
    except Exception as e:
        return f"FAILED: Linode API reboot attempt failed: {e}"

def recover_container():
    """Level 1: SSH into server and restart the Docker container."""
    print(f"Attempting to restart container {CONTAINER_ID} via SSH...")
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(
            hostname=SSH_HOST, 
            username='root', 
            key_filename=os.path.expanduser('~/.ssh/id_ed25519'),
            timeout=15 # Fail if server doesn't respond quickly
        )
        
        # Use 'restart' to handle both stopped and hung containers
        cmd = f'docker restart {CONTAINER_ID}'
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        output = stdout.read().decode()
        error = stderr.read().decode()
        ssh.close()
        
        return True, f"SSH Recovery Output: {output} {error}"
    except Exception as e:
        return False, f"SSH connection failed: {e}"

# --- Main Execution Logic ---


try:
    print(f"Checking status of {URL}...")
    response = requests.get(URL, timeout=10)
    
    if response.status_code == 200:
        print("Application is healthy!")
    else:
        # App is reachable but returning an error (e.g., 500, 404)
        print(f"App returned status {response.status_code}. Initiating recovery...")
        success, log = recover_container()
        
        if not success:
            reboot_log = reboot_linode()
            log += f"\n{reboot_log}"
            
        send_alert(f"Application Issue (Status {response.status_code})\n\n{log}")

except Exception as e:
    # Server is likely down, unreachable, or DNS is failing
    print(f"Critical connection error: {e}")
    success, log = recover_container()
    
    if not success:
        reboot_log = reboot_linode()
        log += f"\n{reboot_log}"
        
    send_alert(f"Critical Connection Error: {e}\n\n{log}")

print("Script execution finished.")