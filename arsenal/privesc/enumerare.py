import argparse
import json
import os

GTFO = {
    "find",
    "vim.basic",
    "vim",
    "nmap",
    "cp",
    "bash",
    "less",
    "awk",
    "python3",
    "perl",
}


def citeste_linii(cale):
    with open(cale, encoding="utf-8") as f:
        linii = []
        for linie in f:
            curata = linie.strip()
            if curata and not curata.startswith("#"):
                linii.append(curata)
        return linii


def nume(cale):
    return cale.rsplit("/", 1)[-1]


def suid_constatari(cale):
    cai = citeste_linii(cale)
    cai_unice = sorted(set(cai))
    out = []
    for c in cai_unice:
        n = nume(c)
        risc = "mare" if n in GTFO else "normal"
        out.append({
            "cale": c,
            "nume": n,
            "risc": risc,
        })
    return out


def sudo_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        user, drept = ln.split(" : ", 1)
        u = user.strip()
        d = drept.strip()
        risc = "mare" if "NOPASSWD" in d else "normal"
        out.append({
            "user": u,
            "drept": d,
            "risc": risc,
        })
    return out


def cron_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        campuri = ln.split()
        if len(campuri) < 7:
            continue
        user = campuri[5]
        comanda = " ".join(campuri[6:])
        out.append({
            "user": user,
            "comanda": comanda,
            "risc": "normal",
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
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return

    for categorie, lista in raport.items():
        mari = [c for c in lista if c.get("risc") == "mare"]
        print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")

    useri_sudo = {c["user"] for c in raport.get("sudo", []) if c.get("user")}
    useri_cron = {c["user"] for c in raport.get("cron", []) if c.get("user")}
    utilizatori_implicati = sorted(useri_sudo | useri_cron)
    print("utilizatori implicati:", ", ".join(utilizatori_implicati))

    iesire_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enum.json")
    with open(iesire_json, "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Raport salvat in enum.json")


if __name__ == "__main__":
    main()