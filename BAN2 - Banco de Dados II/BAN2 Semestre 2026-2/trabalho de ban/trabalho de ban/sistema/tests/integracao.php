<?php
declare(strict_types=1);
require dirname(__DIR__) . '/bootstrap.php';

use App\Database;
use App\Repositorio;
use App\Servico;

function verificar(bool $condicao, string $descricao): void {
    if (!$condicao) throw new RuntimeException('FALHOU: ' . $descricao);
    echo "OK: $descricao\n";
}

$db = Database::connect();
$repo = new Repositorio($db);
$servico = new Servico($repo);
$sufixo = strtoupper(bin2hex(random_bytes(3)));
$db->beginTransaction();
try {
    $cliente = $servico->salvarCliente([
        'tipo'=>'fisica','nome'=>'Teste BAN2 '.$sufixo,'endereco'=>'Rua de Teste, 1',
        'email'=>'teste'.$sufixo.'@example.com','telefone'=>'11999999999',
        'cpf'=>'123'.$sufixo,'rg'=>'RG'.$sufixo,'cnh'=>'CNH'.$sufixo,'data_nascimento'=>'1990-01-01',
    ], null);
    verificar($repo->cliente($cliente)['nome'] === 'Teste BAN2 '.$sufixo, 'cliente cadastrado e consultado');
    $juridica = $servico->salvarCliente([
        'tipo'=>'juridica','nome'=>'Empresa Teste '.$sufixo,'endereco'=>'Av. de Teste, 2',
        'email'=>'empresa'.$sufixo.'@example.com','telefone'=>'1133334444',
        'cnpj'=>'CNPJ'.$sufixo,'razao_social'=>'Empresa Teste Ltda',
        'inscricao_estadual'=>'IE'.$sufixo,
    ], null);
    verificar($repo->cliente($juridica)['tipo'] === 'juridica', 'pessoa jurídica cadastrada nas duas tabelas');

    $agencia = $servico->salvarCadastro('agencias',[
        'cod_agencia'=>'TEST'.$sufixo,'nome_agencia'=>'Agência Teste','cidade'=>'São Paulo',
        'endereco'=>'Rua de Teste, 1','telefone_agencia'=>'1133333333',
    ],null);
    $status = $servico->salvarCadastro('status',['descricao'=>'Disponível '.$sufixo],null);
    $frota1 = $servico->salvarCadastro('frotas',['id_agencia'=>$agencia],null);
    $frota2 = $servico->salvarCadastro('frotas',['id_agencia'=>$agencia],null);
    $veiculoDados = [
        'placa'=>'T'.$sufixo,'marca'=>'Teste','nome'=>'Modelo teste','cor'=>'Prata','ano_fabricacao'=>date('Y'),
        'capacidade_passageiros'=>5,'tipo_combustivel'=>'Flex','categoria'=>'Econômico',
        'quilometragem_atual'=>1000,'id_status'=>$status,'id_agencia'=>$agencia,'id_frota'=>$frota1,
    ];
    $veiculo = $servico->salvarCadastro('veiculos',$veiculoDados,null);
    verificar($repo->encontrar('veiculos',$veiculo)['placa'] === 'T'.$sufixo, 'veículo cadastrado e consultado');
    verificar($repo->veiculoDetalhe($veiculo)['nome_agencia'] === 'Agência Teste', 'detalhe do veículo mostra agência e status');
    verificar($repo->listarVeiculos('T'.$sufixo)['total'] === 1, 'filtro de veículos consulta a listagem real');
    verificar((int)$repo->encontrar('frotas',$frota1)['quantidade_veiculos'] === 1, 'gatilho incrementou a frota');

    $locacaoDados = [
        'id_cliente'=>$cliente,'id_veiculo'=>$veiculo,'id_agencia'=>$agencia,
        'data_retirada'=>'2090-01-01','hora_retirada'=>'10:00',
        'data_prevista_devolucao'=>'2090-01-03','hora_prevista_devolucao'=>'10:00',
        'valor_diaria'=>'100.00','quilometragem_retirada'=>1000,
        'franquia_quilometragem'=>500,'local_retirada'=>'Agência Teste',
        'local_devolucao'=>'Agência Teste',
    ];
    $locacao = $servico->criarLocacao($locacaoDados);
    verificar((float)$repo->locacao($locacao)['valor_total'] === 200.0, 'locação criada e valor calculado no banco');
    verificar($repo->locacoes(['busca'=>'Teste BAN2 '.$sufixo])['total'] === 1, 'pesquisa de locações por cliente');
    verificar($repo->dashboard()['locacoes'] >= 1, 'dashboard consulta contagem real');

    $db->exec('SAVEPOINT conflito');
    $bloqueou = false;
    try { $servico->criarLocacao($locacaoDados); } catch (Throwable $e) { $bloqueou = true; $db->exec('ROLLBACK TO SAVEPOINT conflito'); }
    verificar($bloqueou, 'gatilho bloqueou período sobreposto');
    $db->exec('RELEASE SAVEPOINT conflito');

    $adicional = $servico->salvarCadastro('adicionais',['descricao_adicional'=>'GPS '.$sufixo,'valor_diaria'=>'20.00'],null);
    $servico->adicionarAdicional($locacao,['id_adicional'=>$adicional,'valor_negociado'=>'20.00']);
    verificar((float)$repo->locacao($locacao)['valor_total'] === 240.0, 'adicional recalculou o total');
    $servico->adicionarMulta($locacao,['descricao_multa'=>'Teste','data_multa'=>'2090-01-03','valor_multa'=>'30.00']);
    verificar((float)$repo->locacao($locacao)['valor_total'] === 270.0, 'multa recalculou o total');
    $multa = (int)$repo->multasLocacao($locacao)[0]['id_multa'];
    $servico->removerMulta($locacao,$multa);
    verificar((float)$repo->locacao($locacao)['valor_total'] === 240.0, 'exclusão da multa recalculou o total');
    $servico->devolver($locacao,['data_devolucao'=>'2090-01-03','hora_devolucao'=>'11:00','quilometragem_devolucao'=>1220]);
    verificar((int)$repo->encontrar('veiculos',$veiculo)['quilometragem_atual'] === 1220, 'devolução atualizou km pelo gatilho');
    verificar((float)$repo->locacao($locacao)['valor_total'] === 360.0, 'devolução tardia recalculou as diárias');
    $servico->removerAdicional($locacao,$adicional);
    verificar((float)$repo->locacao($locacao)['valor_total'] === 300.0, 'remoção do adicional recalculou o total');

    $veiculoDados['quilometragem_atual']=1220; $veiculoDados['id_frota']=$frota2;
    $servico->salvarCadastro('veiculos',$veiculoDados,$veiculo);
    verificar((int)$repo->encontrar('frotas',$frota1)['quantidade_veiculos'] === 0 && (int)$repo->encontrar('frotas',$frota2)['quantidade_veiculos'] === 1, 'transferência atualizou as duas frotas');
    $recusou = false;
    try { $servico->salvarCadastro('veiculos',array_replace($veiculoDados,['capacidade_passageiros'=>0]),$veiculo); } catch (DomainException $e) { $recusou = true; }
    verificar($recusou, 'dados inválidos recusados pelo serviço');

    echo "Todos os cenários passaram. Rollback dos dados de teste.\n";
} finally {
    if ($db->inTransaction()) $db->rollBack();
}
