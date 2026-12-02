<?php
declare(strict_types=1);
require dirname(__DIR__) . '/vendor/autoload.php';
$app = require dirname(__DIR__) . '/bootstrap/app.php';
$app->make(\Illuminate\Contracts\Console\Kernel::class)->bootstrap();

use App\Domain\Repositorio;
use App\Domain\Servico;

// Dados fictícios de demonstração. Execute --dry-run para validar sem gravar.
$dryRun = in_array('--dry-run', $argv, true);
$db = \Illuminate\Support\Facades\DB::connection()->getPdo();
$repo = new Repositorio($db);
$servico = new Servico($repo);
$db->beginTransaction();

try {
    $status = [];
    foreach (['Disponível', 'Alugado', 'Reservado', 'Em manutenção'] as $descricao) {
        $linha = $repo->linha('SELECT id_status FROM Status WHERE descricao=:descricao ORDER BY id_status LIMIT 1', ['descricao'=>$descricao]);
        $status[$descricao] = $linha ? (int)$linha['id_status'] : $servico->salvarCadastro('status', ['descricao'=>$descricao], null);
    }

    $agenciasDados = [
        ['BAN2-SP','Centro São Paulo','São Paulo','Av. Paulista, 1000','(11) 3000-1000'],
        ['BAN2-CPS','Campinas','Campinas','Rua Conceição, 450','(19) 3000-2000'],
        ['BAN2-CWB','Curitiba','Curitiba','Av. Sete de Setembro, 1200','(41) 3000-3000'],
        ['BAN2-FLN','Florianópolis','Florianópolis','Rua Bocaiúva, 800','(48) 3000-4000'],
        ['BAN2-JOI','Joinville','Joinville','Rua XV de Novembro, 350','(47) 3000-5000'],
    ];
    $agencias = []; $frotas = [];
    foreach ($agenciasDados as [$codigo,$nome,$cidade,$endereco,$telefone]) {
        $linha = $repo->linha('SELECT id_agencia FROM Agencia WHERE cod_agencia=:codigo', ['codigo'=>$codigo]);
        $id = $linha ? (int)$linha['id_agencia'] : $servico->salvarCadastro('agencias', [
            'cod_agencia'=>$codigo,'nome_agencia'=>$nome,'cidade'=>$cidade,
            'endereco'=>$endereco,'telefone_agencia'=>$telefone,
        ], null);
        $agencias[] = $id;
        $frota = $repo->linha('SELECT id_frota FROM Frota WHERE id_agencia=:id ORDER BY id_frota LIMIT 1', ['id'=>$id]);
        $frotas[] = $frota ? (int)$frota['id_frota'] : $servico->salvarCadastro('frotas',['id_agencia'=>$id],null);
    }

    $pessoas = [
        ['Ana Beatriz Costa','ana.costa','111.111.111-01','1111111','11111111101','1992-04-12'],
        ['Bruno Ribeiro','bruno.ribeiro','111.111.111-02','1111112','11111111102','1988-07-23'],
        ['Camila Martins','camila.martins','111.111.111-03','1111113','11111111103','1995-01-15'],
        ['Daniel Souza','daniel.souza','111.111.111-04','1111114','11111111104','1985-11-04'],
        ['Elisa Ferreira','elisa.ferreira','111.111.111-05','1111115','11111111105','1990-09-30'],
        ['Felipe Almeida','felipe.almeida','111.111.111-06','1111116','11111111106','1998-02-08'],
        ['Gabriela Lima','gabriela.lima','111.111.111-07','1111117','11111111107','1993-06-19'],
        ['Henrique Oliveira','henrique.oliveira','111.111.111-08','1111118','11111111108','1987-12-02'],
    ];
    $clientes = [];
    foreach ($pessoas as $indice=>[$nome,$email,$cpf,$rg,$cnh,$nascimento]) {
        $email .= '@example.com';
        $linha = $repo->linha('SELECT id_cliente FROM Cliente WHERE email=:email ORDER BY id_cliente LIMIT 1',['email'=>$email]);
        $clientes[] = $linha ? (int)$linha['id_cliente'] : $servico->salvarCliente([
            'tipo'=>'fisica','nome'=>$nome,'endereco'=>'Rua das Flores, '.(100+$indice),
            'email'=>$email,'telefone'=>'(11) 90000-'.str_pad((string)(1000+$indice),4,'0',STR_PAD_LEFT),
            'cpf'=>$cpf,'rg'=>$rg,'cnh'=>$cnh,'data_nascimento'=>$nascimento,
        ],null);
    }
    $empresas = [
        ['Via Norte Turismo','via.norte','22.222.222/0001-01','Via Norte Turismo Ltda','ISENTO'],
        ['Horizonte Eventos','horizonte.eventos','22.222.222/0001-02','Horizonte Eventos Ltda','123456789'],
        ['Rota Sul Logística','rota.sul','22.222.222/0001-03','Rota Sul Logística Ltda','987654321'],
        ['Estrela Produções','estrela.producoes','22.222.222/0001-04','Estrela Produções Ltda','456123789'],
    ];
    foreach ($empresas as $indice=>[$nome,$email,$cnpj,$razao,$inscricao]) {
        $email .= '@example.com';
        $linha = $repo->linha('SELECT id_cliente FROM Cliente WHERE email=:email ORDER BY id_cliente LIMIT 1',['email'=>$email]);
        $clientes[] = $linha ? (int)$linha['id_cliente'] : $servico->salvarCliente([
            'tipo'=>'juridica','nome'=>$nome,'endereco'=>'Av. Comercial, '.(200+$indice),
            'email'=>$email,'telefone'=>'(47) 3000-'.str_pad((string)(2000+$indice),4,'0',STR_PAD_LEFT),
            'cnpj'=>$cnpj,'razao_social'=>$razao,'inscricao_estadual'=>$inscricao,
        ],null);
    }

    $adicionaisDados = [
        ['GPS portátil','22.00'],['Cadeirinha infantil','28.00'],['Condutor adicional','35.00'],
        ['Seguro ampliado','65.00'],['Wi-Fi no veículo','18.00'],['Tag de pedágio','12.00'],
    ];
    $adicionais = [];
    foreach ($adicionaisDados as [$descricao,$valor]) {
        $linha = $repo->linha('SELECT id_adicional FROM Adicional WHERE descricao_adicional=:descricao ORDER BY id_adicional LIMIT 1',['descricao'=>$descricao]);
        $adicionais[] = $linha ? (int)$linha['id_adicional'] : $servico->salvarCadastro('adicionais',['descricao_adicional'=>$descricao,'valor_diaria'=>$valor],null);
    }

    $marcas = ['Fiat','Volkswagen','Chevrolet','Hyundai','Toyota','Renault','Honda','Nissan','Jeep','Peugeot','Citroën','Ford','Fiat','Toyota','Jeep','Volkswagen','Renault','Chevrolet','Honda','Hyundai'];
    $nomes = ['Mobi','Polo','Onix','HB20','Corolla','Duster','City','Versa','Compass','208','C3 Aircross','Fusion','Argo','Yaris','Renegade','T-Cross','Kwid','Tracker','Civic','Creta'];
    $categorias = ['Econômico','Econômico','Econômico','Intermediário','Sedã','SUV','Sedã','Intermediário','SUV','Econômico','SUV','Sedã','Econômico','Sedã','SUV','Intermediário','Econômico','SUV','Sedã','Intermediário'];
    $cores = ['Prata','Branco','Preto','Azul','Cinza'];
    $veiculos = []; $kms = [];
    for ($i=0; $i<20; $i++) {
        $placa = 'LCR2A'.str_pad((string)($i+1),2,'0',STR_PAD_LEFT);
        $km = 12000 + $i * 3150;
        $situacao = $i>=10 && $i<=12 ? 'Alugado' : ($i>=13 && $i<=15 ? 'Reservado' : ($i>=16 && $i<=17 ? 'Em manutenção' : 'Disponível'));
        $dados = [
            'placa'=>$placa,'marca'=>$marcas[$i],'nome'=>$nomes[$i],'cor'=>$cores[$i%5],
            'ano_fabricacao'=>2021+($i%5),'capacidade_passageiros'=>($categorias[$i]==='SUV'?7:5),
            'tipo_combustivel'=>($i%4===0?'Híbrido':'Flex'),'categoria'=>$categorias[$i],
            'quilometragem_atual'=>$km,'id_status'=>$status[$situacao],
            'id_agencia'=>$agencias[intdiv($i,4)],'id_frota'=>$frotas[intdiv($i,4)],
        ];
        $linha = $repo->linha('SELECT id_veiculo FROM Veiculo WHERE placa=:placa',['placa'=>$placa]);
        if ($linha) {
            $repo->executar('UPDATE Veiculo SET nome=:nome WHERE id_veiculo=:id', ['nome'=>$nomes[$i], 'id'=>$linha['id_veiculo']]);
        }
        $veiculos[] = $linha ? (int)$linha['id_veiculo'] : $servico->salvarCadastro('veiculos',$dados,null);
        $kms[] = $km;
    }

    $esportivos = [
        ['IMS2A01', 'Porsche', '911 GT3 R', 'Verde', 2024],
        ['IMS2A02', 'Chevrolet', 'Corvette Z06 GT3.R', 'Amarelo', 2025],
        ['IMS2A03', 'Ferrari', '296 GT3', 'Vermelho', 2025],
        ['IMS2A04', 'Porsche', '963', 'Vermelho', 2024],
        ['IMS2A05', 'BMW', 'M4 GT3', 'Azul', 2025],
        ['IMS2A06', 'Mercedes-AMG', 'GT3', 'Prata', 2024],
        ['IMS2A07', 'Lamborghini', 'Huracán GT3 EVO2', 'Laranja', 2024],
        ['IMS2A08', 'Porsche', '911 GT3 R Rexy', 'Verde', 2025],
        ['IMS2A09', 'Porsche', '911 GT3 R Roxy', 'Rosa', 2025],
    ];
    foreach ($esportivos as $indice => [$placa, $marca, $nome, $cor, $ano]) {
        $linha = $repo->linha('SELECT id_veiculo FROM Veiculo WHERE placa=:placa', ['placa'=>$placa]);
        if ($linha) {
            $repo->executar('UPDATE Veiculo SET nome=:nome WHERE id_veiculo=:id', ['nome'=>$nome, 'id'=>$linha['id_veiculo']]);
            continue;
        }
        $agenciaIndice = $indice % count($agencias);
        $servico->salvarCadastro('veiculos', [
            'placa'=>$placa, 'marca'=>$marca, 'nome'=>$nome, 'cor'=>$cor,
            'ano_fabricacao'=>$ano, 'capacidade_passageiros'=>2,
            'tipo_combustivel'=>'Gasolina', 'categoria'=>'Esportivo',
            'quilometragem_atual'=>1800 + $indice * 430,
            'id_status'=>$status['Disponível'], 'id_agencia'=>$agencias[$agenciaIndice],
            'id_frota'=>$frotas[$agenciaIndice],
        ], null);
    }

    $locacoes = [];
    for ($i=0; $i<16; $i++) {
        if ($i<10) {
            $dia = str_pad((string)($i+1),2,'0',STR_PAD_LEFT);
            $inicio = '2026-09-'.$dia; $prevista = '2026-09-'.str_pad((string)($i+3),2,'0',STR_PAD_LEFT);
            $devolucao = $prevista; $horaDevolucao = $i%3===0?'16:00':'09:00';
        } elseif ($i<13) {
            $inicio='2026-10-30'; $prevista='2026-11-'.str_pad((string)($i-8),2,'0',STR_PAD_LEFT);
            $devolucao=null; $horaDevolucao=null;
        } else {
            $inicio='2026-11-'.str_pad((string)($i-8),2,'0',STR_PAD_LEFT);
            $prevista='2026-11-'.str_pad((string)($i-5),2,'0',STR_PAD_LEFT);
            $devolucao=null; $horaDevolucao=null;
        }
        $veiculo = $veiculos[$i];
        $linha = $repo->linha('SELECT id_locacao FROM Locacao WHERE id_veiculo=:veiculo AND data_retirada=:data AND hora_retirada=:hora ORDER BY id_locacao LIMIT 1',[
            'veiculo'=>$veiculo,'data'=>$inicio,'hora'=>'10:00',
        ]);
        if ($linha) $locacao = (int)$linha['id_locacao'];
        else {
            $locacao = $servico->criarLocacao([
                'id_cliente'=>$clientes[$i%count($clientes)],'id_veiculo'=>$veiculo,
                'id_agencia'=>$agencias[intdiv($i,4)],
                'data_retirada'=>$inicio,'hora_retirada'=>'10:00',
                'data_prevista_devolucao'=>$prevista,'hora_prevista_devolucao'=>'10:00',
                'valor_diaria'=>(string)(145+($i%6)*30),'quilometragem_retirada'=>$kms[$i],
                'franquia_quilometragem'=>500,'local_retirada'=>$agenciasDados[intdiv($i,4)][1],
                'local_devolucao'=>$agenciasDados[intdiv($i,4)][1],
            ]);
            if ($devolucao !== null) $servico->devolver($locacao,[
                'data_devolucao'=>$devolucao,'hora_devolucao'=>$horaDevolucao,
                'quilometragem_devolucao'=>$kms[$i]+180+$i*12,
            ]);
        }
        $locacoes[] = $locacao;
    }

    foreach ($locacoes as $i=>$locacao) {
        $escolhas = [$i%count($adicionais)];
        if ($i%3===0) $escolhas[] = ($i+3)%count($adicionais);
        foreach (array_unique($escolhas) as $indice) {
            $adicional = $adicionais[$indice];
            $existe = $repo->linha('SELECT 1 FROM LocacaoAdicional WHERE id_locacao=:l AND id_adicional=:a',['l'=>$locacao,'a'=>$adicional]);
            if (!$existe) $servico->adicionarAdicional($locacao,[
                'id_adicional'=>$adicional,'valor_negociado'=>$adicionaisDados[$indice][1],
            ]);
        }
    }

    $multasDados = [
        [0,'Devolução fora do horário','2026-09-03','45.00'],
        [2,'Limpeza especial','2026-09-05','80.00'],
        [4,'Tanque de combustível incompleto','2026-09-07','120.00'],
        [6,'Acessório não devolvido','2026-09-09','95.00'],
        [8,'Devolução fora do horário','2026-09-11','45.00'],
    ];
    foreach ($multasDados as [$indice,$descricao,$data,$valor]) {
        $locacao = $locacoes[$indice];
        $existe = $repo->linha('SELECT 1 FROM Multas WHERE id_locacao=:l AND descricao_multa=:descricao AND data_multa=:data',[
            'l'=>$locacao,'descricao'=>$descricao,'data'=>$data,
        ]);
        if (!$existe) $servico->adicionarMulta($locacao,[
            'descricao_multa'=>$descricao,'data_multa'=>$data,'valor_multa'=>$valor,
        ]);
    }

    $servicos = [
        ['Troca de óleo','Óleo e filtro substituídos','180.00'],
        ['Revisão preventiva','Inspeção de freios e fluidos','340.00'],
        ['Alinhamento','Alinhamento e balanceamento','220.00'],
        ['Pneus','Substituição de dois pneus','760.00'],
        ['Elétrica','Verificação do sistema elétrico','290.00'],
        ['Ar-condicionado','Higienização e revisão','310.00'],
        ['Freios','Troca das pastilhas dianteiras','480.00'],
        ['Revisão preventiva','Inspeção geral e filtros','390.00'],
    ];
    for ($i=0; $i<8; $i++) {
        $veiculo = $veiculos[($i+12)%20];
        $data = '2026-10-'.str_pad((string)($i+2),2,'0',STR_PAD_LEFT);
        [$tipo,$descricao,$custo] = $servicos[$i];
        $existe = $repo->linha('SELECT 1 FROM Manutencao WHERE id_veiculo=:v AND data_manutencao=:data AND tipo_manutencao=:tipo',[
            'v'=>$veiculo,'data'=>$data,'tipo'=>$tipo,
        ]);
        if (!$existe) $servico->salvarCadastro('manutencoes',[
            'data_manutencao'=>$data,'tipo_manutencao'=>$tipo,'custo_manutencao'=>$custo,
            'descricao_servicos'=>$descricao,'quilometragem_entrada'=>$kms[($i+12)%20],
            'quilometragem_saida'=>$kms[($i+12)%20], 'id_veiculo'=>$veiculo,
        ],null);
    }

    $tabelas = ['Status','Agencia','Cliente','Fisica','Juridica','Frota','Veiculo','Locacao','Adicional','LocacaoAdicional','Multas','Manutencao'];
    foreach ($tabelas as $tabela) echo $tabela . ': ' . $repo->umValor("SELECT COUNT(*) FROM $tabela") . PHP_EOL;
    if ($dryRun) { $db->rollBack(); echo "Validação concluída; nada foi gravado.\n"; }
    else { $db->commit(); echo "Dados de demonstração gravados com sucesso.\n"; }
} catch (Throwable $e) {
    if ($db->inTransaction()) $db->rollBack();
    fwrite(STDERR, 'Carga cancelada e revertida: ' . Servico::mensagemErro($e) . PHP_EOL);
    exit(1);
}
