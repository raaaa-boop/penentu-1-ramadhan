import math
from datetime import date, timedelta

import streamlit as st

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def fmt(d):
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


def hijri(y, m, d):
    # kalender tabular, hasilnya cuma perkiraan (selisih 1-2 hari)
    jdn = d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 + (3 + 11 * y) // 30 + 1948439
    return date.fromordinal(jdn - 1721425)


def ramadan_terdekat(tgl):
    p = int((tgl.year - 622) * 33 / 32)
    return min((hijri(h, 9, 1) for h in range(p - 2, p + 3)),
               key=lambda x: abs((x - tgl).days))


def cek_data(tgl, tinggi, elong, umur):
    err = []
    r = ramadan_terdekat(tgl)
    if not r - timedelta(3) <= tgl <= r + timedelta(1):
        err.append(f"{fmt(tgl)} bukan malam 29 Sya'ban. "
                   f"Perkiraan terdekat: {fmt(r - timedelta(1))}.")
    if not -20 <= tinggi <= 35:
        err.append(f"Tinggi {tinggi}° tidak wajar untuk hilal.")
    if elong > 35:
        err.append(f"Elongasi {elong}° terlalu besar.")
    if not -24 <= umur <= 60:
        err.append(f"Umur {umur} jam tidak wajar.")
    if len(err) > 1 or (err and "malam 29" not in err[0]):
        err.append("Angka segitu biasanya data Bulan fase lain, bukan hilal.")
    return err


KRITERIA = [
    ("Neo MABIMS (tinggi ≥ 3°, elongasi ≥ 6,4°)", lambda t, e, u: u > 0 and t >= 3 and e >= 6.4),
    ("MABIMS lama (2°, 3°, umur ≥ 8 jam)", lambda t, e, u: t >= 2 and e >= 3 and u >= 8),
    ("Wujudul Hilal (tinggi > 0°)", lambda t, e, u: u > 0 and t > 0),
]


def reset():
    st.session_state.tgl = date.today()
    st.session_state.tinggi = ""
    st.session_state.elong = ""
    st.session_state.umur = ""


st.set_page_config(page_title="Penentu 1 Ramadan", page_icon="🌙")

if "tgl" not in st.session_state:
    reset()

st.title("🌙 Penentu 1 Ramadan")
st.caption("Isi data hilal pada malam 29 Sya'ban, lalu klik Hitung.")

with st.form("form_hilal"):
    st.date_input("Tanggal pengamatan", key="tgl", format="YYYY-MM-DD")
    st.text_input("Tinggi hilal (derajat)", key="tinggi")
    st.text_input("Elongasi (derajat)", key="elong")
    st.text_input("Umur hilal (jam)", key="umur")
    c1, c2, _ = st.columns([1, 1, 3])
    hitung = c1.form_submit_button("Hitung", type="primary")
    c2.form_submit_button("Reset", on_click=reset)

if hitung:
    tgl = st.session_state.tgl
    try:
        t, e, u = (float(st.session_state[k].strip().replace(",", "."))
                   for k in ("tinggi", "elong", "umur"))
    except ValueError:
        st.error("Tinggi, elongasi, dan umur hilal harus diisi dengan angka.")
        st.stop()

    if not 0 <= e <= 180:
        st.error("Elongasi harus 0 sampai 180 derajat.")
        st.stop()

    err = cek_data(tgl, t, e, u)
    if err:
        st.error("Data tidak sesuai, kriteria tidak dapat dinilai.")
        for msg in err:
            st.warning(msg)
        st.stop()

    lolos = [fn(t, e, u) for _, fn in KRITERIA]

    st.subheader("Hasil kriteria")
    for (teks, _), ok in zip(KRITERIA, lolos):
        kiri, kanan = st.columns([3, 1])
        kiri.write(teks)
        kanan.markdown(":green[**MEMENUHI**]" if ok else ":red[**BELUM**]")

    st.divider()
    if lolos[0]:
        st.success("Memenuhi Neo MABIMS. Besok 1 Ramadan:")
        st.header(fmt(tgl + timedelta(1)))
    else:
        st.error("Belum memenuhi Neo MABIMS. Sya'ban digenapkan 30 hari, 1 Ramadan lusa:")
        st.header(fmt(tgl + timedelta(2)))
