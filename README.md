# 📷 PixelGram — Filtros de Imagem

> **Prática 1 — Filtros "Sabor Instagram"**  
> Disciplina: Processamento Digital de Imagens  
> Entrega: 17/03/2026

---

## Descrição

Aplicação desktop em Python que simula filtros de redes sociais (estilo Instagram) aplicados sobre imagens carregadas pelo usuário. A interface gráfica foi desenvolvida com **Tkinter** e o processamento das imagens utiliza **OpenCV** e **NumPy**.

O usuário pode carregar uma imagem, escolher um dos 4 filtros disponíveis, visualizar o resultado lado a lado com o original e salvar a imagem processada.

---

## Filtros implementados

### 1. ⬜ Preto e Branco (Grayscale)

Converte a imagem colorida para tons de cinza usando a fórmula de **luminância ponderada ITU-R BT.601**:

```
Y = 0.299×R + 0.587×G + 0.114×B
```

Essa ponderação respeita a sensibilidade do olho humano às diferentes frequências de luz, produzindo um resultado mais natural do que uma simples média aritmética dos canais.

**Função OpenCV:** `cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)`

---

### 2. ◼ Alto Contraste (Binarização)

Transforma a imagem em preto e branco puro (binário) com base em um **valor de limiar** definido pelo usuário via slider (0–255).

- Pixels com luminância **≥ limiar** → branco (255)  
- Pixels com luminância **< limiar** → preto (0)

**Função OpenCV:** `cv2.threshold(img, limiar, 255, cv2.THRESH_BINARY)`

---

### 3. 📷 Vintage / Sépia

Cria um efeito de fotografia antiga por meio de uma **transformação matricial** nos canais de cor:

```
R' = R×0.393 + G×0.769 + B×0.189
G' = R×0.349 + G×0.686 + B×0.168
B' = (R×0.272 + G×0.534 + B×0.131) × 0.70
```

O canal azul é reduzido em 30% para reforçar o tom quente e envelhecido característico de fotografias analógicas.

---

### 4. ✏️ Desenho / Cartoon

Simula um esboço a lápis usando **detecção de bordas Canny**:

1. Conversão para escala de cinza
2. Suavização com filtro Gaussiano 5×5 (reduz ruído)
3. Detecção de bordas com `cv2.Canny(threshold1=50, threshold2=150)`
4. Inversão da imagem: bordas pretas sobre fundo branco

---

## Requisitos

- Python 3.8+
- opencv-python
- Pillow
- numpy (instalado junto com o OpenCV)

Tkinter já vem incluído na instalação padrão do Python — não precisa instalar separadamente.

---

## Instalação e execução

**1. Clone ou baixe o projeto:**

```bash
git clone https://github.com/Michelfviana/pixelgram.git
cd pixelgram
```

**2. Instale as dependências:**

```bash
pip install opencv-python Pillow
```

**3. Execute:**

```bash
python filtros_app.py
```

---

## Como usar

1. Clique em **"🖼 Abrir Imagem"** e selecione um arquivo (JPG, PNG, BMP, WEBP, TIFF)
2. Escolha um dos 4 filtros na barra lateral
3. Se escolher **Alto Contraste**, ajuste o slider do limiar (0–255)
4. Clique em **"▶ Aplicar Filtro"**
5. O resultado aparece ao lado da imagem original
6. Clique em **"💾 Salvar Resultado"** para exportar a imagem processada

### Atalhos de teclado

| Atalho | Ação |
|--------|------|
| `Ctrl + O` | Abrir imagem |
| `Enter` | Aplicar filtro |
| `Ctrl + S` | Salvar resultado |

---

## Estrutura do projeto

```
pixelgram/
├── filtros_app.py   # Aplicação principal (UI + filtros)
└── README.md
```

---

## Tecnologias

| Biblioteca | Uso |
|-----------|-----|
| `tkinter` | Interface gráfica (nativa do Python) |
| `opencv-python` | Leitura, escrita e processamento de imagens |
| `numpy` | Operações matriciais nos filtros |
| `Pillow` | Conversão para exibição no Tkinter |
