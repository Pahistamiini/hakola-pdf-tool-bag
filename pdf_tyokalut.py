from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

from fpdf import FPDF
from PIL import Image
from pypdf import PdfReader, PdfWriter


def _lataa_suomi_fontti(pdf: FPDF) -> str:
    """Lataa Windowsin Arial-fontin ääkköstuella, tai palauttaa Helvetica-perusfontin."""
    arial_polku = Path(r"C:\Windows\Fonts\arial.ttf")
    if arial_polku.exists():
        pdf.add_font("ArialUni", "", str(arial_polku))
        return "ArialUni"
    return "Helvetica"


def muunna_kuvat_pdfksi(kuvapolut: Iterable[str | Path], kohdepolku: str | Path) -> Path:
    polut = [Path(p) for p in kuvapolut]
    if not polut:
        raise ValueError("Kuvatiedostoja ei ole valittu.")

    kohde = Path(kohdepolku)
    if kohde.suffix.lower() != ".pdf":
        kohde = kohde.with_suffix(".pdf")

    muunnetut: list[Image.Image] = []
    try:
        for polku in polut:
            with Image.open(polku) as img:
                rgb = img.convert("RGB")
                muunnetut.append(rgb.copy())

        kohde.parent.mkdir(parents=True, exist_ok=True)
        eka = muunnetut[0]
        loput = muunnetut[1:]
        eka.save(str(kohde), "PDF", resolution=150.0, save_all=True, append_images=loput)
    finally:
        for kuvasivu in muunnetut:
            kuvasivu.close()

    return kohde


def muunna_teksti_pdfksi(tekstipolku: str | Path, kohdepolku: str | Path) -> Path:
    lahde = Path(tekstipolku)
    kohde = Path(kohdepolku)
    if kohde.suffix.lower() != ".pdf":
        kohde = kohde.with_suffix(".pdf")

    teksti = (
        lahde.read_text(encoding="utf-8", errors="replace")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
    )

    pdf = FPDF(unit="mm", format="A4")
    pdf.set_margins(left=15, top=15, right=15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    fontti = _lataa_suomi_fontti(pdf)
    pdf.set_font(fontti, size=11)

    sisalto = teksti if teksti.strip() else " "
    pdf.multi_cell(w=pdf.epw, h=6, text=sisalto, new_x="LMARGIN", new_y="NEXT")

    kohde.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(kohde))
    return kohde


def lisaa_sivuja_pdfaan(
    kohde_pdf: str | Path,
    lisattavat_pdf: Iterable[str | Path],
    tulos_pdf: str | Path | None = None,
) -> Path:
    kohde = Path(kohde_pdf)
    lisattavat = [Path(p) for p in lisattavat_pdf]
    if not lisattavat:
        raise ValueError("Lisättäviä PDF-tiedostoja ei ole valittu.")

    tallennuspolku = Path(tulos_pdf) if tulos_pdf else kohde
    if tallennuspolku.suffix.lower() != ".pdf":
        tallennuspolku = tallennuspolku.with_suffix(".pdf")

    kirjoittaja = PdfWriter()

    kohde_lukija = PdfReader(str(kohde))
    for sivu in kohde_lukija.pages:
        kirjoittaja.add_page(sivu)

    for lisays in lisattavat:
        lisays_lukija = PdfReader(str(lisays))
        for sivu in lisays_lukija.pages:
            kirjoittaja.add_page(sivu)

    tallennuspolku.parent.mkdir(parents=True, exist_ok=True)
    valiaikainen = tallennuspolku.with_suffix(".tmp_pdf_tyokalupakki.pdf")
    try:
        with valiaikainen.open("wb") as tiedosto:
            kirjoittaja.write(tiedosto)
        os.replace(str(valiaikainen), str(tallennuspolku))
    finally:
        kirjoittaja.close()
        if valiaikainen.exists():
            try:
                valiaikainen.unlink()
            except OSError:
                pass

    return tallennuspolku


def tulosta_pdf_windows(pdf_polku: str | Path) -> Path:
    polku = Path(pdf_polku)
    if not polku.exists():
        raise FileNotFoundError(f"PDF-tiedostoa ei löydy: {polku}")

    os.startfile(str(polku), "print")
    return polku