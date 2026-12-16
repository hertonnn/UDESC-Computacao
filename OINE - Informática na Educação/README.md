<div align="center">

# 🧑‍🏫 Informática na Educação (OINE) - UDESC

![img_oine](../utils/img/img_oine.png)

[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/pt-BR/docs/Web/HTML)
[![CSS](https://img.shields.io/badge/CSS-1572B6?style=for-the-badge)](https://developer.mozilla.org/pt-BR/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/pt-BR/docs/Web/JavaScript)
[![Moodle](https://img.shields.io/badge/Moodle-F98012?style=for-the-badge&logo=moodle&logoColor=white)](https://moodle.joinville.udesc.br/)

Estudo do uso da computação no ensino e na aprendizagem, das teorias que o sustentam ao desenvolvimento de uma ferramenta educacional. Repositório com as atividades e o projeto final da disciplina optativa de Informática na Educação (OINE001 – BCC/UDESC, 2026/2).

[O que é OINE?](#-o-que-é-informática-na-educação) •
[Roadmap](#-roadmap-da-disciplina) •
[Estrutura](#-estrutura-do-repositório) •
[Atividades](#-atividades) •
[Projeto Final](#-projeto-final-treinador-de-regex) •
[Sobre a Professora](#-sobre-a-professora)

</div>

---

## 🚀 O que é Informática na Educação?

**Informática na Educação** investiga como projetar, usar e avaliar tecnologias que apoiam a aprendizagem. Antes de construir uma ferramenta, é preciso entender **como as pessoas aprendem**. Estas são as teorias estudadas na disciplina:

| Teoria | Ideia central |
| :--- | :--- |
| **Behaviorismo** | Aprendizagem como resposta a estímulos e reforços |
| **Cognitivismo** | Foco nos processos mentais e na aprendizagem significativa |
| **Construtivismo** | O aluno constrói o conhecimento a partir do que já sabe |
| **Interacionismo** | O conhecimento surge da interação com o meio e com os outros |
| **Conectivismo** | Aprender é formar conexões em uma rede de nós |

---

## 📌 Roadmap da Disciplina

Etapas do semestre (2026/2):

- [x] **Introdução à Informática na Educação** *(visão geral e Capítulo 13 do livro Computação e Sociedade)*
- [x] **Análise crítica de artigo científico** *(em dupla, com quatro versões parciais e uma final)*
- [x] **Seminários sobre Informática na Educação** *(texto, slides e perguntas para a turma)*
- [x] **Projeto final** *(nove entregas semanais, do tema à versão final)*

---

## 📂 Estrutura do Repositório

| Arquivo ou diretório | Descrição |
| :--- | :--- |
| [`Teoria da aprendizagem.pdf`](./Teoria%20da%20aprendizagem.pdf) | Respostas do questionário sobre teorias da aprendizagem e recursos educacionais abertos. |
| [`Trabalho Final/`](./Trabalho%20Final) | Documento do projeto final (entrega da 4ª semana). |
| [`Trabalho Final/treinador-regex/`](./Trabalho%20Final/treinador-regex) | Código-fonte do Treinador de Regex. |

---

## 📝 Atividades

### 📖 Teorias da Aprendizagem
[**Questionário respondido**](./Teoria%20da%20aprendizagem.pdf) sobre teorias da aprendizagem e metodologias ativas. Inclui uma busca por objetos de aprendizagem em repositórios abertos, com os metadados de cada um. Dois exemplos do MECRED:
* [Pantanal Quest](https://mecred.mec.gov.br/recurso/368632) — jogo sobre o bioma Pantanal e pensamento computacional.
* [Brincando com Substantivos](https://mecred.mec.gov.br/recurso/34339) — jogo virtual sobre substantivos.

### 🔎 Análise crítica e seminário
A análise de artigo e o seminário foram atividades do Moodle e não estão neste repositório.

---

## 🎯 Projeto Final: Treinador de Regex

*Guilherme Piacentini da Silva e Herton da Silveira e Silva*

Ferramenta web para praticar **expressões regulares**. Cada desafio traz exemplos que devem ser **aceitos** e outros que devem ser **rejeitados**. O aluno escreve uma expressão e recebe na hora o resultado de cada exemplo.

* 🧩 **10 desafios** em ordem crescente de dificuldade, de *Texto literal* a *Linguagem formal*.
* 💡 Uma dica por desafio e progresso salvo no navegador.
* ⚙️ Roda inteiramente no navegador e usa o motor de regex do JavaScript.
* ➕ Desafios em um [arquivo JSON](./Trabalho%20Final/treinador-regex/desafios.json), fácil de ampliar.

📄 [**Documento do projeto**](./Trabalho%20Final/Entrega4_RegexGuipHerton%20%281%29.pdf) · 💻 [**Instruções do código**](./Trabalho%20Final/treinador-regex/README.md)

### Como executar

```bash
cd "Trabalho Final/treinador-regex"
python -m http.server 8000
```

Depois acesse `http://localhost:8000`.

### Comparação com outras ferramentas

| Ferramenta | Tipo | Dificuldade progressiva | Em português | Aceitar/rejeitar |
| :--- | :--- | :---: | :---: | :---: |
| **Treinador de Regex** | Prática por desafios | ✅ | ✅ | ✅ |
| [Regex101](https://regex101.com/) | Testador e depurador | — | — | — |
| [RegExr](https://regexr.com/) | Testador com referência | — | — | — |
| [RegexOne](https://regexone.com/) | Tutorial guiado | ✅ | — | — |
| [RegexLearn](https://regexlearn.com/) | Tutorial e *playground* | ✅ | ✅ | — |
| [Regex Crossword](https://regexcrossword.com/) | Jogo de palavras cruzadas | ✅ | — | — |
| [JFLAP](https://www.jflap.org/) | Software acadêmico de autômatos | — | — | Parcial |

*Fonte: levantamento feito no documento do projeto.*

### Trabalhos correlatos
* **Automata Tutor v3** (D'Antoni et al., 2020) — correção automática e *feedback* em exercícios de linguagens formais.
* **EduLing** (Dognini e Raabe, 2003) — software educacional para linguagens regulares.

---

## 📚 Materiais e Links Úteis

* 📘 **Livro Computação e Sociedade, vol. 2** — o Capítulo 13 é a base da primeira atividade.
* 🎲 [**MECRED**](https://mecred.mec.gov.br/) — recursos educacionais digitais do MEC.
* 📚 [**SBC OpenLib (SOL)**](https://sol.sbc.org.br/) — artigos da Sociedade Brasileira de Computação.
* 🔗 Disciplina relacionada: [**OEAD – Educação a Distância**](../OEAD%20-%20Educa%C3%A7%C3%A3o%20a%20Dist%C3%A2ncia/README.md).

---

## 🎓 Sobre a Professora

👤 **Profª. Luciana Guedes**

🏛️ **Instituição:** UDESC – Centro de Ciências Tecnológicas (CCT), Joinville  
📧 **Contato:** luciana.guedes@udesc.br

---

<div align="center">
  <i>"Uma boa ferramenta educacional começa pela pergunta: como o aluno aprende isso?"</i> 🎓✨
</div>

## Trabalhos Acadêmicos Relacionados (UDESC)

Abaixo está um trabalho acadêmico desenvolvido na UDESC que se relaciona com o conteúdo desta disciplina:

- **Avaliação da colaboratividade de ambientes e-learning**
  - *Autor(es)/Ano:* Joel Marek (Orientadora: Avanilde Kemczinski) / 2007
  - *Link:* [https://repositorio.udesc.br/handle/UDESC/18419](https://repositorio.udesc.br/handle/UDESC/18419)
