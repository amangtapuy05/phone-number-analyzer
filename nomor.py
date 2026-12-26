"""Analisis nomor lokal, tanpa koneksi jaringan."""
import argparse
import csv
import json
import os
import sys
import shutil
import textwrap
from itertools import zip_longest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import phonenumbers as p
from phonenumbers import timezone

MENU = [
    "Analisis lengkap", "Validasi file TXT", "Operator asal", "Wilayah",
    "Zona dan waktu", "Format nomor", "Ekstrak dari teks", "Cari duplikat di TXT",
    "Metadata negara", "Darurat dan kode pendek", "Jenis nomor", "Bandingkan dua nomor",
    "Analisis awalan", "Ekspor JSON", "Ekspor CSV", "Ekspor TXT"
]
FIELDS = {3: ["Operator asal"], 4: "Negara Wilayah", 5: "Zona Waktu",
          6: "Nasional Internasional E164 RFC3966 Ekstensi", 11: "Jenis",
          13: "Panggilan Trunk Area NDC Awalan"}


def color(s, code=36):
    if sys.stdout.isatty() and os.getenv("TERM") != "dumb" and "NO_COLOR" not in os.environ:
        return f"\033[1;{code}m{s}\033[0m"
    return s


def clean(value):
    return ''.join(c if c.isprintable() else ' ' for c in str(value))


def region_code(value):
    region = value.strip().upper()
    if region not in p.SUPPORTED_REGIONS:
        raise ValueError("Gunakan kode negara dua huruf, misalnya ID atau MY.")
    return region


def clock(zone):
    try:
        return datetime.now(ZoneInfo(zone)).strftime("%Y-%m-%d %H:%M %Z")
    except ZoneInfoNotFoundError:
        return "tidak tersedia"


def analyze(raw, region):
    row = {"Input": raw, "Valid": False}
    try:
        n = p.parse(raw, region)
    except p.NumberParseException as exc:
        return dict(row, Kesalahan=str(exc))
    iso = p.region_code_for_number(n)
    digits = p.national_significant_number(n)
    row.update(Valid=p.is_valid_number(n), Panjang=p.ValidationResult.to_string(
        p.is_possible_number_with_reason(n)), ISO=iso or "-", Digit_nasional=len(digits),
        Panggilan=f"+{n.country_code}", Jenis=p.PhoneNumberType.to_string(p.number_type(n)))
    if not row["Valid"]:
        row["Kesalahan"] = "Pola atau panjang nomor tidak valid"
        return row
    if sys.stderr.isatty() and "phonenumbers.geocoder" not in sys.modules:
        print("  Memuat metadata wilayah…", file=sys.stderr, flush=True)
    from phonenumbers import carrier, geocoder
    fmt = p.PhoneNumberFormat
    zones = [z for z in timezone.time_zones_for_number(n) if z != "Etc/Unknown"]
    local = p.format_number(n, fmt.NATIONAL)
    area = p.length_of_geographical_area_code(n) if row["Jenis"] != "MOBILE" else 0
    ndc = p.length_of_national_destination_code(n)
    row.update(Nasional=local, Internasional=p.format_number(n, fmt.INTERNATIONAL),
               E164=p.format_number(n, fmt.E164), RFC3966=p.format_number(n, fmt.RFC3966),
               Ekstensi=n.extension or "-", Negara=geocoder.country_name_for_number(n,"id") or "-",
               Wilayah=geocoder.description_for_number(n,"id") or "-",
               Zona=", ".join(zones) or "-", Waktu=", ".join(map(clock,zones)) or "-",
               Trunk=p.ndd_prefix_for_region(iso, True) or "-" if iso in p.SUPPORTED_REGIONS else "-",
               Area=digits[:area] or "-", NDC=digits[:ndc] or "-",
               Awalan=p.normalize_digits_only(local)[:4])
    row["Operator asal"] = carrier.name_for_number(n,"id") or "-"
    return row


def lines(path):
    with Path(path).expanduser().open(encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            if line.strip():
                yield i, line.strip()


def run(choice, region, ask=input):
    if choice in (2, 8):
        rows, groups = [], {}
        for i, raw in lines(ask("Lokasi file TXT › ")):
            row = analyze(raw, region)
            if choice == 2:
                rows.append(dict(Baris=i, **row))
            elif row["Valid"]:
                groups.setdefault((row["E164"], row["Ekstensi"]), []).append(i)
        if choice == 8:
            return [dict(E164=k[0], Ekstensi=k[1], Jumlah=len(v), Baris=", ".join(map(str,v)))
                    for k,v in groups.items() if len(v)>1]
        return rows
    if choice == 7:
        text = ask("Tempel teks satu baris › ")
        return [dict(Posisi=m.start+1, **analyze(m.raw_string,region))
                for m in p.PhoneNumberMatcher(text, region)]
    if choice == 9:
        country = region_code(ask(f"Kode negara [{region}] › ") or region)
        meta = p.PhoneMetadata.metadata_for_region(country)
        example = p.example_number(country)
        return [dict(ISO=country, Panggilan=f"+{meta.country_code}",
                     Trunk=meta.national_prefix or "-", Pola_internasional=meta.international_prefix,
                     Panjang=meta.general_desc.possible_length,
                     Contoh=p.format_number(example,p.PhoneNumberFormat.NATIONAL) if example else "-")]
    raw = ask("Nomor › ").strip()
    if choice == 10:
        result = dict(Input=raw, ISO=region, Darurat=p.is_emergency_number(raw,region))
        try:
            n = p.parse(raw,region)
        except p.NumberParseException:
            return [dict(result, Kode_pendek=False)]
        return [dict(result, Kode_pendek=p.is_valid_short_number_for_region(n,region),
                     SMS=p.shortnumberinfo.is_sms_service_for_region(n,region),
                     Khusus_operator=p.shortnumberinfo.is_carrier_specific_for_region(n,region))]
    if choice == 12:
        other = ask("Nomor kedua › ").strip()
        return [dict(Pertama=raw, Kedua=other, Hasil=p.MatchType.to_string(
            p.is_number_match(p.parse(raw,region),p.parse(other,region))))]
    row = analyze(raw,region)
    if choice in FIELDS and row["Valid"]:
        keys = FIELDS[choice]
        row = {k:row[k] for k in ["Input","ISO"] + (keys.split() if isinstance(keys,str) else keys)}
    return [row]


def report(row):
    return "\n".join(f"  {key:<18} {clean(value)}" for key,value in row.items())


def export(rows, ext, name):
    if not rows:
        raise ValueError("Belum ada hasil untuk disimpan.")
    path = Path(name or datetime.now().strftime("hasil-%Y%m%d-%H%M%S")).expanduser()
    if path.suffix.lower() != "."+ext:
        path = Path(str(path)+"."+ext)
    with path.open("x", encoding="utf-8", newline="") as f:
        if ext == "json":
            json.dump(rows,f,ensure_ascii=False,indent=2)
        elif ext == "csv":
            fields = list(dict.fromkeys(k for row in rows for k in row))
            writer = csv.DictWriter(f,fieldnames=fields)
            writer.writeheader()
            for row in rows:
                safe = {}
                for k,v in row.items():
                    s = clean(v)
                    safe[k] = "'"+s if s.lstrip().startswith(("=","+","-","@","0")) else s
                writer.writerow(safe)
        else:
            f.write("\n\n".join(map(report,rows))+"\n")
    note(f"✓  Tersimpan di {path.absolute()}", 32)


def width():
    return max(30, min(84, shutil.get_terminal_size().columns - 4))


def note(message, code=None):
    for line in textwrap.wrap(clean(message), width()):
        print("  " + (color(line, code) if code else line))


def rule():
    print("  " + color("─" * width()))


def prompt(label):
    return input("  " + color(label.rstrip(" ›") + " › "))


def menu(region, count):
    size = width()
    print()
    rule()
    print("  " + color("▰▰  PHONE NUMBER ANALYZER"))
    note(f"Offline  ·  {region}  ·  Metadata {p.__version__}", 32)
    rule()
    groups = [
        ("NOMOR", [1, 3, 4, 5, 6]),
        ("DAFTAR & TEKS", [2, 7, 8, 12]),
        ("REFERENSI", [9, 10, 11, 13]),
        ("EKSPOR", [14, 15, 16]),
    ]
    columns = 2 if size >= 60 else 1
    step = size // columns
    for start in range(0, len(groups), columns):
        block = groups[start:start + columns]
        print()
        print("  " + color("".join(title.ljust(step) for title, _ in block).rstrip(), 35))
        for pair in zip_longest(*(ids for _, ids in block)):
            cells = []
            for i in pair:
                if i:
                    cells.append(color(f"{i:02}") + "  " + MENU[i-1].ljust(step-4))
            print("  " + "".join(cells).rstrip())
    print()
    rule()
    note(f"R  Ganti negara   ·   00  Keluar   ·   {count} hasil")
    note("Validitas pola tidak memastikan SIM aktif.")


def display(row):
    if not sys.stdout.isatty():
        print(report(row))
        return
    sections = {
        "Format": ["Nasional", "Internasional", "E164", "RFC3966", "Ekstensi"],
        "Jaringan & wilayah": ["Operator asal", "Negara", "Wilayah", "Zona", "Waktu"],
        "Penomoran": ["Panggilan", "Trunk", "Area", "NDC", "Awalan"],
    }
    grouped = {key for keys in sections.values() for key in keys}
    blocks = [("", [key for key in row if key not in grouped]), *sections.items()]
    for title, keys in blocks:
        present = [key for key in keys if key in row]
        if not present:
            continue
        if title and len(row) > 8:
            print("  " + color(title.upper(), 35))
        for key in present:
            value = row[key]
            if key == "Valid":
                note("✓  POLA VALID" if value else "!  POLA TIDAK VALID", 32 if value else 33)
                continue
            label = key.replace("_", " ").replace("E164", "E.164")
            if isinstance(value, bool):
                value = "Ya" if value else "Tidak"
            if width() < 40:
                note(label, 36)
                note("· " + clean(value))
            else:
                lines = textwrap.wrap(clean(value), width()-20) or ["—"]
                print("  " + color(f"{label:<20}") + lines[0])
                for line in lines[1:]:
                    print(" " * 22 + line)


def results(choice, rows):
    print()
    rule()
    note(f"{MENU[choice-1]}  ·  {len(rows)} hasil", 36)
    if not rows:
        note({7: "Tidak ditemukan nomor valid.", 8: "Tidak ada duplikat nomor valid."}
             .get(choice, "File tidak berisi data."), 33)
        return
    if choice == 2:
        valid = sum(r["Valid"] for r in rows)
        note(f"Valid {valid}  | Tidak valid {len(rows)-valid}")
        for row in rows[:10]:
            ok = row["Valid"]
            status = "✓" if ok else "!"
            result = row.get("E164", row.get("Kesalahan"))
            note(f"{status}  {row['Baris']:>3}  {row['Input']}  →  {result}", 32 if ok else 33)
    else:
        for row in rows[:10]:
            print()
            display(row)
    if len(rows) > 10:
        note("Pratinjau 10 hasil. Ekspor untuk melihat semuanya.")
    if choice == 13:
        note("Awalan memakai 4 digit pertama format nasional. Area dan NDC tanpa trunk.")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description="Analisis nomor offline")
    parser.add_argument("--region", default="ID", type=region_code)
    parser.add_argument("nomor", nargs="*")
    parser.add_argument("--no-color", action="store_true", help="Matikan warna terminal")
    args = parser.parse_args()
    if args.no_color:
        os.environ["NO_COLOR"] = "1"
    region = args.region
    if args.nomor:
        for raw in args.nomor:
            if sys.stdout.isatty():
                rule()
            display(analyze(raw, region))
            print()
        return
    rows = []
    full = True
    while True:
        if full:
            menu(region, len(rows))
        else:
            rule()
            if rows:
                note("Ekspor  14 JSON  15 CSV  16 TXT", 35)
            note(f"{region}  M Menu  R Negara  00 Keluar")
        full = False
        try:
            cmd = prompt("Pilih").strip().upper()
            if cmd in ("00", "0", "Q"):
                break
            if cmd in ("M", ""):
                full = True
                continue
            if cmd == "R":
                region = region_code(prompt("Kode negara"))
                rows = []
                full = True
                continue
            if cmd not in {str(i) for i in range(1,17)} | {f"{i:02}" for i in range(1,10)}:
                note("Pilih 01–16, M, R atau 00.", 33)
                continue
            choice = int(cmd)
            if choice >= 14:
                if not rows:
                    note("Jalankan analisis terlebih dahulu.", 33)
                    continue
                export(rows, ("json","csv","txt")[choice-14], prompt("Nama file [otomatis]").strip())
                continue
            rows = []
            rows = run(choice, region, prompt)
            results(choice, rows)
        except (ValueError, OSError, p.NumberParseException) as exc:
            note(f"!  {exc}", 33)


if __name__ == "__main__":
    try:
        main()
    except (EOFError,KeyboardInterrupt):
        print()
