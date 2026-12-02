# Locadora BAN2 — versão PHP anterior

**A versão principal em Laravel, com a interface reformulada, está em `../sistema_laravel`.** Consulte o `../COMO_RODAR.txt` para iniciar a versão atual.

Sistema web administrativo em PHP para o esquema PostgreSQL entregue nas etapas anteriores do trabalho de Banco de Dados II. Os cadastros e as operações de locação usam as tabelas originais. Disponibilidade, quilometragem, quantidade por frota e valores são controlados pelas funções e pelos gatilhos PL/pgSQL já fornecidos.

## Tecnologias e arquitetura

- PHP 8.1+ orientado a objetos, PDO PostgreSQL, HTML, CSS e JavaScript.
- `public/` e `src/Apresentacao.php`: apresentação, formulários, navegação e escape de saída.
- `src/Controlador.php` e `src/Servico.php`: requisições, validações e coordenação das operações.
- `src/Repositorio.php` e `src/Database.php`: consultas parametrizadas, persistência e transações.
- `src/Catalogo.php`: nomes reais das tabelas e campos permitidos.

Esta implementação em PHP não depende de bibliotecas externas e mantém as três camadas requeridas. A versão principal em Laravel está em `../sistema_laravel`. `composer.json` documenta os requisitos desta versão, mas não é necessário instalar pacotes para executá-la.

## Instalação e execução

1. Instale PostgreSQL e PHP 8.1+ com `pdo_pgsql` habilitado.
2. Crie o banco `locadora` no pgAdmin, caso ainda não exista.
3. Execute `parte2_Locadora_Veiculo_Victor_Herton/Trabalho/locadora.sql` no banco `locadora`.
4. Execute `funcoes_gatilhos_locadora_Herton_Victor(1).sql` no mesmo banco. Ele cria os seis gatilhos e recalcula os campos mantidos pelo banco. **Se os gatilhos já estiverem instalados, não é preciso repetir este passo.** Em bancos criados com a versão anterior do esquema, execute antes `php ../sistema_laravel/scripts/atualizar_veiculo_nome.php`.
5. Na pasta `sistema`, copie `.env.example` para `.env` e ajuste `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` e `DB_PASSWORD`. O arquivo `.env` é ignorado pelo Git.
6. Ainda em `sistema`, execute:

   ```powershell
   php -S 127.0.0.1:8000 -t public public/router.php
   ```

7. Abra `http://127.0.0.1:8000` no navegador.

No PowerShell, é possível executar os SQLs pelo `psql` com `-W` para digitar a senha sem deixá-la no histórico:

```powershell
psql -h 127.0.0.1 -U postgres -d locadora -W -v ON_ERROR_STOP=1 -f "parte2_Locadora_Veiculo_Victor_Herton/Trabalho/locadora.sql"
psql -h 127.0.0.1 -U postgres -d locadora -W -v ON_ERROR_STOP=1 -f "funcoes_gatilhos_locadora_Herton_Victor(1).sql"
```

Esses comandos pressupõem execução a partir da pasta principal do trabalho e que `psql` esteja no `PATH`. No Windows, o executável costuma estar em `C:\Program Files\PostgreSQL\18\bin\psql.exe`.

## Dados de demonstração

O banco local foi povoado com dados fictícios para apresentação: 5 agências e frotas, 12 clientes, 29 veículos (nove esportivos), 16 locações, 6 adicionais, 5 multas e 8 manutenções. O script preenche `Veiculo.nome`, usa os serviços da aplicação, preserva os registros existentes e pode ser executado novamente sem duplicar a carga. Os gatilhos calculam os valores das locações e a quantidade por frota.

Na pasta `sistema`:

```powershell
php scripts/povoar_banco.php --dry-run  # valida e faz rollback
php scripts/povoar_banco.php            # grava os dados
```

Execute a carga somente depois de criar o esquema e instalar os gatilhos.

## Primeiro uso

Cadastre ao menos um **Status** e uma **Agência**. Depois cadastre uma **Frota** vinculada à agência, um **Veículo** com essa frota e status, e um **Cliente**. Assim será possível criar uma **Locação**. Os adicionais devem ser cadastrados na área própria antes de serem vinculados à locação. Multas e devolução são registradas no detalhe da locação.

## Funcionalidades

- Dashboard com contagens reais, locações recentes e resumo das frotas.
- Clientes pessoa física/jurídica: cadastro transacional, pesquisa, detalhe e edição.
- Veículos: cadastro, pesquisa por placa/marca/modelo/categoria, detalhe e edição; a frota deve pertencer à agência selecionada.
- Agências, frotas, status, adicionais e manutenções: cadastro, consulta e edição. A frota mostra os veículos associados.
- Locações: cadastro, filtros por cliente/placa/período, detalhe, valores calculados pelo banco e devolução.
- Adicionais e multas por locação: inclusão e remoção; os totais são relidos do banco após cada operação.
- Validação no servidor, SQL parametrizado, token CSRF, escape HTML, transação para clientes e mensagens de erro sem dados internos do banco.

## Testes

Com o banco configurado e os gatilhos instalados, execute na pasta `sistema`:

```powershell
php tests/integracao.php
```

O teste cobre cliente, veículo, locação, conflito de período, devolução, adicional, inclusão e exclusão de multa, transferência de frota e dados inválidos. Ele usa transação e rollback para não deixar registros de teste. O arquivo de testes SQL citado no enunciado não estava presente no material recebido.

## Limitações conhecidas

- Sem autenticação: executar apenas em ambiente local ou rede controlada.
- O gerenciamento de multas ocorre dentro de cada locação; a listagem geral é apenas para consulta.
- O esquema original não impõe por chave estrangeira que a frota pertença à mesma agência do veículo. A aplicação verifica isso ao salvar veículos; atualizações externas ao sistema ainda podem produzir divergências.
- O gatilho original de disponibilidade considera os períodos **previstos** de todas as locações cadastradas, inclusive das já devolvidas. Esta aplicação respeita exatamente essa regra.
