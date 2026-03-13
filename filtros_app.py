"""
Prática 1 — Filtros "Sabor Instagram"
Processamento Digital de Imagens
Interface gráfica com Tkinter + OpenCV
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
from PIL import Image, ImageTk
import os


# ──────────────────────────────────────────────
#  FILTROS
# ──────────────────────────────────────────────


def filtro_preto_branco(img):
    """Grayscale com luminância ponderada ITU-R BT.601"""
    cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(cinza, cv2.COLOR_GRAY2BGR)


def filtro_alto_contraste(img, limiar=128):
    """Binarização por limiar definido pelo usuário"""
    cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, bin_ = cv2.threshold(cinza, limiar, 255, cv2.THRESH_BINARY)
    return cv2.cvtColor(bin_, cv2.COLOR_GRAY2BGR)


def filtro_vintage(img):
    """Efeito sépia com redução do canal azul"""
    f = img.astype(np.float32)
    b, g, r = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    nr = r * 0.393 + g * 0.769 + b * 0.189
    ng = r * 0.349 + g * 0.686 + b * 0.168
    nb = (r * 0.272 + g * 0.534 + b * 0.131) * 0.70
    out = np.stack([nb, ng, nr], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def filtro_desenho(img):
    """Detecção de bordas Canny — estilo esboço a lápis"""
    cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    suav = cv2.GaussianBlur(cinza, (5, 5), 0)
    bordas = cv2.Canny(suav, 50, 150)
    esboço = cv2.bitwise_not(bordas)
    return cv2.cvtColor(esboço, cv2.COLOR_GRAY2BGR)


# ──────────────────────────────────────────────
#  APLICAÇÃO
# ──────────────────────────────────────────────


class PixelGramApp:
    PREVIEW_MAX = 480
    THUMB_SIZE = (160, 110)

    DARK = "#0f0f14"
    PANEL = "#17171f"
    CARD = "#1e1e28"
    BORD = "#2a2a3a"
    ACC = "#ff6b35"
    ACC2 = "#a855f7"
    TEXT = "#f0f0f5"
    MUTED = "#6b6b80"
    WHITE = "#ffffff"

    FILTROS = [
        ("⬜  Preto e Branco", "grayscale", "Luminância ponderada ITU-R BT.601"),
        ("◼  Alto Contraste", "binary", "Binarização com limiar configurável"),
        ("📷  Vintage / Sépia", "vintage", "Tom sépia + redução do canal azul"),
        ("✏️  Desenho / Cartoon", "cartoon", "Detecção de bordas com Canny"),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("PixelGram — Filtros de Imagem")
        self.root.configure(bg=self.DARK)
        self.root.geometry("1100x680")
        self.root.minsize(900, 580)

        self.img_original = None  # numpy BGR
        self.img_resultado = None
        self.img_path = None
        self.filtro_ativo = tk.StringVar(value="grayscale")
        self.limiar_var = tk.IntVar(value=128)

        self._build_ui()
        self._bind_keys()

    # ── UI ──────────────────────────────────
    def _build_ui(self):
        self._build_header()
        content = tk.Frame(self.root, bg=self.DARK)
        content.pack(fill="both", expand=True)
        self._build_sidebar(content)
        self._build_canvas_area(content)

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=self.PANEL, height=54)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        logo_box = tk.Frame(hdr, bg=self.ACC, width=36, height=36)
        logo_box.place(x=20, rely=0.5, anchor="w")
        tk.Label(
            logo_box,
            text="Px",
            bg=self.ACC,
            fg=self.WHITE,
            font=("Courier", 13, "bold"),
        ).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            hdr,
            text="PixelGram",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Helvetica", 15, "bold"),
        ).place(x=65, rely=0.5, anchor="w")

        tk.Label(
            hdr,
            text="Prática 1 — Filtros de Imagem  |  PDI",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Courier", 9),
        ).place(relx=1, x=-20, rely=0.5, anchor="e")

    def _build_sidebar(self, parent):
        side = tk.Frame(parent, bg=self.PANEL, width=300)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        inner = tk.Frame(side, bg=self.PANEL)
        inner.pack(fill="both", expand=True, padx=18, pady=18)

        # ── Upload
        self._section_label(inner, "CARREGAR IMAGEM")
        self._upload_btn(inner)

        tk.Frame(inner, bg=self.BORD, height=1).pack(fill="x", pady=16)

        # ── Filtros
        self._section_label(inner, "FILTRO")
        for label, key, desc in self.FILTROS:
            self._filter_radio(inner, label, key, desc)

        tk.Frame(inner, bg=self.BORD, height=1).pack(fill="x", pady=14)

        # ── Limiar (só aparece para binary)
        self.limiar_frame = tk.Frame(inner, bg=self.PANEL)
        self.limiar_frame.pack(fill="x")
        self._section_label(self.limiar_frame, "LIMIAR DE BINARIZAÇÃO")
        self._slider(self.limiar_frame)
        tk.Frame(inner, bg=self.BORD, height=1).pack(fill="x", pady=14)
        self._toggle_limiar()

        # ── Botões de ação
        self._action_buttons(inner)

    def _section_label(self, parent, text):
        tk.Label(
            parent,
            text=text,
            bg=parent["bg"],
            fg=self.MUTED,
            font=("Courier", 8, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

    def _upload_btn(self, parent):
        btn = tk.Button(
            parent,
            text="🖼   Abrir Imagem",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            cursor="hand2",
            activebackground=self.ACC,
            activeforeground=self.WHITE,
            pady=10,
            command=self._abrir_imagem,
        )
        btn.pack(fill="x", pady=(0, 4))
        self._hover(btn, self.ACC, self.WHITE, self.CARD, self.TEXT)

        self.file_label = tk.Label(
            parent,
            text="Nenhuma imagem carregada",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Courier", 8),
            anchor="w",
            wraplength=260,
        )
        self.file_label.pack(fill="x")

    def _filter_radio(self, parent, label, key, desc):
        frame = tk.Frame(parent, bg=self.CARD, cursor="hand2")
        frame.pack(fill="x", pady=3)

        rb = tk.Radiobutton(
            frame,
            text=label,
            variable=self.filtro_ativo,
            value=key,
            bg=self.CARD,
            fg=self.TEXT,
            selectcolor=self.CARD,
            activebackground=self.CARD,
            activeforeground=self.ACC,
            font=("Helvetica", 10, "bold"),
            indicatoron=True,
            relief="flat",
            command=self._toggle_limiar,
            padx=10,
            pady=6,
        )
        rb.pack(anchor="w", fill="x")

        tk.Label(
            frame,
            text=f"  {desc}",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Courier", 8),
            anchor="w",
        ).pack(anchor="w", padx=10, pady=(0, 6))

        frame.bind("<Button-1>", lambda e, k=key: self._select_filter(k))

    def _select_filter(self, key):
        self.filtro_ativo.set(key)
        self._toggle_limiar()

    def _toggle_limiar(self):
        if self.filtro_ativo.get() == "binary":
            self.limiar_frame.pack(fill="x")
        else:
            self.limiar_frame.pack_forget()

    def _slider(self, parent):
        row = tk.Frame(parent, bg=parent["bg"])
        row.pack(fill="x", pady=(0, 8))

        self.slider_lbl = tk.Label(
            row,
            text="128",
            bg=parent["bg"],
            fg=self.ACC,
            font=("Courier", 11, "bold"),
            width=4,
            anchor="e",
        )
        self.slider_lbl.pack(side="right")

        s = tk.Scale(
            row,
            from_=0,
            to=255,
            orient="horizontal",
            variable=self.limiar_var,
            bg=parent["bg"],
            fg=self.TEXT,
            troughcolor=self.BORD,
            highlightthickness=0,
            activebackground=self.ACC,
            sliderrelief="flat",
            showvalue=False,
            length=180,
            command=lambda v: self.slider_lbl.config(text=v),
        )
        s.pack(side="left", fill="x", expand=True)

    def _action_buttons(self, parent):
        self.apply_btn = tk.Button(
            parent,
            text="▶  Aplicar Filtro",
            bg=self.ACC,
            fg=self.WHITE,
            font=("Helvetica", 11, "bold"),
            relief="flat",
            cursor="hand2",
            activebackground="#e05a2b",
            activeforeground=self.WHITE,
            pady=11,
            state="disabled",
            command=self._aplicar_filtro,
        )
        self.apply_btn.pack(fill="x", pady=(0, 8))

        self.save_btn = tk.Button(
            parent,
            text="💾  Salvar Resultado",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Helvetica", 10),
            relief="flat",
            cursor="hand2",
            activebackground=self.BORD,
            activeforeground=self.TEXT,
            pady=9,
            state="disabled",
            command=self._salvar_imagem,
        )
        self.save_btn.pack(fill="x")

    def _build_canvas_area(self, parent):
        area = tk.Frame(parent, bg=self.DARK)
        area.pack(side="left", fill="both", expand=True)

        # ── Top: dois painéis lado a lado
        panels = tk.Frame(area, bg=self.DARK)
        panels.pack(fill="both", expand=True, padx=20, pady=20)

        self.orig_frame = self._img_panel(panels, "ORIGINAL")
        self.orig_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.res_frame = self._img_panel(panels, "RESULTADO")
        self.res_frame.pack(side="left", fill="both", expand=True)

        # ── Status bar
        self.status_var = tk.StringVar(value="Carregue uma imagem para começar.")
        status = tk.Frame(area, bg=self.PANEL, height=32)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)
        tk.Label(
            status,
            textvariable=self.status_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Courier", 9),
            anchor="w",
            padx=14,
        ).pack(fill="both", expand=True)

    def _img_panel(self, parent, title):
        frame = tk.Frame(
            parent, bg=self.CARD, highlightbackground=self.BORD, highlightthickness=1
        )
        tk.Label(
            frame,
            text=title,
            bg=self.CARD,
            fg=self.MUTED,
            font=("Courier", 8, "bold"),
            pady=8,
        ).pack()
        tk.Frame(frame, bg=self.BORD, height=1).pack(fill="x")

        # canvas area
        canvas_frame = tk.Frame(frame, bg=self.CARD)
        canvas_frame.pack(fill="both", expand=True)

        lbl = tk.Label(
            canvas_frame,
            bg=self.CARD,
            text="—" if title == "RESULTADO" else "Sem imagem",
            fg=self.MUTED,
            font=("Courier", 10),
        )
        lbl.pack(expand=True)

        if title == "ORIGINAL":
            self.orig_lbl = lbl
        else:
            self.res_lbl = lbl

        return frame

    # ── LÓGICA ──────────────────────────────
    def _abrir_imagem(self):
        path = filedialog.askopenfilename(
            title="Selecionar imagem",
            filetypes=[
                ("Imagens", "*.jpg *.jpeg *.png *.bmp *.webp *.tiff"),
                ("Todos", "*.*"),
            ],
        )
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            messagebox.showerror("Erro", "Não foi possível carregar a imagem.")
            return
        self.img_path = path
        self.img_original = img
        self.img_resultado = None

        # Atualiza UI
        nome = os.path.basename(path)
        self.file_label.config(text=f"✔  {nome}", fg="#22d3ee")
        self._exibir_preview(img, self.orig_lbl)
        self.res_lbl.config(image="", text="—")
        self.res_lbl.image = None
        self.apply_btn.config(state="normal")
        self.save_btn.config(state="disabled")
        self._status(f"Imagem carregada: {img.shape[1]}×{img.shape[0]} px  |  {nome}")

    def _aplicar_filtro(self):
        if self.img_original is None:
            return
        f = self.filtro_ativo.get()

        if f == "grayscale":
            res = filtro_preto_branco(self.img_original)
        elif f == "binary":
            res = filtro_alto_contraste(self.img_original, self.limiar_var.get())
        elif f == "vintage":
            res = filtro_vintage(self.img_original)
        elif f == "cartoon":
            res = filtro_desenho(self.img_original)
        else:
            return

        self.img_resultado = res
        self._exibir_preview(res, self.res_lbl)
        self.save_btn.config(state="normal")

        nomes = {
            "grayscale": "Preto e Branco",
            "binary": f"Alto Contraste (limiar={self.limiar_var.get()})",
            "vintage": "Vintage / Sépia",
            "cartoon": "Desenho / Cartoon",
        }
        self._status(f"✔  Filtro aplicado: {nomes[f]}")

    def _salvar_imagem(self):
        if self.img_resultado is None:
            return
        base, ext = os.path.splitext(self.img_path)
        filtro = self.filtro_ativo.get()
        sugestao = f"{os.path.basename(base)}_{filtro}{ext}"

        path = filedialog.asksaveasfilename(
            title="Salvar imagem",
            initialfile=sugestao,
            defaultextension=ext,
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp")],
        )
        if not path:
            return
        cv2.imwrite(path, self.img_resultado)
        self._status(f"💾  Salvo em: {os.path.basename(path)}")
        messagebox.showinfo("Salvo!", f"Imagem salva em:\n{path}")

    def _exibir_preview(self, img_bgr, label):
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        h, w = img_rgb.shape[:2]
        escala = min(self.PREVIEW_MAX / w, self.PREVIEW_MAX / h, 1.0)
        nw, nh = max(1, int(w * escala)), max(1, int(h * escala))
        img_pil = Image.fromarray(img_rgb).resize((nw, nh), Image.LANCZOS)
        img_tk = ImageTk.PhotoImage(img_pil)
        label.config(image=img_tk, text="")
        label.image = img_tk

    def _status(self, msg):
        self.status_var.set(f"  {msg}")

    def _hover(self, widget, bg_on, fg_on, bg_off, fg_off):
        widget.bind("<Enter>", lambda e: widget.config(bg=bg_on, fg=fg_on))
        widget.bind("<Leave>", lambda e: widget.config(bg=bg_off, fg=fg_off))

    def _bind_keys(self):
        self.root.bind("<Return>", lambda e: self._aplicar_filtro())
        self.root.bind("<Control-o>", lambda e: self._abrir_imagem())
        self.root.bind("<Control-s>", lambda e: self._salvar_imagem())


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    try:
        from PIL import Image, ImageTk
    except ImportError:
        print("Instale Pillow: pip install Pillow")
        exit(1)
    try:
        import cv2
    except ImportError:
        print("Instale OpenCV: pip install opencv-python")
        exit(1)

    root = tk.Tk()
    app = PixelGramApp(root)
    root.mainloop()
