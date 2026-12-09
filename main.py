from __future__ import annotations

from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import pymupdf
from PIL import Image
from pypdf import PdfReader

from pdf_tyokalut import (
    lisaa_sivuja_pdfaan,
    muunna_kuvat_pdfksi,
    muunna_teksti_pdfksi,
    tulosta_pdf_windows,
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PdfTyokalupakkiApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Hakola PDF Tool Bag v0.1.0")
        self.geometry("1180x760")
        self.minsize(920, 600)

        self.valitut_kuvat: list[str] = []
        self.valittu_tekstitiedosto: str = ""
        self.kohde_pdf: str = ""
        self.lisattavat_pdf: list[str] = []
        self.tulostettava_pdf: str = ""
        self._esikatselu_kuva: ctk.CTkImage | None = None

        self._rakenna_ui()
        self._kirjaa_loki("Sovellus käynnistetty. Valitse haluamasi toiminto ylävälilehdeltä.")
        self.after(50, self._maksimoi_ikkuna)

    def _maksimoi_ikkuna(self) -> None:
        try:
            self.state("zoomed")
        except Exception:
            pass

    def _rakenna_ui(self) -> None:
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2, minsize=340)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)

        otsikko = ctk.CTkLabel(
            self,
            text="Hakola PDF Tool Bag v0.1.0",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        otsikko.grid(row=0, column=0, columnspan=2, padx=16, pady=(14, 8), sticky="w")

        self.valilehdet = ctk.CTkTabview(self)
        self.valilehdet.grid(row=1, column=0, padx=(16, 8), pady=(0, 10), sticky="nsew")

        tab_muunnos = self.valilehdet.add("Muunna PDF:ksi")
        tab_sivut = self.valilehdet.add("Lisää sivuja")
        tab_tulosta = self.valilehdet.add("Tulosta PDF")

        self._rakenna_muunnos_valilehti(tab_muunnos)
        self._rakenna_sivut_valilehti(tab_sivut)
        self._rakenna_tulosta_valilehti(tab_tulosta)

        self._rakenna_esikatselu_paneeli()

        loki_kehys = ctk.CTkFrame(self)
        loki_kehys.grid(row=2, column=0, columnspan=2, padx=16, pady=(0, 14), sticky="ew")
        loki_kehys.grid_columnconfigure(0, weight=1)

        loki_otsikko = ctk.CTkLabel(loki_kehys, text="Tapahtumaloki", font=ctk.CTkFont(weight="bold"))
        loki_otsikko.grid(row=0, column=0, padx=10, pady=(6, 2), sticky="w")

        self.loki_kentta = ctk.CTkTextbox(loki_kehys, height=110, state="disabled")
        self.loki_kentta.grid(row=1, column=0, padx=10, pady=(0, 8), sticky="ew")

    def _rakenna_esikatselu_paneeli(self) -> None:
        kehys = ctk.CTkFrame(self)
        kehys.grid(row=1, column=1, padx=(8, 16), pady=(8, 10), sticky="nsew")
        kehys.grid_columnconfigure(0, weight=1)
        kehys.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            kehys,
            text="Esikatselu",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=12, pady=(12, 4), sticky="w")

        self.esikatselu_otsikko = ctk.CTkLabel(
            kehys,
            text="Ei valittua tiedostoa",
            anchor="w",
            text_color=("gray65", "gray75"),
        )
        self.esikatselu_otsikko.grid(row=1, column=0, padx=12, pady=(0, 8), sticky="ew")

        self.esikatselu_kuva_label = ctk.CTkLabel(
            kehys,
            text="Valitse kuva, tekstitiedosto tai PDF nähdäksesi esikatselun.",
            anchor="center",
            justify="center",
        )
        self.esikatselu_kuva_label.grid(row=2, column=0, padx=12, pady=(0, 8), sticky="nsew")

        self.esikatselu_tiedot = ctk.CTkTextbox(kehys, height=140, state="disabled")
        self.esikatselu_tiedot.grid(row=3, column=0, padx=12, pady=(0, 12), sticky="ew")

    def _paivita_esikatselu_teksti(self, otsikko: str, tiedot: str, viesti_keskelle: str) -> None:
        self._esikatselu_kuva = None
        self.esikatselu_otsikko.configure(text=otsikko)
        self.esikatselu_kuva_label.configure(image=None, text=viesti_keskelle)
        self.esikatselu_kuva_label.image = None

        self.esikatselu_tiedot.configure(state="normal")
        self.esikatselu_tiedot.delete("1.0", "end")
        self.esikatselu_tiedot.insert("end", tiedot)
        self.esikatselu_tiedot.configure(state="disabled")

    def _nayta_kuva_esikatselu(self, kuvapolku: str, lisatieto: str = "") -> None:
        polku = Path(kuvapolku)
        try:
            with Image.open(polku) as img:
                alkup_koko = img.size
                rgb = img.convert("RGB")
                rgb.thumbnail((460, 420))
                ctk_img = ctk.CTkImage(light_image=rgb, dark_image=rgb, size=rgb.size)

            self._esikatselu_kuva = ctk_img
            self.esikatselu_otsikko.configure(text=polku.name)
            self.esikatselu_kuva_label.configure(image=ctk_img, text="")
            self.esikatselu_kuva_label.image = ctk_img

            koko_kb = polku.stat().st_size / 1024
            tiedot = (
                f"Tiedosto: {polku}\n"
                f"Alkuperäinen koko: {alkup_koko[0]} x {alkup_koko[1]} px\n"
                f"Koko levyllä: {koko_kb:.1f} kt"
            )
            if lisatieto:
                tiedot += f"\n{lisatieto}"

            self.esikatselu_tiedot.configure(state="normal")
            self.esikatselu_tiedot.delete("1.0", "end")
            self.esikatselu_tiedot.insert("end", tiedot)
            self.esikatselu_tiedot.configure(state="disabled")
        except Exception as exc:
            self._paivita_esikatselu_teksti(
                polku.name,
                f"Esikatselun lataus epäonnistui:\n{exc}",
                "Kuvan esikatselu ei onnistunut.",
            )

    def _nayta_pdf_esikatselu(self, pdf_polku: str, lisarivit: list[str] | None = None) -> None:
        polku = Path(pdf_polku)
        try:
            lukija = PdfReader(str(polku))
            sivumaara = len(lukija.pages)
            eka_sivu_teksti = (lukija.pages[0].extract_text() or "").strip() if sivumaara > 0 else ""

            doc = pymupdf.open(str(polku))
            try:
                pix = doc[0].get_pixmap(dpi=120) if len(doc) > 0 else None
            finally:
                doc.close()

            koko_kb = polku.stat().st_size / 1024
            rivit = [
                f"PDF: {polku}",
                f"Sivumäärä: {sivumaara}",
                f"Koko levyllä: {koko_kb:.1f} kt",
            ]
            if lisarivit:
                rivit.extend(lisarivit)
            if eka_sivu_teksti:
                ote = eka_sivu_teksti[:350] + ("..." if len(eka_sivu_teksti) > 350 else "")
                rivit.append(f"\n1. sivun tekstiote:\n{ote}")

            self.esikatselu_tiedot.configure(state="normal")
            self.esikatselu_tiedot.delete("1.0", "end")
            self.esikatselu_tiedot.insert("end", "\n".join(rivit))
            self.esikatselu_tiedot.configure(state="disabled")

            if pix is not None:
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((460, 420))
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                self._esikatselu_kuva = ctk_img
                self.esikatselu_otsikko.configure(text=polku.name)
                self.esikatselu_kuva_label.configure(image=ctk_img, text="")
                self.esikatselu_kuva_label.image = ctk_img
            else:
                self._paivita_esikatselu_teksti(polku.name, "\n".join(rivit), "Tyhjä PDF")
        except Exception as exc:
            self._paivita_esikatselu_teksti(
                polku.name,
                f"PDF-esikatselu epäonnistui:\n{exc}",
                "PDF-esikatselu ei onnistunut.",
            )

    def _nayta_teksti_esikatselu(self, tekstipolku: str) -> None:
        polku = Path(tekstipolku)
        try:
            sisalto = polku.read_text(encoding="utf-8", errors="replace")
            rivimaara = len(sisalto.splitlines())
            koko_kb = polku.stat().st_size / 1024
            ote = sisalto[:600] + ("..." if len(sisalto) > 600 else "")
            tiedot = (
                f"Tiedosto: {polku}\n"
                f"Rivejä: {rivimaara} | Koko: {koko_kb:.1f} kt\n\n"
                f"Sisältöote:\n{ote}"
            )
            self._paivita_esikatselu_teksti(
                polku.name,
                tiedot,
                f"Tekstitiedosto\n{rivimaara} riviä",
            )
        except Exception as exc:
            self._paivita_esikatselu_teksti(
                polku.name,
                f"Tekstitiedoston luku epäonnistui:\n{exc}",
                "Tekstiesikatselu ei onnistunut.",
            )

    def _rakenna_muunnos_valilehti(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(parent, text="Kuvat PDF-tiedostoksi", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, columnspan=3, padx=10, pady=(10, 6), sticky="w"
        )

        ctk.CTkButton(parent, text="Valitse kuvat...", width=180, command=self._valitse_kuvat).grid(
            row=1, column=0, padx=10, pady=6, sticky="w"
        )
        self.kuvat_label = ctk.CTkLabel(parent, text="Ei kuvia valittuna", anchor="w")
        self.kuvat_label.grid(row=1, column=1, columnspan=2, padx=10, pady=6, sticky="ew")

        ctk.CTkButton(
            parent,
            text="Luo PDF kuvista",
            width=180,
            command=self._suorita_kuvat_pdfksi,
        ).grid(row=2, column=0, padx=10, pady=(4, 14), sticky="w")

        ctk.CTkLabel(
            parent,
            text="Tekstitiedosto (.txt) PDF-tiedostoksi",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=3, column=0, columnspan=3, padx=10, pady=(8, 6), sticky="w")

        ctk.CTkButton(parent, text="Valitse tekstitiedosto...", width=180, command=self._valitse_teksti).grid(
            row=4, column=0, padx=10, pady=6, sticky="w"
        )
        self.teksti_label = ctk.CTkLabel(parent, text="Ei tekstitiedostoa valittuna", anchor="w")
        self.teksti_label.grid(row=4, column=1, columnspan=2, padx=10, pady=6, sticky="ew")

        ctk.CTkButton(
            parent,
            text="Luo PDF tekstistä",
            width=180,
            command=self._suorita_teksti_pdfksi,
        ).grid(row=5, column=0, padx=10, pady=(4, 10), sticky="w")

    def _rakenna_sivut_valilehti(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            parent,
            text="Lisää sivuja olemassa olevaan PDF-tiedostoon",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=10, pady=(10, 6), sticky="w")

        ctk.CTkButton(parent, text="Valitse kohde-PDF...", width=205, command=self._valitse_kohde_pdf).grid(
            row=1, column=0, padx=10, pady=6, sticky="w"
        )
        self.kohde_pdf_label = ctk.CTkLabel(parent, text="Ei kohde-PDF:ää valittuna", anchor="w")
        self.kohde_pdf_label.grid(row=1, column=1, columnspan=2, padx=10, pady=6, sticky="ew")

        ctk.CTkButton(
            parent,
            text="Valitse lisättävät PDF:t...",
            width=205,
            command=self._valitse_lisattavat_pdf,
        ).grid(row=2, column=0, padx=10, pady=6, sticky="w")
        self.lisattavat_pdf_label = ctk.CTkLabel(parent, text="Ei lisättäviä PDF-tiedostoja", anchor="w")
        self.lisattavat_pdf_label.grid(row=2, column=1, columnspan=2, padx=10, pady=6, sticky="ew")

        toiminto_rivi = ctk.CTkFrame(parent, fg_color="transparent")
        toiminto_rivi.grid(row=3, column=0, columnspan=3, padx=10, pady=12, sticky="w")

        ctk.CTkButton(
            toiminto_rivi,
            text="Lisää sivut PDF-tiedostoon",
            width=190,
            command=self._suorita_lisaa_sivut,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            toiminto_rivi,
            text="Tallenna uutena PDF:nä...",
            width=195,
            command=self._suorita_tallenna_uutena_pdfna,
        ).pack(side="left")

    def _rakenna_tulosta_valilehti(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            parent,
            text="Tulosta PDF-tiedosto",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=10, pady=(10, 6), sticky="w")

        ctk.CTkButton(parent, text="Valitse PDF...", width=180, command=self._valitse_tulostettava_pdf).grid(
            row=1, column=0, padx=10, pady=6, sticky="w"
        )
        self.tulosta_label = ctk.CTkLabel(parent, text="Ei PDF-tiedostoa valittuna", anchor="w")
        self.tulosta_label.grid(row=1, column=1, columnspan=2, padx=10, pady=6, sticky="ew")

        ctk.CTkButton(
            parent,
            text="Lähetä tulostettavaksi",
            width=180,
            command=self._suorita_tulostus,
        ).grid(row=2, column=0, padx=10, pady=10, sticky="w")

        ohje = ctk.CTkLabel(
            parent,
            text="Huomio: Tulostus käyttää Windowsin oletus-PDF-sovellusta ja oletustulostinta.",
            text_color=("gray60", "gray70"),
        )
        ohje.grid(row=3, column=0, columnspan=3, padx=10, pady=6, sticky="w")

    def _kirjaa_loki(self, viesti: str) -> None:
        aikaleima = datetime.now().strftime("%H:%M:%S")
        self.loki_kentta.configure(state="normal")
        self.loki_kentta.insert("end", f"[{aikaleima}] {viesti}\n")
        self.loki_kentta.see("end")
        self.loki_kentta.configure(state="disabled")

    def _valitse_kuvat(self) -> None:
        polut = filedialog.askopenfilenames(
            title="Valitse kuvatiedostot",
            filetypes=[
                ("Kuvatiedostot", "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff"),
                ("Kaikki tiedostot", "*.*"),
            ],
        )
        if polut:
            self.valitut_kuvat = list(polut)
            self.kuvat_label.configure(text=f"Valittu {len(self.valitut_kuvat)} kuvaa")
            self._kirjaa_loki(f"Valittiin {len(self.valitut_kuvat)} kuvatiedostoa.")
            self._nayta_kuva_esikatselu(
                self.valitut_kuvat[0],
                lisatieto=f"Esikatselussa 1 / {len(self.valitut_kuvat)} valitusta kuvasta",
            )

    def _valitse_teksti(self) -> None:
        polku = filedialog.askopenfilename(
            title="Valitse tekstitiedosto",
            filetypes=[("Tekstitiedostot", "*.txt *.md *.log"), ("Kaikki tiedostot", "*.*")],
        )
        if polku:
            self.valittu_tekstitiedosto = polku
            self.teksti_label.configure(text=Path(polku).name)
            self._kirjaa_loki(f"Valittiin tekstitiedosto: {polku}")
            self._nayta_teksti_esikatselu(polku)

    def _paivita_yhdistely_esikatselu(self) -> None:
        if not self.kohde_pdf:
            return
        lisatiedot: list[str] = []
        if self.lisattavat_pdf:
            nimet = ", ".join(Path(p).name for p in self.lisattavat_pdf)
            lisatiedot.append(f"Lisättävät PDF:t ({len(self.lisattavat_pdf)}): {nimet}")
        self._nayta_pdf_esikatselu(self.kohde_pdf, lisarivit=lisatiedot)

    def _valitse_kohde_pdf(self) -> None:
        polku = filedialog.askopenfilename(
            title="Valitse kohde-PDF",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        )
        if polku:
            self.kohde_pdf = polku
            self.kohde_pdf_label.configure(text=Path(polku).name)
            self._kirjaa_loki(f"Valittiin kohde-PDF: {polku}")
            self._paivita_yhdistely_esikatselu()

    def _valitse_lisattavat_pdf(self) -> None:
        polut = filedialog.askopenfilenames(
            title="Valitse lisättävät PDF-tiedostot",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        )
        if polut:
            self.lisattavat_pdf = list(polut)
            self.lisattavat_pdf_label.configure(text=f"Valittu {len(self.lisattavat_pdf)} PDF-tiedostoa")
            self._kirjaa_loki(f"Valittiin {len(self.lisattavat_pdf)} lisättävää PDF-tiedostoa.")
            if self.kohde_pdf:
                self._paivita_yhdistely_esikatselu()
            else:
                self._nayta_pdf_esikatselu(
                    self.lisattavat_pdf[0],
                    lisarivit=[f"Valittu {len(self.lisattavat_pdf)} lisättävää PDF-tiedostoa"],
                )

    def _valitse_tulostettava_pdf(self) -> None:
        polku = filedialog.askopenfilename(
            title="Valitse tulostettava PDF",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        )
        if polku:
            self.tulostettava_pdf = polku
            self.tulosta_label.configure(text=Path(polku).name)
            self._kirjaa_loki(f"Valittiin tulostettava PDF: {polku}")
            self._nayta_pdf_esikatselu(polku)

    def _suorita_kuvat_pdfksi(self) -> None:
        if not self.valitut_kuvat:
            messagebox.showwarning("Puuttuva valinta", "Valitse ensin vähintään yksi kuvatiedosto.")
            return

        kohde = filedialog.asksaveasfilename(
            title="Tallenna PDF nimellä",
            defaultextension=".pdf",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        )
        if not kohde:
            return

        try:
            luotu = muunna_kuvat_pdfksi(self.valitut_kuvat, kohde)
            self._kirjaa_loki(f"PDF luotu kuvista: {luotu}")
            messagebox.showinfo("Valmis", f"PDF tallennettiin:\n{luotu}")
            self._nayta_pdf_esikatselu(str(luotu))
        except Exception as exc:
            self._kirjaa_loki(f"Virhe kuvien PDF-muunnoksessa: {exc}")
            messagebox.showerror("Virhe", str(exc))

    def _suorita_teksti_pdfksi(self) -> None:
        if not self.valittu_tekstitiedosto:
            messagebox.showwarning("Puuttuva valinta", "Valitse ensin tekstitiedosto.")
            return

        kohde = filedialog.asksaveasfilename(
            title="Tallenna PDF nimellä",
            defaultextension=".pdf",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        )
        if not kohde:
            return

        try:
            luotu = muunna_teksti_pdfksi(self.valittu_tekstitiedosto, kohde)
            self._kirjaa_loki(f"PDF luotu tekstistä: {luotu}")
            messagebox.showinfo("Valmis", f"PDF tallennettiin:\n{luotu}")
            self._nayta_pdf_esikatselu(str(luotu))
        except Exception as exc:
            self._kirjaa_loki(f"Virhe tekstin PDF-muunnoksessa: {exc}")
            messagebox.showerror("Virhe", str(exc))

    def _kysy_uusi_pdf_polku(self) -> str | None:
        kohde_polku = Path(self.kohde_pdf)
        ehdotus = f"{kohde_polku.stem}_yhdistetty.pdf"
        return filedialog.asksaveasfilename(
            title="Tallenna uusi PDF nimellä",
            initialdir=str(kohde_polku.parent),
            initialfile=ehdotus,
            defaultextension=".pdf",
            filetypes=[("PDF-tiedostot", "*.pdf")],
        ) or None

    def _suorita_lisaa_sivut(self) -> None:
        if not self.kohde_pdf or not self.lisattavat_pdf:
            messagebox.showwarning(
                "Puuttuva valinta",
                "Valitse sekä kohde-PDF että vähintään yksi lisättävä PDF-tiedosto.",
            )
            return

        try:
            paivitetty = lisaa_sivuja_pdfaan(self.kohde_pdf, self.lisattavat_pdf, None)
            self._kirjaa_loki(f"Sivut lisätty PDF-tiedostoon: {paivitetty}")
            messagebox.showinfo("Valmis", f"Sivut lisätty:\n{paivitetty}")
            self._nayta_pdf_esikatselu(str(paivitetty))
        except Exception as exc:
            self._kirjaa_loki(f"Virhe sivujen lisäämisessä: {exc}")
            messagebox.showerror("Virhe", str(exc))

    def _suorita_tallenna_uutena_pdfna(self) -> None:
        if not self.kohde_pdf or not self.lisattavat_pdf:
            messagebox.showwarning(
                "Puuttuva valinta",
                "Valitse sekä kohde-PDF että vähintään yksi lisättävä PDF-tiedosto.",
            )
            return

        tulos_polku = self._kysy_uusi_pdf_polku()
        if not tulos_polku:
            return

        try:
            luotu = lisaa_sivuja_pdfaan(self.kohde_pdf, self.lisattavat_pdf, tulos_polku)
            self._kirjaa_loki(f"Uusi PDF tallennettu: {luotu}")
            messagebox.showinfo("Valmis", f"Uusi PDF tallennettiin:\n{luotu}")
            self._nayta_pdf_esikatselu(str(luotu))
        except Exception as exc:
            self._kirjaa_loki(f"Virhe uuden PDF:n tallennuksessa: {exc}")
            messagebox.showerror("Virhe", str(exc))

    def _suorita_tulostus(self) -> None:
        if not self.tulostettava_pdf:
            messagebox.showwarning("Puuttuva valinta", "Valitse ensin tulostettava PDF-tiedosto.")
            return

        try:
            polku = tulosta_pdf_windows(self.tulostettava_pdf)
            self._kirjaa_loki(f"Lähetetty tulostusjonoon: {polku}")
            messagebox.showinfo("Tulostus", f"PDF lähetettiin tulostusjonoon:\n{polku}")
        except Exception as exc:
            self._kirjaa_loki(f"Virhe tulostuksessa: {exc}")
            messagebox.showerror("Virhe", str(exc))


if __name__ == "__main__":
    app = PdfTyokalupakkiApp()
    app.mainloop()