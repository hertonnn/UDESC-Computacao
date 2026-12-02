<?php
declare(strict_types=1);
require dirname(__DIR__) . '/bootstrap.php';

use App\Database;
use App\Repositorio;
use App\Servico;
use App\Controlador;

session_start();
if (!isset($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(32));
try {
    $repo = new Repositorio(Database::connect());
    (new Controlador($repo, new Servico($repo)))->executar();
} catch (Throwable $e) {
    http_response_code(503);
    echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Locadora BAN2</title><style>body{font:16px system-ui;background:#f3f6fa;color:#183149;max-width:640px;margin:10vh auto;padding:2rem}a{color:#174f8a}</style><h1>Banco de dados indisponível</h1><p>Confira a conexão PostgreSQL e as configurações do arquivo <code>.env</code>.</p><a href="/">Tentar novamente</a></html>';
    if (getenv('APP_DEBUG') === 'true') error_log((string)$e);
}
