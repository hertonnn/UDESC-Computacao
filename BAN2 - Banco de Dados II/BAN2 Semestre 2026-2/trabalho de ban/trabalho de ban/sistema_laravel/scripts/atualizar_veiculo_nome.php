<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';
$app = require dirname(__DIR__) . '/bootstrap/app.php';
$app->make(\Illuminate\Contracts\Console\Kernel::class)->bootstrap();

$sql = file_get_contents(dirname(__DIR__) . '/database/atualizar_veiculo_nome.sql');
if ($sql === false) {
    throw new RuntimeException('Arquivo SQL de atualização não encontrado.');
}

\Illuminate\Support\Facades\DB::unprepared($sql);
echo "Coluna Veiculo.nome atualizada.\n";
