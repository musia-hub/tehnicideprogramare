import argparse, json, os

def citeste_linii(cale):
    with open(cale, encoding="utf-8") as f:
        linii = []
        for linie in f:
            linie_curatata = linie.strip()
            if linie_curatata and not linie_curatata.startswith("#"):
                linii.append(linie_curatata)
        return linii
cai = citeste_linii("start/suid.txt")
print("A1: linii SUID:", len(cai))


def nume(cale):
    return cale.rsplit("/", 1)[-1]
nume_unice = {nume(c) for c in cai}
print("A2: SUID distincte:", len(nume_unice))

GTFO = {"find", "vim.basic", "vim", "nmap", "cp", "bash", "less", "awk", "python3", "perl"}

def suid_constatari(cale):
    cai = citeste_linii(cale)
    cai_unice = sorted(set(cai))    
    return [
        {
            "cale": c, 
            "nume": nume(c),
            "risc": "mare" if nume(c) in GTFO else "normal"
        }
        for c in cai_unice
    ] 
suid = suid_constatari("start/suid.txt")
mari = [c for c in suid if c["risc"] == "mare"]
print("A3:", end= " ")
print(len(suid), "SUID,", len(mari), "cu risc mare")
print(sorted(c["nume"] for c in mari))


def sudo_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        user, drept = ln.split(" : ", 1)   
        out.append({
            "user" : user.strip(),
            "drept" : drept.strip(),
            "risc" : "mare" if "NOPASSWD" in drept else "normal"
        })
    return out
 
def cron_constatari(cale):
    for ln in citeste_linii(cale):   
        out = []
        campuri = ln.split() 
        user = campuri[5]
        comanda = " ".join(campuri[6:])
        out.append({
            "user": user,
            "comanda": comanda,
        })
    return out 

def enumereaza(d):
    return {
        "suid": suid_constatari(os.path.join(d, "suid.txt")),
        "sudo": sudo_constatari(os.path.join(d, "sudo.txt")),
        "cron": cron_constatari(os.path.join(d, "crontab.txt")),
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("capturi")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    raport = enumereaza(a.capturi)
    if a.json:
        print(json.dumps(raport, indent=2, ensure_ascii=False)); return
    for categorie, lista in raport.items():
        mari = [c for c in lista if c.get("risc") == "mare"]
        print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")
    useri_sudo = {x["user"] for x in raport["sudo"]}
    useri_cron = {x["user"] for x in raport["cron"]}
    useri_implicati = sorted(useri_sudo | useri_cron)
    print("utilizatori implicati:", ", ".join(useri_implicati))
    with open("enum.json", "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Raport salvat in enum.json")
 
main()
