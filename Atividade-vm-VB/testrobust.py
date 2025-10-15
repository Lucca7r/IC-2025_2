import os
import shutil
import subprocess
import sys
import time

VM_NAME = "vm_python_auto"
OS_TYPE_ID = "Other_64"   
RAM_MB = "2048"
CPUS = "2"
DISK_SIZE_MB = "10240"
BASE_FOLDER = os.path.join(os.path.expanduser("~"), "VirtualBox VMs")
VM_FOLDER = os.path.join(BASE_FOLDER, VM_NAME)
DISK_FILE = os.path.join(VM_FOLDER, f"{VM_NAME}_disk.vdi")

ISO_FILE = r"D:\ubuntu-24.04.3-desktop-amd64.iso"

USER_NAME = "vboxuser"
PASSWORD = "changeme"
FULL_NAME = "VirtualBox User"
TIMEZONE = "America/Sao_Paulo"
HOSTNAME = "vm-python-auto"

candidates = [
    os.environ.get("VBOXMANAGE_PATH", ""),
    r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe",
    r"C:\Program Files (x86)\Oracle\VirtualBox\VBoxManage.exe",
    shutil.which("VBoxManage") or "",
]
VBOXMANAGE = next((p for p in candidates if p and os.path.exists(p)), None)
if not VBOXMANAGE:
    print("Erro: VBoxManage não encontrado. Defina VBOXMANAGE_PATH ou adicione ao PATH.")
    sys.exit(1)

def run(cmd, check=True, print_stdout=True):
    print("▶", " ".join(cmd))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if print_stdout and proc.stdout:
        print(proc.stdout.strip())
    if check and proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr.strip())
        raise subprocess.CalledProcessError(proc.returncode, cmd, output=proc.stdout, stderr=proc.stderr)
    return proc.stdout.strip()

def vm_is_running(name):
    out = run([VBOXMANAGE, "list", "runningvms"], check=False, print_stdout=False)
    return any(line.startswith(f"\"{name}\"") for line in out.splitlines())

def ensure_powered_off(name, timeout=120, method="acpi"):
    if not vm_is_running(name):
        return
    if method == "acpi":
        run([VBOXMANAGE, "controlvm", name, "acpipowerbutton"])
    elif method == "savestate":
        run([VBOXMANAGE, "controlvm", name, "savestate"])
    elif method == "poweroff":
        run([VBOXMANAGE, "controlvm", name, "poweroff"])
    # aguarda desligar
    start = time.time()
    while vm_is_running(name):
        if time.time() - start > timeout:
            # fallback forçado
            run([VBOXMANAGE, "controlvm", name, "poweroff"])
            break
        time.sleep(2)


run([VBOXMANAGE, "list", "vms"])
run([VBOXMANAGE, "list", "runningvms"])


os.makedirs(VM_FOLDER, exist_ok=True)
exists = True
try:
    run([VBOXMANAGE, "showvminfo", VM_NAME])
except subprocess.CalledProcessError:
    exists = False

if not exists:
    run([VBOXMANAGE, "createvm", "--name", VM_NAME, "--ostype", OS_TYPE_ID, "--register", "--basefolder", BASE_FOLDER])


ensure_powered_off(VM_NAME, method="acpi")  


run([VBOXMANAGE, "modifyvm", VM_NAME, "--memory", RAM_MB, "--cpus", CPUS])


try:
    run([VBOXMANAGE, "storagectl", VM_NAME, "--name", "SATA Controller", "--add", "sata", "--controller", "IntelAhci"], check=False)
except subprocess.CalledProcessError:
    pass

if not os.path.exists(DISK_FILE):
    run([VBOXMANAGE, "createmedium", "disk", "--filename", DISK_FILE, "--size", DISK_SIZE_MB])

run([VBOXMANAGE, "storageattach", VM_NAME, "--storagectl", "SATA Controller",
     "--port", "0", "--device", "0", "--type", "hdd", "--medium", DISK_FILE])


if not os.path.exists(ISO_FILE):
    print(f"Erro: ISO não encontrada em {ISO_FILE}")
    sys.exit(1)

HOSTNAME = "vm-python-auto.localdomain" 

run([
    VBOXMANAGE, "unattended", "install", VM_NAME,
    f"--iso={ISO_FILE}",
    f"--user={USER_NAME}",
    f"--password={PASSWORD}",
    f"--full-user-name={FULL_NAME}",
    f"--time-zone={TIMEZONE}",
    f"--hostname={HOSTNAME}",         
    "--install-additions",
    "--start-vm=gui"
])
print("✅ VM pronta: configurada e instalação do SO iniciada.")
