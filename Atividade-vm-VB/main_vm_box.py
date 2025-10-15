import virtualbox
import os
import time

vbox = virtualbox.VirtualBox()

print("vms disponiveis")
for machine in vbox.machines:
    print(f" - {machine.name}")

vm_name = "vm_python_auto"

try:
    vm = vbox.find_machine(vm_name)
    print(f"VM '{vm_name}' encontrada.")
except Exception:
    print(f'\nVM "{vm_name}" não encontrada. Criando nova VM...\n')

    settings_file = os.path.join("C:\\Users\\adm\\VirtualBox VMs", vm_name, f"{vm_name}.vbox")

    vm = vbox.create_machine(
        settings_file,    
        vm_name,
        [''],
        'Other_64',
        ''
    )

    vbox.register_machine(vm)

    medium = vbox.create_medium(
        "VDI",
        os.path.join("C:\\Users\\adm\\VirtualBox VMs", vm_name, "vm_python_auto_disk.vdi"),
        virtualbox.library.AccessMode.read_write,
        virtualbox.library.DeviceType.hard_disk
    )

    medium.create_base_storage(10240 * (1024 ** 2), [])

    with vm.create_session() as session:
        session.machine.attach_device("SATA", 0, 0, virtualbox.library.DeviceType.hard_disk, medium)
        session.machine.save_settings()

session = virtualbox.Session()
progress = vm.launch_vm_process(session, "gui", [])
progress.wait_for_completion(-1)

print(f"\n✅ vm '{vm_name}' iniciada")
