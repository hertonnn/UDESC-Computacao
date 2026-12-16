<div align="center">

# 🖼️ Processamento de Imagens (PIM) - UDESC

![img_pim](../utils/img/img_pim.png)

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org/)
[![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)](https://scipy.org/)
[![LaTeX](https://img.shields.io/badge/LaTeX-008080?style=for-the-badge&logo=latex&logoColor=white)](https://www.latex-project.org/)

Estudo dos fundamentos matemáticos, algoritmos e técnicas computacionais para aquisição, representação, filtragem, segmentação e análise de imagens digitais. Repositório dedicado aos slides, listas, exercícios em Python, provas e projetos da disciplina de Processamento de Imagens (6ª fase – BCC/UDESC).

[O que é PIM?](#-o-que-é-processamento-de-imagens) •
[Roadmap](#-roadmap-da-disciplina) •
[Estrutura do Repositório](#-estrutura-do-repositório) •
[Setup e Bibliografia](#-materiais-setup-e-bibliografia) •
[Sobre o Professor](#-sobre-o-professor)

</div>

---

## 🚀 O que é Processamento de Imagens?

**Processamento de Imagens (PIM)** é uma disciplina multidisciplinar que integra conceitos de **Álgebra Linear** (matrizes e sistemas lineares), **Cálculo** (derivadas e transformada discreta de Fourier), **Grafos** e **Inteligência Artificial** para capturar, transformar e extrair informações úteis de imagens digitais.

No contexto das áreas da computação baseada em imagens:

| Área | Fluxo | Foco Principal |
| :--- | :---: | :--- |
| **Computação Gráfica (CGR)** | `Dados → Imagem` | **Síntese** de cenas e imagens a partir de modelos geométricos |
| **Processamento de Imagens (PIM)** | `Imagem → Imagem` | **Tratamento**, realce, filtragem, restauração e transformação |
| **Visão Computacional (VC)** | `Imagem → Dados` | **Análise** e extração de informações geométricas, topológicas ou físicas |

---

## 📌 Roadmap da Disciplina

Conteúdos previstos na ementa e nos slides da disciplina:

- [x] **Apresentação e Contextualização de PIM** *(Aquisição, sensores CCD/CMOS, etapas de um sistema de PI)*
- [x] **Geometria e Formação de Imagens / Digitalização** *(Modelo de Câmera Pinhole, projeção perspectiva, amostragem e quantização)*
- [x] **Manipulação Básica, Cores e Padrão Bayer** *(Acesso a pixels, canais RGB, interpolação Bayer, conversão RGB → Cinza, pseudocor e cross-fading)*
- [x] **Calibração de Câmeras e Matriz de Projeção** *(Algoritmo dos 6 pontos e calibração)*
- [x] **Reconstrução 3D** *(Estereoscopia e geometria epipolar)*
- [ ] **Histogramas e Transformações de Intensidade** *(Ajuste de contraste, equalização e limiarização)*
- [ ] **Limiarização Automática** *(Método manual por histograma, algoritmo Isodata e Otsu)*
- [ ] **Conectividade e Rotulação de Componentes Conexos** *(Vizinhança 4/8 em 2D e 6/18/26 em 3D)*
- [ ] **Filtragem no Domínio Espacial** *(Convolução, filtros passa-baixa/suavização e mediana)*
- [ ] **Operadores Gradiente e Detecção de Bordas** *(Derivadas, Prewitt, Sobel e Canny)*
- [ ] **Domínio Espacial vs. Domínio da Frequência** *(Transformada de Fourier e Transformada de Hough)*
- [ ] **Processamento Morfológico** *(Erosão, dilatação, abertura, fechamento, Top-Hat e granulometria)*
- [ ] **Compressão de Imagens** *(Codificação, redundâncias e compressão com/sem perdas)*
- [ ] **Rastreamento, Classificação e Aplicações** *(Detecção de QR Code, rastreio simples e classificação)*

---

## 📂 Estrutura do Repositório

| Diretório | Descrição |
| :--- | :--- |
| [`Slides/`](./Slides) | Slides completos da disciplina ordenados de `00` a `16` (apresentação, geometria, calibração, reconstrução 3D, histograma, conectividade, filtragem, gradiente, Fourier/Hough, morfologia, granulometria, compressão e rastreio). |
| [`Listas/`](./Listas) | Listas de exercícios teóricas e seus respectivos gabaritos (`Lista 1 v18`, `Lista 1 (2025)` e `Lista 2`). |
| [`Exercicios Python/`](./Exercicios%20Python) | 10 exercícios práticos de implementação em Python (abertura de imagem, escala de cinza, canais RGB, conversão RGB-Cinza, cross-fading, IsoData, limiarização, padrão Bayer, projeção pinhole e pseudocor). |
| [`Tarefas/`](./Tarefas) | Entregas e resoluções desenvolvidas no semestre (`Tarefa - Camera Pinhole`, `Tarefa - Cross Fading imagem fachada` e `QuestaoAdiantada_P1.pdf`). |
| [`Provas e Notas/`](./Provas%20e%20Notas) | Provas anteriores (P1 e P2), soluções detalhadas em Markdown ([`prova1_PIM_solucoes.md`](./Provas%20e%20Notas/prova1_PIM_solucoes.md)) e anotações de estudo ([`Prova 1`](./Provas%20e%20Notas/Anotacoes/Prova-1-Anota%C3%A7%C3%B5es.md) e [`Prova 2`](./Provas%20e%20Notas/Anotacoes/Prova-2-Anota%C3%A7%C3%B5es.md)). |
| [`Trabalhos Anteriores/`](./Trabalhos%20Anteriores) | Enunciados e projetos de referência de semestres anteriores: **Trabalho 1** *(Segmentação de Volume 3D por Conectividade)* e **Trabalho 2** *(Detector de Bordas por Gradiente)*. |
| [`Imagens para Testes/`](./Imagens%20para%20Testes) | Conjunto oficial de imagens e volumes (`lena`, `moedas`, `Lighthouse_bayerBG8`, `volume_TAC`, etc.) utilizados nos exercícios e trabalhos. |
| [`Modelo Relatorio Latex UFABC/`](./Modelo%20Relatorio%20Latex%20UFABC) | Template em LaTeX utilizado como base para a escrita de relatórios técnicos da disciplina. |

---

### 📝 Tarefas e Exercícios Práticos

#### Entregas do Semestre (`Tarefas/`)
* 📷 [**Tarefa - Câmera Pinhole**](./Tarefas/Tarefa%20-%20Camera%20Pinhole): Cálculo de projeção de vértices e área de quadrilátero (`A, D, H, G`), algoritmo da Questão 13 em Python e análise em Markdown.
* 🏠 [**Tarefa - Cross-Fading (Fachada 1937)**](./Tarefas/Tarefa%20-%20Cross%20Fading%20imagem%20fachada): Pseudocódigo e resolução manuscrita para interpolação temporal entre duas fotografias com escala de dias decorridos.
* 📄 [**Questão Adiantada P1**](./Tarefas/QuestaoAdiantada_P1.pdf): Enunciado da questão antecipada da Prova 1.

#### Exercícios em Python (`Exercicios Python/`)
1. [Abertura de Imagem e Acesso a Pixels](./Exercicios%20Python/Exercicio%20-%20Abertura%20de%20Imagem) *(inclui `exercicio1.py` e imagens de teste)*
2. [Ajustando Escala de Cinza](./Exercicios%20Python/Exercicio%20-%20Ajustando%20Escala%20de%20Cinza)
3. [Canais Individuais RGB](./Exercicios%20Python/Exercicio%20-%20Canais%20RGB)
4. [Conversão RGB para Tons de Cinza](./Exercicios%20Python/Exercicio%20-%20Convers%C3%A3o%20RGB-Cinza)
5. [Cross-Fading para Imagens em Tons de Cinza](./Exercicios%20Python/Exercicio%20-%20Crossfading%20para%20imagens%20em%20tons%20de%20cinza)
6. [Limiarização (Thresholding)](./Exercicios%20Python/Exercicio%20-%20Limiariza%C3%A7%C3%A3o)
7. [Algoritmo IsoData](./Exercicios%20Python/Exercicio%20-%20IsoData) *(enunciado + slides teóricos)*
8. [Padrão Bayer](./Exercicios%20Python/Exercicio%20-%20Padr%C3%A3o%20Bayer)
9. [Projeção Pinhole](./Exercicios%20Python/Exercicio%20-%20Proje%C3%A7%C3%A3o)
10. [Pseudocor](./Exercicios%20Python/Exercicio%20-%20PseudoCor)

---

## 🐍 Materiais, Setup e Bibliografia

### ⚙️ Ambiente Python Recomendado

As implementações da disciplina são desenvolvidas em **Python** (localmente ou via **Google Colab**). Para configurar o ambiente local:

```bash
pip install numpy scipy matplotlib pillow opencv-python scikit-image
```

> **⚠️ Regras Importantes de Entrega (Moodle):**
> * Os trabalhos podem ser desenvolvidos em qualquer sistema, mas serão **sempre corrigidos em ambiente Linux (Ubuntu)**.
> * **Não enviar notebooks (`.ipynb`)** — todos os scripts devem ter extensão `.py` e rodar diretamente via terminal no Ubuntu.
> * Compactar o código e as imagens necessárias no mesmo arquivo `.zip`, utilizando apenas **caminhos relativos** (nunca *paths* absolutos da sua máquina).

### 📖 Bibliografia Principal
* **Gonzalez, R. C.; Woods, R. E.** *Digital Image Processing*, 3ª edição, Ed. Pearson, 2010.
* **Pedrini, H.; Schwartz, W. R.** *Análise de Imagens Digitais – Princípios e Algoritmos*, Ed. Thomson, 2008.
* **Solomon, C.; Breckon, T.** *Fundamentos de Processamento Digital de Imagens: uma abordagem prática com exemplos em Matlab* (disponível como e-book pela biblioteca do CCT; implementações adaptadas para Python na disciplina).

### 🔗 Links Úteis
* 🤖 [**Teachable Machine (Google)**](https://teachablemachine.withgoogle.com/train) — Treinamento rápido de modelos de classificação de imagens.
* 📘 [**OpenCV Documentation**](https://docs.opencv.org/)
* 📗 [**Scikit-Image Documentation**](https://scikit-image.org/)
* 📙 [**NumPy Documentation**](https://numpy.org/doc/)
* 📄 [**Modelo de Relatório LaTeX (UFABC)**](./Modelo%20Relatorio%20Latex%20UFABC/README.md)

---

## 🔬 Laboratório e Pesquisa

**LAPIS** — *Laboratório de Processamento de Imagens e Sinais* (UDESC – CCT Joinville).

---

## 👨‍🏫 Sobre o Professor

👤 **Prof. Dr. Gilmário Barbosa dos Santos**

🏛️ **Departamento:** Ciência da Computação (CCT) – UDESC Joinville  
📧 **Contato:** gilmario.santos@udesc.br  
🌐 **Página Institucional:** [joinville.udesc.br/portal/pagina/gilmario](http://www.joinville.udesc.br/portal/pagina/gilmario)

**Formação e Atuação:**
* 🎓 Doutorado em Engenharia Elétrica (UNICAMP, 2012).
* 🔬 Pesquisas voltadas para **Processamento de Imagens**, **Visão Computacional**, **Modelagem 3D / Estereoscopia** e **Inteligência Artificial aplicada à saúde**.

---

<div align="center">
  <i>"Uma imagem vale mais que mil palavras — e alguns milhões de pixels em uma matriz."</i> 🖼️✨
</div>

## Trabalhos Acadêmicos Relacionados (UDESC)

Abaixo estão alguns trabalhos acadêmicos desenvolvidos na UDESC que se relacionam com o conteúdo desta disciplina:

- **Reconhecimento automático de atributo de veículos**
  - *Autor(es)/Ano:* Miriam Butzke (Orientador: Alexandre G. Silva) / 2006
  - *Link:* [https://repositorio.udesc.br/entities/publication/dad33041-d0ab-430d-bf08-330374bc4349](https://repositorio.udesc.br/entities/publication/dad33041-d0ab-430d-bf08-330374bc4349)
