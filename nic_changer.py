import ctypes
import subprocess


def is_admin():
    """Patikrina, ar skriptas paleistas su Administratoriaus teisėmis."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def show_interfaces():
    """Parodo visus tinklo adapterius (NIC) ir jų dabartinę būseną."""
    print("\n--- Tinklo adapterių sąrašas ---")
    subprocess.run(["netsh", "interface", "show", "interface"], check=False)
    print("\n--- Dabartinė IP konfigūracija ---")
    subprocess.run(["netsh", "interface", "ip", "show", "config"], check=False)


def set_static_ip(interface_name, ip_address, subnet_mask, gateway):
    """Nustato statinį IP adresą, kaukę ir numatytąjį šliuzą (Gateway)."""
    cmd = [
        "netsh",
        "interface",
        "ip",
        "set",
        "address",
        f"name={interface_name}",
        "static",
        ip_address,
        subnet_mask,
        gateway,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(
            f"\n[OK] Statinis IP ({ip_address}) sėkmingai priskirtas adapteriui '{interface_name}'."
        )
    else:
        print(f"\n[KLAIDA] Nepavyko pakeisti IP: {result.stderr.strip()}")


def set_dhcp(interface_name):
    """Įjungia automatinį IP ir DNS gavimą per DHCP."""
    cmd_ip = [
        "netsh",
        "interface",
        "ip",
        "set",
        "address",
        f"name={interface_name}",
        "dhcp",
    ]
    cmd_dns = [
        "netsh",
        "interface",
        "ip",
        "set",
        "dns",
        f"name={interface_name}",
        "dhcp",
    ]

    res_ip = subprocess.run(cmd_ip, capture_output=True, text=True)
    res_dns = subprocess.run(cmd_dns, capture_output=True, text=True)

    if res_ip.returncode == 0 and res_dns.returncode == 0:
        print(
            f"\n[OK] Adapteriui '{interface_name}' sėkmingai įjungtas DHCP (IP ir DNS)."
        )
    else:
        print("\n[KLAIDA] Nepavyko įjungti DHCP.")


def set_dns(interface_name, primary_dns, secondary_dns=None):
    """Nustato statinius DNS serverius."""
    cmd_primary = [
        "netsh",
        "interface",
        "ip",
        "set",
        "dns",
        f"name={interface_name}",
        "static",
        primary_dns,
    ]
    res1 = subprocess.run(cmd_primary, capture_output=True, text=True)

    if res1.returncode == 0:
        print(f"\n[OK] Pirminis DNS ({primary_dns}) nustatytas.")
        if secondary_dns:
            cmd_sec = [
                "netsh",
                "interface",
                "ip",
                "add",
                "dns",
                f"name={interface_name}",
                secondary_dns,
                "index=2",
            ]
            res2 = subprocess.run(cmd_sec, capture_output=True, text=True)
            if res2.returncode == 0:
                print(f"[OK] Antrinis DNS ({secondary_dns}) pridėtas.")
    else:
        print(f"\n[KLAIDA] Nepavyko pakeisti DNS: {res1.stderr.strip()}")


def main():
    if not is_admin():
        print("[ĮSPĖJIMAS] Skriptas paleistas BE Administratoriaus teisių!")
        print(
            "Norint keisti tinklo parametrus, paleiskite terminalą kaip Administratorius.\n"
        )

    while True:
        print("\n==========================================")
        print("   Windows Tinklo Parametrų Valdymas")
        print("==========================================")
        print("1. Rodyti tinklo adapterius ir konfigūraciją")
        print("2. Nustatyti statinį IP adresą")
        print("3. Nustatyti statinį DNS")
        print("4. Įjungti automatinį gavimą (DHCP)")
        print("0. Išeiti")

        choice = input("\nPasirinkite veiksmą (0-4): ").strip()

        if choice == "1":
            show_interfaces()
        elif choice == "2":
            nic = input(
                "Įveskite adapterio pavadinimą (pvz., Ethernet arba Wi-Fi): "
            ).strip()
            ip = input("Įveskite naują IP adresą (pvz., 192.168.1.150): ").strip()
            mask = input(
                "Įveskite potinklio kaukę (pvz., 255.255.255.0): "
            ).strip()
            gw = input(
                "Įveskite numatytąjį šliuzą / Gateway (pvz., 192.168.1.1): "
            ).strip()
            set_static_ip(nic, ip, mask, gw)
        elif choice == "3":
            nic = input(
                "Įveskite adapterio pavadinimą (pvz., Ethernet arba Wi-Fi): "
            ).strip()
            dns1 = input("Įveskite pirminį DNS (pvz., 8.8.8.8): ").strip()
            dns2 = input(
                "Įveskite antrinį DNS (palikite tuščią, jei nereikia, pvz., 1.1.1.1): "
            ).strip()
            set_dns(nic, dns1, dns2 if dns2 else None)
        elif choice == "4":
            nic = input(
                "Įveskite adapterio pavadinimą (pvz., Ethernet arba Wi-Fi): "
            ).strip()
            set_dhcp(nic)
        elif choice == "0":
            print("Programa baigia darbą.")
            break
        else:
            print("Neteisingas pasirinkimas. Bandykite dar kartą.")


if __name__ == "__main__":
    main()
