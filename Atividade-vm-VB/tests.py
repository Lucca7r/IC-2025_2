import virtualbox
vbox = virtualbox.VirtualBox()
print([os.id_p for os in vbox.guest_os_types])
