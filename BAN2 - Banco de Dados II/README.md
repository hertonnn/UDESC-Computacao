<div align="center">

# 🗄️ Banco de Dados II (BAN2) - UDESC

![img_ban2](../utils/img/img_ban2.png)

[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Laravel](https://img.shields.io/badge/Laravel-FF2D20?style=for-the-badge&logo=laravel&logoColor=white)](https://laravel.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

Continuação de Banco de Dados I, com foco em programação no SGBD, transações, desempenho e bancos NoSQL. Repositório com slides, exercícios, provas e trabalhos de três semestres da disciplina de Banco de Dados II (BCC/UDESC).

[O que é BAN2?](#-o-que-é-banco-de-dados-ii) •
[Roadmap](#-roadmap-da-disciplina) •
[Estrutura](#-estrutura-do-repositório) •
[Exercícios](#-exercícios) •
[Trabalho](#-trabalho-locadora-de-veículos) •
[Provas](#-provas) •
[Sobre o Professor](#-sobre-o-professor)

</div>

---

## 🚀 O que é Banco de Dados II?

Enquanto [**BAN1**](../BAN1%20-%20Banco%20de%20Dados%20I/README.md) ensina a **modelar e consultar** dados, **BAN2** mostra o que acontece **dentro do SGBD** e como tirar mais proveito dele:

| Pergunta | Assunto |
| :--- | :--- |
| Como colocar regras de negócio no banco? | Visões, funções e gatilhos |
| Como controlar quem acessa o quê? | Usuários, grupos e privilégios |
| O que acontece se o sistema cair no meio de uma operação? | Transações e recuperação |
| E se dois usuários alterarem o mesmo dado? | Controle de concorrência |
| Por que a consulta está lenta? | Índices, planos de acesso e otimização |
| E quando o modelo relacional não é o ideal? | Objeto-relacional e NoSQL |

---

## 📌 Roadmap da Disciplina

Conteúdos na ordem do Moodle (2026/2), com links para os slides de 2024/1:

- [x] **Projeto de banco de dados** — [Projeto](./BAN2%20Semestre%202024-1/Slides/Slide%201-%20Projeto%20de%20Banco%20de%20dados.pdf) · [Modelo ER](./BAN2%20Semestre%202024-1/Slides/Slide%202-%20Modelo%20Entidade%20Relacionamento.pdf) · [ER para relacional](./BAN2%20Semestre%202024-1/Slides/Slide%203-%20Mapeamento%20de%20ER%20para%20Relacional.pdf)
- [x] **SQL** — [DDL](./BAN2%20Semestre%202024-1/Slides/Slide%204-%20Linguagem%20SQL-DDL.pdf) · [DML](./BAN2%20Semestre%202024-1/Slides/Slide%205-%20Linguagem%20SQL-DML.pdf) · [DML 2](./BAN2%20Semestre%202024-1/Slides/Slide%206-%20Linguagem%20SQL-DML2.pdf)
- [x] **Visões** — [Especificação de visões](./BAN2%20Semestre%202024-1/Slides/Slide%207-%20Especificacao_de_Visoes.pdf)
- [x] **Usuários e privilégios**
- [x] **Funções** — [Funções em PostgreSQL](./BAN2%20Semestre%202024-1/Slides/Slide%208-%20Fun%C3%A7%C3%B5es%20em%20PostgreSQL.pdf) · [Especificação](./BAN2%20Semestre%202024-1/Slides/Slide%2010-%20Especificacao_de_Funcoes.pdf)
- [x] **Gatilhos** — [Gatilhos em PostgreSQL](./BAN2%20Semestre%202024-1/Slides/Slide%2012-%20Gatilhos%20em%20PostgreSQL.pdf) · [Especificação](./BAN2%20Semestre%202024-1/Slides/Slide%2013-%20Especificacao_de_Gatilhos.pdf)
- [x] **IA generativa e RAG** *(representações vetoriais e busca por similaridade)*
- [x] **Transações** — [Videoaula](./BAN2%20Semestre%202024-1/Slides/Slide%2014%20Transa%C3%A7%C3%B5es-Videoaula.pdf)
- [x] **Recuperação** — [Parte 1](./BAN2%20Semestre%202024-1/Slides/Slide%2015a%20-Recuperacao.pdf) · [Parte 2](./BAN2%20Semestre%202024-1/Slides/Slide%2015b%20-Recuperacao.pdf) · [Parte 3](./BAN2%20Semestre%202024-1/Slides/Slide%2015c%20-Recuperacao.pdf)
- [x] **Controle de concorrência** — [Parte 1](./BAN2%20Semestre%202024-1/Slides/Slide%2016a-%20Concorrencia-old.pdf) · [Parte 2](./BAN2%20Semestre%202024-1/Slides/Slide%2016b-%20Concorrencia-old.pdf) · [Parte 3](./BAN2%20Semestre%202024-1/Slides/Slide%2016c-%20Concorrencia-old.pdf)
- [x] **Indexação** — [Estruturas](./BAN2%20Semestre%202024-1/Slides/Slide%2017a-%20Indexa%C3%A7%C3%A3o%20de%20Banco%20de%20dados%20.pdf) · [Índices no PostgreSQL](./BAN2%20Semestre%202024-1/Slides/Slide%2017b-%20Indices%20no%20Postgres.pdf)
- [x] **Otimização de consultas** — [18a](./BAN2%20Semestre%202024-1/Slides/Slide%2018a-%20OtimizacaoConsultas.pdf) · [18b](./BAN2%20Semestre%202024-1/Slides/Slide%2018b-%20OtimizacaoConsultas.pdf) · [19](./BAN2%20Semestre%202024-1/Slides/Slide%2019-%20OtimizacaoConsultas.pdf) · [20](./BAN2%20Semestre%202024-1/Slides/Slide%2020-%20OtimizacaoConsultas.pdf) · [21](./BAN2%20Semestre%202024-1/Slides/Slide%2021-%20OtimizacaoConsultas.pdf)
- [x] **Conexão com aplicações** *(JDBC e mapeamento relacional para objeto em Java e Python)*
- [x] **Banco objeto-relacional**
- [x] **Problemas de otimização** *(Caixeiro Viajante)*
- [x] **NoSQL** — MongoDB: [Aula](./BAN2%20Semestre%202024-1/Slides/Slide%2022-%20Aula%20Mongodb.pdf) · [Complemento](./BAN2%20Semestre%202024-1/Slides/Slide%2023-%20Mongo%20DB.pdf) · [Apresentação](./BAN2%20Semestre%202024-1/Slides/Slide%2024-%20Apresenta%C3%A7%C3%A3o%20MongoDB-v2.pdf). O Moodle também traz Neo4j (grafo), Redis (chave-valor) e Cassandra (colunar).

---

## 📂 Estrutura do Repositório

| Diretório | Conteúdo |
| :--- | :--- |
| [`BAN2 Semestre 2026-2/`](./BAN2%20Semestre%202026-2) | Exercícios e o trabalho da locadora de veículos. |
| [`BAN2 Semestre 2025-2/`](./BAN2%20Semestre%202025-2) | Exercícios, provas de 2025/1 e 2025/2 e parte do Trabalho 1. |
| [`BAN2 Semestre 2024-1/`](./BAN2%20Semestre%202024-1) | Slides, exercícios, resumos, provas e o trabalho da biblioteca. |

---

## 📝 Exercícios

A numeração segue a do Moodle.

| Nº | Tema | 2026/2 | 2025/2 | 2024/1 |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Modelagem ER e mapeamento relacional | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%201) | [📁](./BAN2%20Semestre%202025-2/EX1) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%201) |
| 3 | Criação de esquema (DDL) | — | [📁](./BAN2%20Semestre%202025-2/EX3) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%203) |
| 4 | Consultas em SQL | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicios%204) | [📁](./BAN2%20Semestre%202025-2/EX4) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%204) |
| 5 | Consultas em SQL | — | [📁](./BAN2%20Semestre%202025-2/EX5) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%205) |
| 6 | Visões | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicios%206) | [📁](./BAN2%20Semestre%202025-2/EX6) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%206) |
| 7 | Funções | [📁](./BAN2%20Semestre%202026-2/Exercicios/Execicios%207) | [📁](./BAN2%20Semestre%202025-2/EX7) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exercicio%207) |
| 8 | Gatilhos | — | [📁](./BAN2%20Semestre%202025-2/EX8) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%208) |
| 9 | Transações | — | [📁](./BAN2%20Semestre%202025-2/EX9) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%209) |
| 10 | Recuperação de falhas | — | — | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%2010) |
| 11 | Controle de concorrência | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%2011) | [📁](./BAN2%20Semestre%202025-2/EX11) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%2011) |
| 12 | Índices | — | [📁](./BAN2%20Semestre%202025-2/EX12) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%2012) |
| 13 | Otimização de consultas | — | [📁](./BAN2%20Semestre%202025-2/EX13) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exerc%C3%ADcio%2013) |
| 14 | Consultas em MongoDB | — | [📁](./BAN2%20Semestre%202025-2/EX14) | [📁](./BAN2%20Semestre%202024-1/Exercicios/Exer%C3%ADcio%2014) |
| 15 | Esquema objeto-relacional | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%2015) | — | — |
| 17 | Otimização do Caixeiro Viajante | [📁](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%2017) | — | — |

### Destaque: Caixeiro Viajante (Exercício 17)

Solução inicial pelo **vizinho mais próximo**, refinada com **2-opt**. Detalhes na [resolução](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%2017/Exercicio%2017%20-%20Otimiza%C3%A7%C3%A3o%20do%20Caixeiro.md) e no [código](./BAN2%20Semestre%202026-2/Exercicios/Exercicio%2017/main.py).

| Instância | Custo inicial | Custo otimizado | Redução |
| :--- | ---: | ---: | ---: |
| `a280.tsp` | 3148,11 | 2827,18 | 10,2% |
| `berlin52.tsp` | 8980,91 | 7990,15 | 11,0% |
| `bier127.tsp` | 135751,77 | 126508,11 | 6,8% |

---

## 🚗 Trabalho: Locadora de Veículos

*Herton Silveira e Victor Perim (2026/2)*

Sistema de locação de veículos construído em etapas, do modelo conceitual (imagem no topo) à aplicação web. As principais regras de negócio ficam no próprio PostgreSQL.

| Etapa | Entrega |
| :--- | :--- |
| **1. Projeto conceitual** | [Documento](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/Modelo_Conceitual_Locacao_Veiculos_Victor_Perim_Herton_Silveira-1.pdf) |
| **2. Mapeamento e DDL** | [Esquema SQL](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/parte2_Locadora_Veiculo_Victor_Herton/Trabalho/locadora.sql) · [Mapeamento](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/parte2_Locadora_Veiculo_Victor_Herton/Trabalho/Mapeamento%20Conceitual.jpg) |
| **3. Funções e gatilhos** | [Script PL/pgSQL](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/funcoes_gatilhos_locadora_Herton_Victor%281%29.sql) |
| **4. Sistema** | [Versão Laravel](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/sistema_laravel/README.md) *(principal)* · [Versão em PHP puro](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/sistema/README.md) |

**O que os seis gatilhos controlam:**
* disponibilidade do veículo na hora de locar;
* valor da locação, recalculado quando mudam a locação, os adicionais ou as multas;
* quilometragem do veículo;
* quantidade de veículos por frota.

▶️ Para executar, siga o [`COMO_RODAR.txt`](./BAN2%20Semestre%202026-2/trabalho%20de%20ban/trabalho%20de%20ban/COMO_RODAR.txt).

**Trabalhos de outros semestres:** [Biblioteca em Python (2024/1)](./BAN2%20Semestre%202024-1/Trabalho%201), com uma [versão em MongoDB](./BAN2%20Semestre%202024-1/trab-mongo.zip), e [Trabalho 1 de 2025/2](./BAN2%20Semestre%202025-2/TRABALHO1).

---

## 📄 Provas

| Prova | Assuntos em 2026/2 | Provas anteriores |
| :--- | :--- | :--- |
| **Prova 1** | Visões, usuários e privilégios, consultas SQL e funções | [2025/2](./BAN2%20Semestre%202025-2/PROVAS/P1/BAN-II-Prova_1-2025-2.pdf) · [2025/1](./BAN2%20Semestre%202025-2/PROVAS/P1/BAN-II-Prova_1-2025-1.pdf) · [Resolução 2024/1](./BAN2%20Semestre%202024-1/Provas/Material-%20Prova%201/Resolu%C3%A7%C3%A3o%20-%20Prova%201.sql) |
| **Prova 2** | Conteúdo da Prova 1, gatilhos, recuperação, concorrência, otimização de consultas e MongoDB | [2025/2](./BAN2%20Semestre%202025-2/PROVAS/P2/BAN-II-Prova_2-2025-2.pdf) · [2025/1](./BAN2%20Semestre%202025-2/PROVAS/P2/BAN-II-Prova_2-2025-1.pdf) · [2024/1](./BAN2%20Semestre%202024-1/Provas/Material-%20Prova%202/Prova/Prova%202.pdf) |

📒 **Resumos:** [Prova 1](./BAN2%20Semestre%202024-1/Provas/Material-%20Prova%201/Resumo.pdf) · [Recuperação](./BAN2%20Semestre%202024-1/Provas/Material-%20Prova%202/Resumo%20-%20Recupera%C3%A7%C3%A3o.pdf) · [MongoDB](./BAN2%20Semestre%202024-1/Provas/Material-%20Prova%202/Resumo%20-%20MongoDB.pdf)

---

## 🔗 Links Úteis

* 🐘 [**Documentação do PostgreSQL**](https://www.postgresql.org/docs/)
* 🍃 [**Consultas em MongoDB**](https://www.mongodb.com/docs/v3.2/tutorial/query-documents/) e [**Aggregation Pipeline**](https://www.mongodb.com/pt-br/docs/manual/core/aggregation-pipeline/)
* 🐍 [**MongoDB com Python (W3Schools)**](https://www.w3schools.com/python/python_mongodb_getstarted.asp)
* 🕸️ [**Neo4j Sandbox**](https://neo4j.com/sandbox/)
* 🧭 [**Problema do Caixeiro Viajante (UFPR)**](https://docs.ufpr.br/~volmir/PO_II/A_7_TSP.pdf)

---

## 🎓 Sobre o Professor

👤 **Prof. Dr. Fabiano Baldo**

🏛️ **Departamento:** Ciência da Computação (DCC/CCT) – UDESC Joinville

---

<div align="center">
  <i>"Uma boa consulta diz o que quer; um bom SGBD descobre como buscar."</i> 🗄️✨
</div>

## Trabalhos Acadêmicos Relacionados (UDESC)

Abaixo está um trabalho acadêmico desenvolvido na UDESC que se relaciona com o conteúdo desta disciplina:

- **Uso de bancos de dados NOSQL como solução híbrida para armazenar informações cicloviárias**
  - *Autor(es)/Ano:* Leandro Gava Destro (Orientador: Fabiano Baldo) / 2013
  - *Link:* [https://repositorio.udesc.br/handle/UDESC/13101](https://repositorio.udesc.br/handle/UDESC/13101)
