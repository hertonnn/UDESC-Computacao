<?php

namespace Tests\Feature;

use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class LocadoraTest extends TestCase
{
    protected function setUp(): void
    {
        parent::setUp();
        DB::beginTransaction();
    }

    protected function tearDown(): void
    {
        if (DB::transactionLevel() > 0) DB::rollBack();
        parent::tearDown();
    }

    public function test_paginas_principais_carregam_dados_do_postgresql(): void
    {
        $this->get('/')->assertOk()->assertSee('Bem-vindo ao painel')->assertSee('Locações recentes');
        $this->get('/clientes')->assertOk()->assertSee('Clientes');
        $this->get('/cadastros/veiculos')->assertOk()->assertSee('Veículos');
        $this->get('/locacoes')->assertOk()->assertSee('Locações');
        $this->get('/cadastros/frotas')->assertOk()->assertSee('Frotas');
        $this->get('/multas')->assertOk()->assertSee('Multas');
    }

    public function test_cadastro_locacao_gatilhos_e_devolucao_por_rotas_laravel(): void
    {
        $sufixo = strtoupper(bin2hex(random_bytes(3)));
        $cliente = $this->idDaResposta($this->post('/clientes', [
            'tipo'=>'fisica','nome'=>'Teste Laravel '.$sufixo,'endereco'=>'Rua A, 1',
            'email'=>'laravel'.$sufixo.'@example.com','telefone'=>'11999999999',
            'cpf'=>'CPF'.$sufixo,'rg'=>'RG'.$sufixo,'cnh'=>'CNH'.$sufixo,
            'data_nascimento'=>'1990-01-01',
        ]));
        $this->assertDatabaseHas('cliente',['id_cliente'=>$cliente]);
        $this->assertDatabaseHas('fisica',['id_cliente'=>$cliente]);

        $status = $this->idDaResposta($this->post('/cadastros/status',['descricao'=>'Disponível '.$sufixo]));
        $agencia = $this->idDaResposta($this->post('/cadastros/agencias',[
            'cod_agencia'=>'LAR'.$sufixo,'nome_agencia'=>'Agência Teste','cidade'=>'Joinville',
            'endereco'=>'Rua A, 1','telefone_agencia'=>'4733333333',
        ]));
        $frota = $this->idDaResposta($this->post('/cadastros/frotas',['id_agencia'=>$agencia]));
        $veiculo = $this->idDaResposta($this->post('/cadastros/veiculos',[
            'placa'=>'L'.$sufixo,'marca'=>'Teste','nome'=>'Modelo '.$sufixo,'cor'=>'Azul','ano_fabricacao'=>2025,
            'capacidade_passageiros'=>5,'tipo_combustivel'=>'Flex','categoria'=>'Econômico',
            'quilometragem_atual'=>1000,'id_status'=>$status,'id_agencia'=>$agencia,'id_frota'=>$frota,
        ]));
        $this->assertSame(1,(int)DB::table('frota')->where('id_frota',$frota)->value('quantidade_veiculos'));
        $this->assertDatabaseHas('veiculo', ['id_veiculo'=>$veiculo, 'nome'=>'Modelo '.$sufixo]);
        $this->get('/cadastros/veiculos?busca=Modelo%20'.$sufixo)->assertOk()->assertSee('Modelo '.$sufixo);

        $dados = [
            'id_cliente'=>$cliente,'id_veiculo'=>$veiculo,'id_agencia'=>$agencia,
            'data_retirada'=>'2090-02-01','hora_retirada'=>'10:00',
            'data_prevista_devolucao'=>'2090-02-03','hora_prevista_devolucao'=>'10:00',
            'valor_diaria'=>'100.00','quilometragem_retirada'=>1000,
            'franquia_quilometragem'=>500,'local_retirada'=>'Agência Teste',
            'local_devolucao'=>'Agência Teste',
        ];
        $locacao = $this->idDaResposta($this->post('/locacoes',$dados));
        $this->assertSame(200.0,(float)DB::table('locacao')->where('id_locacao',$locacao)->value('valor_total'));

        DB::connection()->getPdo()->exec('SAVEPOINT periodo_ocupado');
        $this->post('/locacoes',$dados)->assertSessionHasErrors('form');
        DB::connection()->getPdo()->exec('ROLLBACK TO SAVEPOINT periodo_ocupado');
        DB::connection()->getPdo()->exec('RELEASE SAVEPOINT periodo_ocupado');
        $this->assertSame(1,(int)DB::table('locacao')->where('id_veiculo',$veiculo)->count());

        $adicional = $this->idDaResposta($this->post('/cadastros/adicionais',[
            'descricao_adicional'=>'GPS '.$sufixo,'valor_diaria'=>'20.00',
        ]));
        $this->post('/locacoes/'.$locacao.'/adicionais',[
            'id_adicional'=>$adicional,'valor_negociado'=>'20.00',
        ])->assertRedirect();
        $this->assertSame(240.0,(float)DB::table('locacao')->where('id_locacao',$locacao)->value('valor_total'));

        $this->post('/locacoes/'.$locacao.'/multas',[
            'descricao_multa'=>'Teste','data_multa'=>'2090-02-03','valor_multa'=>'30.00',
        ])->assertRedirect();
        $this->assertSame(270.0,(float)DB::table('locacao')->where('id_locacao',$locacao)->value('valor_total'));
        $multa = (int)DB::table('multas')->where('id_locacao',$locacao)->value('id_multa');
        $this->delete('/locacoes/'.$locacao.'/multas/'.$multa)->assertRedirect();
        $this->assertSame(240.0,(float)DB::table('locacao')->where('id_locacao',$locacao)->value('valor_total'));

        $this->post('/locacoes/'.$locacao.'/devolucao',[
            'data_devolucao'=>'2090-02-03','hora_devolucao'=>'11:00','quilometragem_devolucao'=>1250,
        ])->assertRedirect();
        $this->assertSame(1250,(int)DB::table('veiculo')->where('id_veiculo',$veiculo)->value('quilometragem_atual'));
        $this->assertSame(360.0,(float)DB::table('locacao')->where('id_locacao',$locacao)->value('valor_total'));
        $this->get('/locacoes/'.$locacao)->assertOk()->assertSee('R$ 360,00');
    }

    private function idDaResposta($resposta): int
    {
        $resposta->assertRedirect()->assertSessionHasNoErrors();
        $url = $resposta->headers->get('Location');
        $this->assertMatchesRegularExpression('~/\d+$~',$url);
        return (int)basename($url);
    }
}
