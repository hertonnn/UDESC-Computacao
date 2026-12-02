# Vértice Locadora · BAN2

Aplicação administrativa em **Laravel 13 + Blade + PostgreSQL** para o esquema original do trabalho de Banco de Dados II. Esta é a versão principal da aplicação. A pasta `sistema` na raiz mantém a implementação PHP anterior como referência.

## Requisitos

- PHP 8.3 ou superior com `pdo_pgsql`, `mbstring`, `openssl` e `xml`.
- Composer 2.
- PostgreSQL com o banco `locadora`.

## Instalação

Na raiz do trabalho, execute no banco `locadora`, nesta ordem, caso ainda não tenha feito isso:

1. `parte2_Locadora_Veiculo_Victor_Herton/Trabalho/locadora.sql`.
2. `funcoes_gatilhos_locadora_Herton_Victor(1).sql`.

Neste computador, o esquema e os seis gatilhos **já estão aplicados** e o banco contém dados fictícios de demonstração. Não rode `php artisan migrate`: o SQL do trabalho é a fonte de verdade, e as migrações padrão do Laravel foram removidas.

Se o banco foi criado com a versão anterior do esquema, execute `php scripts/atualizar_veiculo_nome.php` nesta pasta antes da carga. A atualização adiciona `Veiculo.nome` sem remover dados. Em uma instalação nova, o campo já está em `locadora.sql`.

Na pasta `sistema_laravel`:

```powershell
composer install
Copy-Item .env.example .env
php artisan key:generate
```

Edite `.env` com `DB_CONNECTION=pgsql`, host, porta, nome do banco, usuário e senha. Neste computador, o `.env` local já está configurado e não precisa ser recriado.

Para iniciar:

```powershell
php artisan serve --host=127.0.0.1 --port=8000
```

Abra `http://127.0.0.1:8000`. Os recursos visuais estão em `public/css/app.css` e `public/js/app.js`, sem etapa de compilação frontend.

## Dados de demonstração

O script `scripts/povoar_banco.php` adiciona agências, frotas, status, clientes físicos e jurídicos, veículos, locações, adicionais, multas e manutenções. Ele preenche o modelo dos 20 veículos anteriores e adiciona nove esportivos, incluindo Porsche 911 GT3 R, Corvette Z06 GT3.R e Ferrari 296 GT3. Ele preserva os registros existentes e evita duplicar a carga ao ser executado novamente.

```powershell
php scripts/povoar_banco.php --dry-run
php scripts/povoar_banco.php
```

Use o primeiro comando para validar a carga com rollback.

## Funcionalidades

- Dashboard com totais reais, locações recentes, distribuição dos status dos veículos e frotas por agência.
- Clientes pessoa física e jurídica com cadastro transacional, listagem, pesquisa, detalhe e edição.
- Veículos com marca e modelo separados, além de agências, frotas, status, adicionais e manutenções com cadastro, consulta e edição.
- Locações com filtros por cliente, placa, marca, modelo e período; criação, detalhe e devolução.
- Banner fotográfico em cada página, usando as cinco imagens fornecidas em `img/`. A imagem JXL foi convertida para WebP em `public/images/` para exibição no navegador.
- Adicionais e multas vinculados a cada locação, com inclusão e remoção.
- Valores das locações, quilometragem e contagem de veículos por frota calculados pelos gatilhos originais do PostgreSQL.

## Arquitetura

- **Apresentação:** `resources/views`, `public/css`, `public/js` e rotas em `routes/web.php`.
- **Negócio:** `app/Http/Controllers/AdminController.php` e `app/Domain/Servico.php`.
- **Persistência:** `app/Domain/Repositorio.php` com consultas parametrizadas e transações. `app/Domain/Catalogo.php` registra os nomes reais das tabelas e colunas.

O Laravel fornece sessão, proteção CSRF, roteamento e escape de saída do Blade. Credenciais ficam no `.env`, ignorado pelo Git. Não há autenticação; use o sistema apenas localmente ou em rede controlada.

## Testes

Os testes HTTP do Laravel usam o PostgreSQL real e revertem os registros criados. Execute na pasta `sistema_laravel`:

```powershell
php vendor/bin/phpunit -c phpunit.pgsql.xml --filter LocadoraTest
```

Eles verificam as páginas, cadastros, locação, bloqueio de período sobreposto, recálculo por adicional e multa e atualização da quilometragem na devolução. O arquivo de testes SQL mencionado no enunciado não estava presente no material original.

## Limitações do esquema original

- A disponibilidade usa o período **previsto** de cada locação, inclusive se ela já foi devolvida. Esta regra vem do gatilho fornecido.
- O esquema não exige por chave estrangeira que a frota e o veículo tenham a mesma agência. A aplicação valida essa associação ao salvar pelo formulário.
