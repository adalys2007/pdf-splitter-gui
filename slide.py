import os
import sys
import threading
import customtkinter as ctk
from tkinter import filedialog
from PyPDF2 import PdfReader, PdfWriter


def _load_fitz():
    """Charge PyMuPDF (fitz), y compris depuis le venv local si besoin."""
    try:
        import fitz as _fitz
        return _fitz
    except ImportError:
        pass
    try:
        import pymupdf as _fitz
        return _fitz
    except ImportError:
        pass
    root = os.path.dirname(os.path.abspath(__file__))
    for sub in ("Lib/site-packages", "lib/site-packages"):
        site = os.path.join(root, "venv", sub)
        if os.path.isdir(site) and site not in sys.path:
            sys.path.insert(0, site)
            try:
                import fitz as _fitz
                return _fitz
            except ImportError:
                try:
                    import pymupdf as _fitz
                    return _fitz
                except ImportError:
                    pass
    return None


fitz = _load_fitz()

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

# Palette utilisateur
OLIVE = "#546B41"
SAGE = "#99AD7A"
TAN = "#DCCCAC"
CREAM = "#FFF8EC"

BG = CREAM
CARD = TAN
CARD_HOVER = SAGE
ACCENT = OLIVE
ACCENT_HOVER = "#455635"
SECONDARY = SAGE
TEXT = OLIVE
TEXT_MUTED = "#6a7d58"
TEXT_ON_DARK = CREAM
SUCCESS = OLIVE
WARNING = "#8a7340"
ERROR = "#a04040"


def format_size(nbytes):
    if nbytes < 1024:
        return f"{nbytes} o"
    if nbytes < 1024 ** 2:
        return f"{nbytes / 1024:.1f} Ko"
    return f"{nbytes / 1024 ** 2:.2f} Mo"


def merge_and_compress(pdf_paths, output_path, level):
    if fitz is None:
        raise RuntimeError(
            "PyMuPDF introuvable. Lancez avec le venv :\n"
            r'  .\venv\Scripts\python.exe slide.py'
        )

    merged = fitz.open()
    for path in pdf_paths:
        src = fitz.open(path)
        merged.insert_pdf(src)
        src.close()

    if level >= 1:
        merged.rewrite_images(
            dpi_threshold=200 if level == 1 else 120,
            dpi_target=96 if level == 1 else 72,
            quality=55 if level == 1 else 35,
        )

    save_kw = dict(
        garbage=4 if level >= 1 else 2,
        clean=True,
        deflate=True,
        deflate_images=level >= 1,
        deflate_fonts=level >= 1,
        pretty=False,
    )
    if level >= 2:
        save_kw["use_objstms"] = 1
        save_kw["compression_effort"] = 100

    merged.save(output_path, **save_kw)
    merged.close()


class PDFStudioApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.configure(fg_color=BG)

        self.title("PDF Studio")
        self.geometry("640x800")
        self.minsize(804, 900)

        self.total_pages = 0
        self._running = False
        self.merge_files = []

        self._build_header()
        self._build_tabs()
        self._check_fitz_on_start()

    def _check_fitz_on_start(self):
        if fitz is None:
            self.status_merge.configure(
                text="PyMuPDF : lancez avec .\\venv\\Scripts\\python.exe slide.py",
                text_color=WARNING,
            )

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 8))

        ctk.CTkLabel(
            header,
            text="PDF Studio",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Découper · Fusionner · Compresser",
            font=ctk.CTkFont(size=14),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(header, height=3, fg_color=OLIVE, corner_radius=2).pack(fill="x", pady=(12, 0))

    def _build_tabs(self):
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=CARD,
            segmented_button_fg_color=BG,
            segmented_button_selected_color=OLIVE,
            segmented_button_selected_hover_color=ACCENT_HOVER,
            segmented_button_unselected_color=TAN,
            segmented_button_unselected_hover_color=SAGE,
            text_color=TEXT,
        )
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(8, 20))

        self._build_split_tab(self.tabview.add("  Découper  "))
        self._build_merge_tab(self.tabview.add("  Fusionner  "))

    def _card(self, parent, **kw):
        return ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12, **kw)

    def _section_label(self, parent, text):
        ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=4, pady=(0, 6))

    # ─── Split tab ────────────────────────────────────────────
    def _build_split_tab(self, parent):
        parent.configure(fg_color="transparent")

        card_pdf = self._card(parent)
        card_pdf.pack(fill="x", pady=(8, 10))
        inner = ctk.CTkFrame(card_pdf, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=14)
        self._section_label(inner, "FICHIER SOURCE")
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(fill="x")
        self.entry_pdf = ctk.CTkEntry(
            row, placeholder_text="Choisir un PDF…", height=38,
            border_color=OLIVE, text_color=TEXT,
        )
        self.entry_pdf.pack(side="left", expand=True, fill="x", padx=(0, 8))
        ctk.CTkButton(
            row, text="Parcourir", width=100, height=38,
            fg_color=OLIVE, hover_color=ACCENT_HOVER, text_color=TEXT_ON_DARK,
            command=self.choose_pdf,
        ).pack(side="right")

        card_out = self._card(parent)
        card_out.pack(fill="x", pady=(0, 10))
        inner2 = ctk.CTkFrame(card_out, fg_color="transparent")
        inner2.pack(fill="x", padx=14, pady=14)
        self._section_label(inner2, "DOSSIER DE SORTIE")
        row2 = ctk.CTkFrame(inner2, fg_color="transparent")
        row2.pack(fill="x")
        self.entry_output = ctk.CTkEntry(
            row2, placeholder_text="Optionnel — dossier output par défaut", height=38, text_color=TEXT,
        )
        self.entry_output.pack(side="left", expand=True, fill="x", padx=(0, 8))
        ctk.CTkButton(
            row2, text="Dossier", width=100, height=38,
            fg_color=SAGE, hover_color=OLIVE, text_color=TEXT_ON_DARK,
            command=self.choose_output,
        ).pack(side="right")

        card_opts = self._card(parent)
        card_opts.pack(fill="x", pady=(0, 10))
        inner3 = ctk.CTkFrame(card_opts, fg_color="transparent")
        inner3.pack(fill="x", padx=14, pady=14)

        pref_row = ctk.CTkFrame(inner3, fg_color="transparent")
        pref_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(pref_row, text="Préfixe", text_color=TEXT_MUTED).pack(side="left")
        self.entry_prefix = ctk.CTkEntry(
            pref_row, placeholder_text="(vide = nom du fichier)", height=34, text_color=TEXT,
        )
        self.entry_prefix.pack(side="left", expand=True, fill="x", padx=(10, 0))

        self.mode_switch = ctk.CTkSwitch(
            inner3, text="Mode avancé", progress_color=OLIVE,
            text_color=TEXT, command=self.toggle_mode,
        )
        self.mode_switch.pack(anchor="w", pady=(0, 10))

        # ── Simple : 2 PDF, coupure à la page N ──
        self.simple_frame = ctk.CTkFrame(inner3, fg_color="transparent")
        self.simple_frame.pack(fill="x")
        ctk.CTkLabel(
            self.simple_frame,
            text="Découpage simple — 2 fichiers",
            font=ctk.CTkFont(weight="bold"),
            text_color=TEXT,
        ).pack(anchor="w")
        ctk.CTkLabel(
            self.simple_frame,
            text="PDF 1 : du début jusqu’à la page avant N  ·  PDF 2 : de la page N jusqu’à la fin",
            text_color=TEXT_MUTED,
            font=ctk.CTkFont(size=11),
        ).pack(anchor="w", pady=(2, 8))
        ctk.CTkLabel(
            self.simple_frame, text="Page de coupure (N)", text_color=TEXT,
        ).pack(anchor="w")
        self.slider_split = ctk.CTkSlider(
            self.simple_frame, from_=1, to=10, number_of_steps=9, progress_color=OLIVE,
            button_color=SAGE, button_hover_color=OLIVE,
        )
        self.slider_split.set(1)
        self.slider_split.pack(fill="x", pady=6)
        self.slider_split_label = ctk.CTkLabel(
            self.simple_frame, text="Page 1", text_color=OLIVE,
        )
        self.slider_split_label.pack(anchor="w")
        self.slider_split.configure(command=self.update_split_slider)

        # ── Avancé : N fichiers, pages optionnelles ──
        self.advanced_frame = ctk.CTkFrame(inner3, fg_color="transparent")
        self.advanced_frame.pack_forget()
        ctk.CTkLabel(
            self.advanced_frame,
            text="Découpage avancé",
            font=ctk.CTkFont(weight="bold"),
            text_color=TEXT,
        ).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(
            self.advanced_frame,
            text="Nombre de pages renseigné → découpe par blocs de X pages.\n"
                 "Sinon → répartition équitable selon le nombre de fichiers.",
            text_color=TEXT_MUTED,
            font=ctk.CTkFont(size=11),
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            self.advanced_frame, text="Nombre de fichiers *", text_color=TEXT,
        ).pack(anchor="w")
        self.entry_n_files = ctk.CTkEntry(
            self.advanced_frame, placeholder_text="Ex: 4", height=34, text_color=TEXT,
        )
        self.entry_n_files.pack(fill="x", pady=(4, 10))

        ctk.CTkLabel(
            self.advanced_frame, text="Pages par fichier (optionnel)", text_color=TEXT,
        ).pack(anchor="w")
        self.entry_pages_per = ctk.CTkEntry(
            self.advanced_frame,
            placeholder_text="Vide = pages totales ÷ nombre de fichiers",
            height=34,
            text_color=TEXT,
        )
        self.entry_pages_per.pack(fill="x", pady=4)

        self.progress_split = ctk.CTkProgressBar(
            parent, progress_color=OLIVE, fg_color=TAN,
        )
        self.progress_split.pack(fill="x", pady=(4, 8))
        self.progress_split.set(0)

        self.btn_split = ctk.CTkButton(
            parent, text="Découper le PDF", height=48,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=OLIVE, hover_color=ACCENT_HOVER, text_color=TEXT_ON_DARK,
            command=self.split_pdf,
        )
        self.btn_split.pack(fill="x", pady=(0, 6))

        self.status_split = ctk.CTkLabel(parent, text="", text_color=TEXT_MUTED)
        self.status_split.pack()

    # ─── Merge tab ────────────────────────────────────────────
    def _build_merge_tab(self, parent):
        parent.configure(fg_color="transparent")

        card_list = self._card(parent)
        card_list.pack(fill="both", expand=True, pady=(8, 10))
        inner = ctk.CTkFrame(card_list, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=14, pady=14)
        self._section_label(inner, "FICHIERS À FUSIONNER (ordre = ordre dans le PDF)")

        self.merge_list_frame = ctk.CTkScrollableFrame(
            inner, fg_color=CREAM, height=180,
            scrollbar_button_color=SAGE, scrollbar_button_hover_color=OLIVE,
        )
        self.merge_list_frame.pack(fill="both", expand=True, pady=(0, 10))
        ctk.CTkLabel(
            self.merge_list_frame,
            text="Aucun PDF — cliquez « Ajouter »",
            text_color=TEXT_MUTED,
        ).pack(pady=40)

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x")
        ctk.CTkButton(
            btn_row, text="+ Ajouter", width=90, height=36,
            fg_color=OLIVE, hover_color=ACCENT_HOVER, text_color=TEXT_ON_DARK,
            command=self.merge_add_files,
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            btn_row, text="Monter", width=70, height=36,
            fg_color=SAGE, hover_color=OLIVE, text_color=TEXT_ON_DARK,
            command=lambda: self.merge_move(-1),
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            btn_row, text="Descendre", width=90, height=36,
            fg_color=SAGE, hover_color=OLIVE, text_color=TEXT_ON_DARK,
            command=lambda: self.merge_move(1),
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            btn_row, text="Retirer", width=70, height=36,
            fg_color="#c9a0a0", hover_color=ERROR, text_color=TEXT_ON_DARK,
            command=self.merge_remove_selected,
        ).pack(side="right")

        card_out = self._card(parent)
        card_out.pack(fill="x", pady=(0, 10))
        inner2 = ctk.CTkFrame(card_out, fg_color="transparent")
        inner2.pack(fill="x", padx=14, pady=14)
        self._section_label(inner2, "FICHIER DE SORTIE")
        row = ctk.CTkFrame(inner2, fg_color="transparent")
        row.pack(fill="x")
        self.entry_merge_out = ctk.CTkEntry(
            row, placeholder_text="merged.pdf", height=38,
            border_color=OLIVE, text_color=TEXT,
        )
        self.entry_merge_out.pack(side="left", expand=True, fill="x", padx=(0, 8))
        ctk.CTkButton(
            row, text="Enregistrer sous", width=130, height=38,
            fg_color=OLIVE, hover_color=ACCENT_HOVER, text_color=TEXT_ON_DARK,
            command=self.merge_choose_output,
        ).pack(side="right")

        card_comp = self._card(parent)
        card_comp.pack(fill="x", pady=(0, 10))
        inner3 = ctk.CTkFrame(card_comp, fg_color="transparent")
        inner3.pack(fill="x", padx=14, pady=14)
        self._section_label(inner3, "COMPRESSION")
        self.compress_level = ctk.IntVar(value=2)
        for val, title, desc in [
            (0, "Légère", "fusion rapide"),
            (1, "Équilibrée", "images recompressées"),
            (2, "Maximum", "taille minimale"),
        ]:
            ctk.CTkRadioButton(
                inner3,
                text=f"{title} — {desc}",
                variable=self.compress_level,
                value=val,
                fg_color=OLIVE,
                text_color=TEXT,
                font=ctk.CTkFont(size=12),
            ).pack(anchor="w", pady=3)

        self.progress_merge = ctk.CTkProgressBar(
            parent, progress_color=OLIVE, fg_color=TAN,
        )
        self.progress_merge.pack(fill="x", pady=(4, 8))
        self.progress_merge.set(0)

        self.btn_merge = ctk.CTkButton(
            parent, text="Fusionner & compresser", height=48,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=OLIVE, hover_color=ACCENT_HOVER, text_color=TEXT_ON_DARK,
            command=self.merge_pdfs,
        )
        self.btn_merge.pack(fill="x", pady=(0, 6))

        self.status_merge = ctk.CTkLabel(
            parent, text="", text_color=TEXT_MUTED, wraplength=560,
        )
        self.status_merge.pack()

        self._merge_selected_idx = None

    def _refresh_merge_list(self):
        for w in self.merge_list_frame.winfo_children():
            w.destroy()

        if not self.merge_files:
            ctk.CTkLabel(
                self.merge_list_frame,
                text="Aucun PDF — cliquez « Ajouter »",
                text_color=TEXT_MUTED,
            ).pack(pady=40)
            self._merge_selected_idx = None
            return

        self.merge_row_widgets = []
        for i, path in enumerate(self.merge_files):
            row = ctk.CTkFrame(
                self.merge_list_frame, fg_color=TAN, corner_radius=8, height=36,
            )
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)
            name = os.path.basename(path)
            try:
                pages = len(PdfReader(path).pages)
                detail = f"{pages} p. · {format_size(os.path.getsize(path))}"
            except Exception:
                detail = "?"
            label = ctk.CTkLabel(
                row,
                text=f"{i + 1}. {name}  ({detail})",
                anchor="w",
                font=ctk.CTkFont(size=12),
                text_color=TEXT,
            )
            label.pack(side="left", fill="x", expand=True, padx=10)

            def select(idx=i):
                self._merge_select(idx)

            row.bind("<Button-1>", lambda e, fn=select: fn())
            label.bind("<Button-1>", lambda e, fn=select: fn())
            self.merge_row_widgets.append(row)

        if self._merge_selected_idx is not None and self._merge_selected_idx < len(self.merge_files):
            self._highlight_merge_row(self._merge_selected_idx)

    def _merge_select(self, idx):
        self._merge_selected_idx = idx
        self._highlight_merge_row(idx)

    def _highlight_merge_row(self, idx):
        if hasattr(self, "merge_row_widgets"):
            for i, r in enumerate(self.merge_row_widgets):
                r.configure(fg_color=OLIVE if i == idx else TAN)

    def merge_add_files(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if files:
            for f in files:
                if f not in self.merge_files:
                    self.merge_files.append(f)
            self._refresh_merge_list()

    def merge_remove_selected(self):
        if self._merge_selected_idx is not None:
            self.merge_files.pop(self._merge_selected_idx)
            self._merge_selected_idx = None
        elif self.merge_files:
            self.merge_files.pop()
        self._refresh_merge_list()

    def merge_move(self, direction):
        i = self._merge_selected_idx
        if i is None or len(self.merge_files) < 2:
            return
        j = i + direction
        if 0 <= j < len(self.merge_files):
            self.merge_files[i], self.merge_files[j] = self.merge_files[j], self.merge_files[i]
            self._merge_selected_idx = j
            self._refresh_merge_list()

    def merge_choose_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile="merged_compressed.pdf",
        )
        if path:
            self.entry_merge_out.delete(0, "end")
            self.entry_merge_out.insert(0, path)

    def merge_pdfs(self):
        if self._running:
            return
        if fitz is None:
            self.status_merge.configure(
                text="Lancez : .\\venv\\Scripts\\python.exe slide.py",
                text_color=ERROR,
            )
            return
        if not self.merge_files:
            self.status_merge.configure(text="Ajoutez au moins un PDF", text_color=ERROR)
            return

        self._running = True
        self.progress_merge.set(0)
        self.btn_merge.configure(state="disabled")
        self.status_merge.configure(text="Fusion en cours…", text_color=WARNING)
        threading.Thread(target=self._merge_thread, daemon=True).start()

    def _merge_thread(self):
        try:
            paths = list(self.merge_files)
            output = self.entry_merge_out.get().strip()
            if not output:
                output = os.path.join(
                    os.path.dirname(paths[0]), "merged_compressed.pdf",
                )
            level = self.compress_level.get()
            size_before = sum(os.path.getsize(p) for p in paths)
            self.after(0, lambda: self.progress_merge.set(0.3))
            merge_and_compress(paths, output, level)
            self.after(0, lambda: self.progress_merge.set(1.0))
            size_after = os.path.getsize(output)
            if size_before > 0:
                pct = (1 - size_after / size_before) * 100
                msg = (
                    f"Terminé ✔  {format_size(size_before)} → {format_size(size_after)} "
                    f"({'−' if pct >= 0 else '+'}{abs(pct):.0f}%)"
                )
            else:
                msg = f"Terminé ✔  {format_size(size_after)}"
            self.after(
                0,
                lambda: self.status_merge.configure(
                    text=f"{msg}\n{output}", text_color=SUCCESS,
                ),
            )
        except Exception as e:
            self.after(
                0, lambda: self.status_merge.configure(text=str(e), text_color=ERROR),
            )
            self.after(0, lambda: self.progress_merge.set(0))
        finally:
            self.after(0, self._finish_merge)

    def _finish_merge(self):
        self._running = False
        self.btn_merge.configure(state="normal")

    # ─── Split ────────────────────────────────────────────────
    def choose_pdf(self):
        file = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if file:
            self.entry_pdf.delete(0, "end")
            self.entry_pdf.insert(0, file)
            self.total_pages = len(PdfReader(file).pages)
            max_p = max(1, self.total_pages)
            self.slider_split.configure(to=max_p, number_of_steps=max(1, max_p - 1))
            mid = max(1, self.total_pages // 2)
            self.slider_split.set(mid)
            self.update_split_slider(mid)
            self.status_split.configure(
                text=f"{self.total_pages} pages · {format_size(os.path.getsize(file))}",
                text_color=OLIVE,
            )

    def choose_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.entry_output.delete(0, "end")
            self.entry_output.insert(0, folder)

    def toggle_mode(self):
        if self.mode_switch.get():
            self.simple_frame.pack_forget()
            self.advanced_frame.pack(fill="x")
        else:
            self.advanced_frame.pack_forget()
            self.simple_frame.pack(fill="x")

    def update_split_slider(self, value):
        n = int(float(value))
        total = self.total_pages or "?"
        if n <= 1:
            preview = f"Page {n}  →  PDF1 vide  |  PDF2 : 1-{total}"
        else:
            preview = f"Page {n}  →  PDF1 : 1-{n - 1}  |  PDF2 : {n}-{total}"
        self.slider_split_label.configure(text=preview)

    def split_pdf(self):
        if self._running:
            return
        self._running = True
        self.progress_split.set(0)
        self.btn_split.configure(state="disabled")
        self.status_split.configure(text="Découpage en cours…", text_color=WARNING)
        threading.Thread(target=self._split_thread, daemon=True).start()

    def _update_progress_split(self, value, status_text=None, text_color=None):
        self.progress_split.set(value)
        if status_text:
            self.status_split.configure(
                text=status_text, text_color=text_color or TEXT_MUTED,
            )

    def _split_thread(self):
        try:
            pdf_path = self.entry_pdf.get().strip()
            output_dir = self.entry_output.get().strip()
            prefix = self.entry_prefix.get().strip()

            if not pdf_path:
                self.after(0, self._update_progress_split, 0, "Sélectionnez un PDF", ERROR)
                return

            reader = PdfReader(pdf_path)
            self.total_pages = len(reader.pages)

            if not output_dir:
                output_dir = os.path.join(os.path.dirname(pdf_path), "output")
            os.makedirs(output_dir, exist_ok=True)

            base = prefix or os.path.splitext(os.path.basename(pdf_path))[0]

            if not self.mode_switch.get():
                self._split_simple_two(reader, base, output_dir)
            else:
                self._split_advanced(reader, base, output_dir)

            self.after(0, self._update_progress_split, 1.0, f"Terminé ✔  {output_dir}", SUCCESS)

        except Exception as e:
            self.after(0, self._update_progress_split, 0, str(e), ERROR)
        finally:
            self.after(0, self._finish_split)

    def _split_simple_two(self, reader, base, output_dir):
        """2 PDF : part1 pages 0..N-1, part2 pages N..fin (N = page de coupure, 1-based)."""
        n = int(self.slider_split.get())
        if n < 2 or n > self.total_pages:
            raise ValueError(
                f"Page de coupure : choisissez entre 2 et {self.total_pages}",
            )

        idx = n - 1  # index 0-based où commence le 2e fichier
        parts = [
            (0, idx, f"{base}_part1.pdf"),
            (idx, self.total_pages, f"{base}_part2.pdf"),
        ]
        for i, (start, end, filename) in enumerate(parts):
            if start >= end:
                raise ValueError(
                    "Coupure invalide : le 2e PDF serait vide. Choisissez une page ≤ total.",
                )
            writer = PdfWriter()
            for p in range(start, end):
                writer.add_page(reader.pages[p])
            with open(os.path.join(output_dir, filename), "wb") as f:
                writer.write(f)
            label = "PDF 1" if i == 0 else "PDF 2"
            self.after(
                0, self._update_progress_split,
                (i + 1) / 2, f"{label} : pages {start + 1}-{end}",
            )

    def _split_advanced(self, reader, base, output_dir):
        raw_files = self.entry_n_files.get().strip()
        raw_pages = self.entry_pages_per.get().strip()

        if not raw_files.isdigit():
            raise ValueError("Indiquez le nombre de fichiers")
        n_files = int(raw_files)
        if n_files <= 0:
            raise ValueError("Le nombre de fichiers doit être > 0")

        if raw_pages:
            if not raw_pages.isdigit():
                raise ValueError("Nombre de pages invalide")
            pages_per = int(raw_pages)
            if pages_per <= 0:
                raise ValueError("Le nombre de pages doit être > 0")
            self._split_by_pages(reader, base, output_dir, pages_per)
            return

        if n_files > self.total_pages:
            raise ValueError(
                f"Impossible : {n_files} fichiers pour {self.total_pages} pages",
            )
        pages_per = self.total_pages // n_files
        extra = self.total_pages % n_files
        start = 0
        for i in range(n_files):
            size = pages_per + (1 if i < extra else 0)
            self._write_pages(
                reader, base, output_dir, start, start + size, i + 1, n_files,
            )
            start += size

    def _finish_split(self):
        self._running = False
        self.btn_split.configure(state="normal")

    def _split_by_pages(self, reader, base, output_dir, pages_per_file):
        count = 0
        part = 1
        total_parts = (self.total_pages + pages_per_file - 1) // pages_per_file
        while count < self.total_pages:
            end = min(count + pages_per_file, self.total_pages)
            self._write_pages(
                reader, base, output_dir, count, end, part, total_parts,
            )
            count = end
            part += 1

    def _write_pages(self, reader, base, output_dir, start, end, part, total):
        writer = PdfWriter()
        for i in range(start, end):
            writer.add_page(reader.pages[i])
        path = os.path.join(output_dir, f"{base}_part_{part}.pdf")
        with open(path, "wb") as f:
            writer.write(f)
        self.after(
            0, self._update_progress_split,
            part / total, f"Fichier {part}/{total} (p. {start + 1}-{end})",
        )


if __name__ == "__main__":
    app = PDFStudioApp()
    app.mainloop()
