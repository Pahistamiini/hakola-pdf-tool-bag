# Hakola PDF Tool Bag v0.1.0

Windowsille tehty työpöytäsovellus PDF-tiedostojen luomiseen, yhdistämiseen, esikatseluun ja tulostamiseen.

## Ominaisuudet

- **Muunna PDF:ksi**
  - Kuvatiedostojen (`jpg`, `jpeg`, `png`, `webp`, `bmp`, `tif`, `tiff`) muuntaminen PDF-tiedostoksi.
  - Tekstitiedostojen (`txt`, `md`, `log`) muuntaminen A4-kokoon PDF-tiedostoksi ääkköstuella.
- **Lisää sivuja**
  - Sivujen lisääminen olemassa olevaan kohde-PDF-tiedostoon (päivitä kohdetiedosto suoraan tai tallenna uutena PDF-tiedostona).
- **Tulosta PDF**
  - PDF-tiedoston lähettäminen tulostettavaksi Windowsin oletussovelluksella ja oletustulostimella.
- **Esikatselu ja tapahtumaloki**
  - Esikatselupaneeli kuville, tekstitiedostoille ja PDF-tiedostoille (sivumäärä, tekstiote ja 1. sivun kuva).
  - Reaaliaikainen tapahtumaloki tehdyistä valinnoista ja toiminnoista.

## Lataus ja käyttö (Windows)

1. Lataa julkaisupaketti **Releases**-osiosta (`Hakola-PDF-Tool-Bag-v0.1.0-win64.zip`).
2. Pura zip-tiedosto haluamaasi kansioon.
3. Käynnistä `Hakola PDF Tool Bag v0.1.0.exe` (pidä `.exe` ja `_internal`-kansio samassa kansiossa).

## Kehitys ja kääntäminen lähdekoodista

Riippuvuuksien asennus:

```powershell
pip install customtkinter fpdf2 pypdf pymupdf pillow pyinstaller
