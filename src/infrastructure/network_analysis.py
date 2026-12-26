import ipaddress


def analyze_network(target_info):
    results = []

    ip = target_info.get("ip", "")

    try:
        ip_obj = ipaddress.ip_address(ip)

        private_ranges = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
        if any(ip_obj in ipaddress.ip_network(block) for block in private_ranges):
            results.append("Privater IPv4-Adressbereich. Interne Netzzugehörigkeit ungeprüft.")
        results.append("Die Adresse allein belegt keine Erreichbarkeit von außen.")

    except ValueError:
        results.append("Netzwerk-Analyse nicht möglich")

    return results