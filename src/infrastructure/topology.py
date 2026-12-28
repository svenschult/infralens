def generate_topology_notes(target_info, host_inventory):
    notes = ["Aus der Hostadresse allein lassen sich keine Netzwerkgrenzen ableiten."]
    roles = host_inventory.get("roles", [])

    if "Windows-System" in roles:
        notes.append("Windows-Systeme können Teil einer Domänen- oder Verwaltungsstruktur sein.")

    if "File-/SMB-Server" in roles:
        notes.append("Bei Dateifreigaben die Berechtigungen und Segmentierung prüfen.")

    if "Webserver" in roles:
        notes.append("Bei Webdiensten die vorgesehene Erreichbarkeit prüfen.")

    if "Datenbankserver" in roles:
        notes.append("Datenbankserver können sensible Informationen enthalten und sollten segmentiert werden.")

    return notes