import argparse
import base64
import json
import re
from pathlib import Path
from urllib.parse import unquote
#A1
s = "Salut"
b = s.encode()          
print(b, b[0])    
hex_b = b.hex()
fromhex_b = bytes.fromhex(hex_b)
print(hex_b)
print(fromhex_b)

#A2
import re

def ghici_strat(s):
    if re.search(r"%[0-9A-Fa-f]{2}", s):
        return "url"
    if len(s) % 2 == 0 and re.fullmatch(r"[0-9A-Fa-f]+", s):
        return "hex"
    if re.fullmatch(r"[A-Za-z0-9+/=]+", s):
        return "base64"
    return "necunoscut"

print(ghici_strat("%2Fetc"))        # url
print(ghici_strat("48656c6c6f"))   # hex

#A3
import base64
from urllib.parse import unquote
def desfa(s):
    strat = ghici_strat(s)
    if strat == "base64":
        return strat, base64.b64decode(s)
    if strat == "hex":
        return strat, bytes.fromhex(s)
    if start == "url":
        return strat, unquote(s).encode()
    return strat, s.encode()

#A4
def citibil(b):
    return len(b) > 0 and all(32 <= c < 127 for c in b)

val = "NTM1OTU3NTk="
for pas in range(1, 9):
    strat, b = desfa(val)
    if citibil(b):
        print(f"Pasul {pas} ({strat}):", b.decode())
        break
    val = b.decode()

#A5
date = open("probe/xor.bin", "rb").read()
for k in range(256):
    clar = bytes(b ^ k for b in date)
    if citibil(clar):
        print("cheie: ", k, clar.decode())

#A6
import hashlib
tinta = open("probe/hashuri.txt").readline().strip()
lungime = len(tinta)
print(len(tinta))   
if lungime == 32:
        alg = hashlib.md5
elif lungime == 40:
        alg = hashlib.sha1
elif lungime == 64:
        alg = hashlib.sha256
else:
    raise ValueError(f"Lungime necunoscuta pentru hash: {lungime}")


for cuv in open("probe/wordlist.txt", encoding="latin1"):
    cuv = cuv.strip()
    if not cuv:
        continue
    if alg(cuv.encode()).hexdigest() == tinta:
        print("gasit:", cuv)
        break

#A7
def main():
    p = argparse.ArgumentParser()
    p.add_argument("intrare")
    p.add_argument("--fisier", action="store_true")
    a = p.parse_args()

    if a.fisier:
        val = Path(a.intrare).read_bytes().decode(errors="ignore").strip()
    else:
        val = a.intrare.strip()

    ultim_strat = "necunoscut"
    ultim_b = val.encode()

    for _ in range(8):
        strat, b = desfa(val)
        ultim_strat, ultim_b = strat, b
        if citibil(b):
            break
        if strat == "necunoscut":
            break
        val = b.decode(errors="ignore").strip()

    fisa = {
        "strat": ultim_strat,
        "rezultat": ultim_b.decode(errors="replace"),
    }

    iesire = Path("arsenal/forensics/fisa.json")
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(fisa, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(fisa, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

#A7
def tip_real(cale):
    cap = open(cale, "rb").read(8)
    if cap.startswith(b"%PDF"):
        return "pdf"
    if cap.startswith(b"\x89PNG"):
        return "png"
    if cap.startswith(b"\xff\xd8"):
        return "jpeg"
    if cap.startswith(b"PK\x03\x04"):
        return "zip/docx"
    return cap.hex()


print(tip_real("probe/foto.jpg"))

import re
import zipfile
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


# B1: Magic bytes — verifică tipul real al fișierului după primii octeți
def tip_real(cale):
    with open(cale, "rb") as f:
        cap = f.read(8)
    if cap.startswith(b"%PDF"):
        return "pdf"
    if cap.startswith(b"\x89PNG"):
        return "png"
    if cap.startswith(b"\xff\xd8"):
        return "jpeg"
    if cap.startswith(b"PK\x03\x04"):
        return "zip/docx"
    return cap.hex()


# B2: Strings — extrage secvențele ASCII imprimabile de lungime minimă dată
def extrage_strings(cale, lungime_min=4):
    date = Path(cale).read_bytes()
    sablon = rb"[ -~]{" + str(lungime_min).encode() + rb",}"
    return [m.decode("ascii") for m in re.findall(sablon, date)]


# B3: Metadate EXIF și coordonate GPS
def _dms_in_zecimal(dms, ref):
    grade = float(dms[0])
    minute = float(dms[1])
    secunde = float(dms[2])
    val = grade + minute / 60.0 + secunde / 3600.0
    if ref in ("S", "W"):
        val = -val
    return val


def citeste_exif_gps(cale):
    img = Image.open(cale)
    exif = img._getexif() or {}
    gps_raw = None

    for tag_id, val in exif.items():
        nume_tag = TAGS.get(tag_id, tag_id)
        print(f"  {nume_tag} = {val}")
        if tag_id == 34853:  # GPSInfo
            gps_raw = val

    if not gps_raw:
        print("  Nu exista metadate GPS.")
        return None

    gps = {GPSTAGS.get(k, k): v for k, v in gps_raw.items()}
    lat = _dms_in_zecimal(gps["GPSLatitude"], gps["GPSLatitudeRef"])
    lon = _dms_in_zecimal(gps["GPSLongitude"], gps["GPSLongitudeRef"])
    print(f"  GPS (grade zecimale): lat = {lat:.6f}, lon = {lon:.6f}")
    return lat, lon


# B4: File carving — extrage o arhivă ZIP lipită la finalul unui fișier
def extrage_zip_ascuns(cale_imagine, cale_zip="gasit.zip", folder_extras="extras_carving"):
    date = Path(cale_imagine).read_bytes()
    idx = date.find(b"PK\x03\x04")
    if idx == -1:
        print("Nu s-a gasit semnatura ZIP.")
        return

    Path(cale_zip).write_bytes(date[idx:])
    print(f"Arhiva extrasa de la octetul {idx} in '{cale_zip}'")

    with zipfile.ZipFile(cale_zip, "r") as zf:
        zf.extractall(folder_extras)
        print("Fisiere in arhiva:", zf.namelist())


if __name__ == "__main__":
    print("=== B1: Magic bytes ===")
    for fisier in ["probe/foto.jpg", "probe/ascuns.png"]:
        if Path(fisier).exists():
            print(f"{fisier} -> {tip_real(fisier)}")

    print("\n=== B2: Strings din probe/ascuns.png ===")
    if Path("probe/ascuns.png").exists():
        for s in extrage_strings("probe/ascuns.png"):
            print(" ", s)

    print("\n=== B3: EXIF & GPS din probe/foto.jpg ===")
    if Path("probe/foto.jpg").exists():
        citeste_exif_gps("probe/foto.jpg")

    print("\n=== B4: File carving din probe/ascuns.png ===")
    if Path("probe/ascuns.png").exists():
        extrage_zip_ascuns("probe/ascuns.png")

        from PIL import Image


# B5: Ascunde un mesaj în cel mai puțin semnificativ bit (LSB) al canalelor RGB
def ascunde_lsb(imagine_gazda, mesaj_bytes, imagine_iesire="stego.png"):
    img = Image.open(imagine_gazda).convert("RGB")
    px = list(img.getdata())

    date = mesaj_bytes + b"\x00"
    biti = "".join(f"{x:08b}" for x in date)

    if len(biti) > len(px) * 3:
        raise ValueError("Mesajul este prea lung pentru imaginea gazda!")

    px_nou = []
    idx_bit = 0
    for (r, g, b) in px:
        canale = [r, g, b]
        for c in range(3):
            if idx_bit < len(biti):
                canale[c] = (canale[c] & ~1) | int(biti[idx_bit])
                idx_bit += 1
        px_nou.append(tuple(canale))

    img_out = Image.new("RGB", img.size)
    img_out.putdata(px_nou)
    img_out.save(imagine_iesire)
    print(f"Mesaj ascuns cu succes in '{imagine_iesire}'.")


# B6: Dezvăluie mesajul ascuns din LSB până la primul octet nul (0x00)
def dezvaluie_lsb(imagine_stego):
    px = list(Image.open(imagine_stego).convert("RGB").getdata())

    biti = []
    for (r, g, b) in px:
        biti.append(str(r & 1))
        biti.append(str(g & 1))
        biti.append(str(b & 1))

    biti_str = "".join(biti)
    octeti = bytearray()

    for i in range(0, len(biti_str) - 7, 8):
        val = int(biti_str[i:i + 8], 2)
        if val == 0:
            break
        octeti.append(val)

    return bytes(octeti)


if __name__ == "__main__":
    mesaj = b"FLAG{ascuns_in_pixeli}"
    ascunde_lsb("probe/foto.jpg", mesaj, "stego.png")

    recuperat = dezvaluie_lsb("stego.png")
    print("Mesaj dezvaluit:", recuperat.decode(errors="replace"))