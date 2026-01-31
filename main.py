import sys
from pathlib import Path

import pandas as pd
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton,
    QVBoxLayout, QHBoxLayout, QMenuBar,
    QTabWidget, QTextEdit, QPlainTextEdit,
    QFormLayout, QLineEdit, QComboBox, QSpinBox
)


class Okno(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Analiza pacjentów - GUI")
        self.resize(1000, 650)

        self.df = None

        # ===== MENU =====
        self.menu = QMenuBar(self)
        menu_plik = self.menu.addMenu("Plik")
        akcja_wczytaj = menu_plik.addAction("Wczytaj pacjenci.csv")
        akcja_wyjscie = menu_plik.addAction("Wyjście")
        akcja_wczytaj.triggered.connect(self.wczytaj_plik)
        akcja_wyjscie.triggered.connect(self.close)

        # ===== PANEL BOCZNY =====
        self.btn_dane = QPushButton("Dane")
        self.btn_dane.clicked.connect(self.wczytaj_plik)

        self.btn_wyswietl = QPushButton("Wyświetl wszystko")
        self.btn_wyswietl.clicked.connect(self.wyswietl_wszystko)

        # ===== ZAKŁADKI =====
        self.tabs = QTabWidget()

        self.tab_glowna = QTextEdit()
        self.tab_glowna.setReadOnly(True)
        self.tab_glowna.setPlainText("Kliknij 'Dane', aby wczytać pacjenci.csv.")
        self.tabs.addTab(self.tab_glowna, "główna")

        # ===== FILTROWANIE (widget) =====
        self.filtr_widget = QWidget()
        filtr_layout = QVBoxLayout(self.filtr_widget)

        form = QFormLayout()

        self.wiek_min = QSpinBox(); self.wiek_min.setRange(0, 120); self.wiek_min.setValue(0)
        self.wiek_max = QSpinBox(); self.wiek_max.setRange(0, 120); self.wiek_max.setValue(120)

        self.cis_min = QSpinBox(); self.cis_min.setRange(0, 300); self.cis_min.setValue(0)
        self.cis_max = QSpinBox(); self.cis_max.setRange(0, 300); self.cis_max.setValue(300)

        self.plec_box = QComboBox()
        self.plec_box.addItems(["Wszystkie", "K", "M"])

        self.objawy_text = QLineEdit()
        self.objawy_text.setPlaceholderText("np. kaszel (szuka fragmentu)")

        form.addRow("Wiek min:", self.wiek_min)
        form.addRow("Wiek max:", self.wiek_max)
        form.addRow("Ciśnienie skurczowe min:", self.cis_min)
        form.addRow("Ciśnienie skurczowe max:", self.cis_max)
        form.addRow("Płeć:", self.plec_box)
        form.addRow("Objawy zawierają:", self.objawy_text)

        filtr_layout.addLayout(form)

        self.btn_filtruj = QPushButton("Filtruj")
        self.btn_filtruj.clicked.connect(self.filtruj_dane)
        filtr_layout.addWidget(self.btn_filtruj)

        self.wynik_filtra = QTextEdit()
        self.wynik_filtra.setReadOnly(True)
        self.wynik_filtra.setPlaceholderText("Tu pojawią się wyniki filtrowania...")
        filtr_layout.addWidget(self.wynik_filtra)

        self.tabs.addTab(self.filtr_widget, "filtrowanie danych")

        # pozostałe zakładki
        self.tab_wiek = QTextEdit(); self.tab_wiek.setReadOnly(True)
        self.tabs.addTab(self.tab_wiek, "wiek")

        self.tab_plec = QTextEdit(); self.tab_plec.setReadOnly(True)
        self.tabs.addTab(self.tab_plec, "płeć")

        self.tab_cisnienie = QTextEdit(); self.tab_cisnienie.setReadOnly(True)
        self.tabs.addTab(self.tab_cisnienie, "ciśnienie")

        self.tab_objawy = QTextEdit(); self.tab_objawy.setReadOnly(True)
        self.tabs.addTab(self.tab_objawy, "objawy")

        # ===== LOGI =====
        self.logi = QPlainTextEdit()
        self.logi.setReadOnly(True)
        self.logi.setPlaceholderText("Logi programu...")

        # ===== UKŁAD OKNA =====
        glowny = QVBoxLayout(self)
        glowny.setMenuBar(self.menu)

        srodek = QHBoxLayout()
        glowny.addLayout(srodek)

        panel = QVBoxLayout()
        panel.addWidget(self.btn_dane)
        panel.addWidget(self.btn_wyswietl)
        panel.addStretch()

        srodek.addLayout(panel, 1)
        srodek.addWidget(self.tabs, 4)

        glowny.addWidget(self.logi, 1)

        self.log("Aplikacja uruchomiona. Kliknij 'Dane' aby wczytać plik.")

    def log(self, msg: str):
        self.logi.appendPlainText(msg)

    def sciezka_pliku(self) -> Path:
        return Path(__file__).parent / "pacjenci.csv"

    def wczytaj_plik(self):
        plik = self.sciezka_pliku()

        if not plik.exists():
            self.df = None
            self.tab_glowna.setPlainText(f"Nie znaleziono pliku:\n{plik}")
            self.log("BŁĄD: pacjenci.csv nie istnieje w folderze projektu.")
            return

        try:
            self.df = pd.read_csv(plik)
            self.log(f"Wczytano pacjenci.csv OK. Rekordów: {len(self.df)}")

            # ❗ Tu specjalnie NIE ustawiamy "Wczytano pacjenci.csv ✅" w oknie
            # tylko uzupełniamy zakładki:
            self.wypelnij_zakladki()

        except Exception as e:
            self.df = None
            self.tab_glowna.setPlainText(f"Błąd wczytywania:\n{e}")
            self.log(f"BŁĄD: {e}")

    def wypelnij_zakladki(self):
        if self.df is None:
            return

        wymagane = ["wiek", "płeć", "ciśnienie krwi", "objawy"]
        brak = [c for c in wymagane if c not in self.df.columns]
        if brak:
            self.tab_glowna.setPlainText(f"Brak kolumn w CSV: {brak}")
            self.log(f"BŁĄD: Brak kolumn {brak}")
            return

        self.tab_wiek.setPlainText(self.df[["ID pacjenta", "wiek"]].to_string(index=False))
        self.tab_plec.setPlainText(self.df[["ID pacjenta", "płeć"]].to_string(index=False))
        self.tab_cisnienie.setPlainText(self.df[["ID pacjenta", "ciśnienie krwi"]].to_string(index=False))
        self.tab_objawy.setPlainText(self.df[["ID pacjenta", "objawy"]].to_string(index=False))

        self.log("Uzupełniono zakładki: wiek, płeć, ciśnienie, objawy.")

    def wyswietl_wszystko(self):
        if self.df is None:
            self.tab_glowna.setPlainText("Najpierw kliknij 'Dane' aby wczytać pacjenci.csv")
            return
        self.tabs.setCurrentIndex(0)
        self.tab_glowna.setPlainText(self.df.to_string(index=False))
        self.log("Wyświetlono całą tabelę w zakładce 'główna'.")

    def filtruj_dane(self):
        if self.df is None:
            self.wynik_filtra.setPlainText("Najpierw wczytaj plik: pacjenci.csv")
            self.log("INFO: filtrowanie bez danych.")
            return

        df = self.df.copy()

        if "cisnienie_skurczowe" not in df.columns:
            df["cisnienie_skurczowe"] = df["ciśnienie krwi"].astype(str).str.split("/").str[0].astype(int)

        wmin, wmax = self.wiek_min.value(), self.wiek_max.value()
        cmin, cmax = self.cis_min.value(), self.cis_max.value()
        plec = self.plec_box.currentText()
        obj = self.objawy_text.text().strip()

        mask = df["wiek"].between(wmin, wmax) & df["cisnienie_skurczowe"].between(cmin, cmax)

        if plec in ("K", "M"):
            mask &= (df["płeć"] == plec)

        if obj:
            mask &= df["objawy"].astype(str).str.contains(obj, case=False, na=False)

        wynik = df.loc[mask]

        if wynik.empty:
            self.wynik_filtra.setPlainText("Brak wyników dla podanych kryteriów.")
        else:
            kolumny = ["ID pacjenta", "wiek", "płeć", "ciśnienie krwi", "tętno", "objawy"]
            kolumny = [c for c in kolumny if c in wynik.columns]
            self.wynik_filtra.setPlainText(wynik[kolumny].to_string(index=False))

        self.log(f"Filtr zastosowany -> {len(wynik)} rekordów.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    okno = Okno()
    okno.show()
    sys.exit(app.exec())
