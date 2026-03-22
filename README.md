# Carrossel Instagram com IA — Sistema de Geração por Código

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Playwright](https://img.shields.io/badge/Playwright-1.40%2B-green)

Gere carrosséis profissionais para Instagram (1080×1350px) diretamente via código — sem Canva, sem designer, sem prompts de imagem. Você define o conteúdo em JSON, o script renderiza os slides via Playwright e salva como PNG.

---

## Pré-requisitos

- Python 3.10 ou superior
- pip
- Git (opcional)

---

## Instalação

**Windows:**
```bat
install.bat
```

**Linux / Mac:**
```bash
chmod +x install.sh
./install.sh
```

**Manual:**
```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Configuração

Edite o `config.json` com seus dados:

```json
{
  "brand": {
    "name": "Seu Nome | @seuhandle"
  },
  "fonts": {
    "headline": "fonts/EBGaramond-Variable.ttf",
    "body": "fonts/Inter-Variable.ttf"
  },
  "cover_photo": "fotos/cover.jpg"
}
```

- Coloque suas fontes TTF na pasta `fonts/`
- Coloque sua foto de capa na pasta `fotos/`
- Edite `slides_content.json` com o conteúdo do seu carrossel

---

## Como usar

```bash
python generate_slides.py slides_content.json output/
```

Os slides serão salvos em `output/` como arquivos PNG numerados.

**Windows (atalho):**
```bat
run.bat
```

**Linux / Mac:**
```bash
./run.sh
```

---

## Estrutura dos 8 slides

| # | Tipo | Descrição |
|---|------|-----------|
| 1 | `capa` | Foto full-bleed com headline EB Garamond 118px e subtítulo |
| 2 | `corpo` | Fundo navy, filete vertical, título + corpo + cliffhanger |
| 3 | `cards` | 3 cards com número dourado e descrição (estatísticas, dados) |
| 4 | `hero_num` | Número gigante EB Garamond 348px com glow e arcos decorativos |
| 5 | `corpo_claro` | Fundo cinza claro, card navy interno com número e texto |
| 6 | `checklist` | Fundo branco, checkmarks circulares, lista de itens |
| 7 | `citacao` | Fundo bege, textura linho, aspas gigantes, quote em itálico |
| 8 | `cta` | Fundo navy, 3 arcos concêntricos, chamada para ação |

---

## Customização de cores

As cores padrão estão definidas no início do `generate_slides.py`:

```python
NAVY    = "#060F1E"   # fundo escuro principal
TEAL    = "#267788"   # cor de destaque (labels, acentos)
DOURADO = "#B08D57"   # cor dourada (números, headlines accent)
BEIGE   = "#D8CBB5"   # fundo slide de citação
```

Para alterar, edite diretamente essas constantes no script.

---

## Exemplo de output

O script gera arquivos como:
```
output/
  slide_01_capa.png
  slide_02_corpo.png
  slide_03_cards.png
  slide_04_hero_num.png
  slide_05_corpo_claro.png
  slide_06_checklist.png
  slide_07_citacao.png
  slide_08_cta.png
```

Cada arquivo é um PNG 1080×1350px pronto para publicação no Instagram.

---

## Estrutura do projeto

```
instagram-carousel-claude/
├── generate_slides.py     # script principal
├── config.json            # configurações de marca e fontes
├── slides_content.json    # conteúdo dos slides
├── requirements.txt
├── install.sh / install.bat
├── run.sh / run.bat
├── fonts/                 # coloque suas fontes TTF aqui
├── fotos/                 # coloque sua foto de capa aqui
└── output/                # slides gerados (ignorado pelo git)
```

---

Criado por Felipe Luis Salgueiro — [@felipeluissalgueiro](https://www.instagram.com/felipeluissalgueiro)
