import csv, xml.etree.ElementTree as ET
C = "{http://midpoint.evolveum.com/xml/ns/public/common/common-3}"
def objs(path, tag): return ET.parse(path).getroot().iter(C + tag)
def txt(e, tag):
    x = e.find(C + tag)
    return (x.text or "").strip() if x is not None else ""
roles = {r.get("oid"): txt(r, "name") for r in objs("/x/export-roles.xml", "role")}
with open("/x/export-roles.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["oid", "nom", "type", "description", "inductions"])
    for r in objs("/x/export-roles.xml", "role"):
        arch = [a.find(C+"targetRef").get("oid") for a in r.findall(C+"assignment") if a.find(C+"targetRef") is not None]
        kind = "Rôle applicatif" if "00000000-0000-0000-0000-000000000328" in arch else "Rôle métier" if "00000000-0000-0000-0000-000000000321" in arch else "Système"
        ind = []
        for i in r.findall(C+"inducement"):
            t = i.find(C+"targetRef")
            if t is not None: ind.append(roles.get(t.get("oid"), t.get("oid")))
            elif i.find(C+"construction") is not None: ind.append("Compte Odoo, groupes " + ",".join(v.text for v in i.iter(C+"value") if v.text))
        w.writerow([r.get("oid"), txt(r, "name"), kind, txt(r, "description"), " | ".join(ind)])
with open("/x/export-attributions.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["login", "nom complet", "matricule", "statut", "rôles attribués", "rôles effectifs (directs + induits)"])
    for u in objs("/x/export-users.xml", "user"):
        direct = [roles[a.find(C+"targetRef").get("oid")] for a in u.findall(C+"assignment") if a.find(C+"targetRef") is not None and a.find(C+"targetRef").get("oid") in roles]
        eff = sorted({roles[m.get("oid")] for m in u.findall(C+"roleMembershipRef") if m.get("oid") in roles})
        act = u.find(C+"activation")
        w.writerow([txt(u,"name"), txt(u,"fullName"), txt(u,"personalNumber"), txt(act,"effectiveStatus") if act is not None else "", " | ".join(direct), " | ".join(eff)])
print("OK : exports/export-roles.csv et exports/export-attributions.csv")
