<?php
declare(strict_types=1);
namespace App;

use DomainException;

final class Controlador
{
    public function __construct(private Repositorio $repo, private Servico $servico) {}

    public function executar(): void
    {
        $p = (string)($_GET['p'] ?? 'dashboard');
        $acao = (string)($_GET['acao'] ?? 'listar');
        $id = filter_var($_GET['id'] ?? 0, FILTER_VALIDATE_INT) ?: 0;
        if ($_SERVER['REQUEST_METHOD'] === 'POST') {
            $this->post($p, $acao, $id); return;
        }
        $flash = $_SESSION['flash'] ?? null; unset($_SESSION['flash']);
        $old = $_SESSION['old'] ?? []; unset($_SESSION['old']);
        $titulo = match ($p) {
            'dashboard'=>'Visão geral', 'clientes'=>'Clientes', 'locacoes'=>'Locações',
            'multas'=>'Multas', default => Catalogo::ENTIDADES[$p][2] ?? 'Página não encontrada',
        };
        Apresentacao::abrir($titulo, $p, $flash['texto'] ?? null, $flash['erro'] ?? false);
        try {
            if ($p === 'dashboard') $this->dashboard();
            elseif ($p === 'clientes') $this->clientes($acao, $id, $old);
            elseif ($p === 'locacoes') $this->locacoes($acao, $id, $old);
            elseif ($p === 'multas') $this->multas();
            elseif (isset(Catalogo::ENTIDADES[$p])) $this->cadastro($p, $acao, $id, $old);
            else echo '<div class="vazio">Página não encontrada.</div>';
        } catch (\Throwable $e) {
            echo '<div class="alerta erro">' . Apresentacao::e(Servico::mensagemErro($e)) . '</div>';
        }
        Apresentacao::fechar();
    }

    private function post(string $p, string $acao, int $id): void
    {
        $destino = Apresentacao::link($p);
        try {
            if (!hash_equals($_SESSION['csrf'] ?? '', (string)($_POST['_csrf'] ?? ''))) throw new DomainException('Sessão expirada. Atualize a página e tente novamente.');
            if ($p === 'clientes' && $acao === 'salvar') {
                $novo = $this->servico->salvarCliente($_POST, $id ?: null);
                $destino = Apresentacao::link('clientes','detalhe',$novo);
            } elseif ($p === 'locacoes' && $acao === 'salvar') {
                $novo = $this->servico->criarLocacao($_POST);
                $destino = Apresentacao::link('locacoes','detalhe',$novo);
            } elseif ($p === 'locacoes' && $acao === 'devolver') {
                $this->servico->devolver($id, $_POST); $destino = Apresentacao::link('locacoes','detalhe',$id);
            } elseif ($p === 'locacoes' && $acao === 'adicionar_adicional') {
                $this->servico->adicionarAdicional($id, $_POST); $destino = Apresentacao::link('locacoes','detalhe',$id);
            } elseif ($p === 'locacoes' && $acao === 'remover_adicional') {
                $this->servico->removerAdicional($id, (int)($_POST['id_adicional'] ?? 0)); $destino = Apresentacao::link('locacoes','detalhe',$id);
            } elseif ($p === 'locacoes' && $acao === 'adicionar_multa') {
                $this->servico->adicionarMulta($id, $_POST); $destino = Apresentacao::link('locacoes','detalhe',$id);
            } elseif ($p === 'locacoes' && $acao === 'remover_multa') {
                $this->servico->removerMulta($id, (int)($_POST['id_multa'] ?? 0)); $destino = Apresentacao::link('locacoes','detalhe',$id);
            } elseif (isset(Catalogo::ENTIDADES[$p]) && $acao === 'salvar') {
                $novo = $this->servico->salvarCadastro($p, $_POST, $id ?: null);
                $destino = Apresentacao::link($p,'detalhe',$novo);
            } else throw new DomainException('Operação inválida.');
            $_SESSION['flash'] = ['texto'=>'Operação salva com sucesso.', 'erro'=>false];
        } catch (\Throwable $e) {
            $_SESSION['flash'] = ['texto'=>Servico::mensagemErro($e), 'erro'=>true];
            $_SESSION['old'] = array_diff_key($_POST, ['_csrf'=>true]);
            $destino = $id ? Apresentacao::link($p, in_array($acao, ['salvar'], true) ? 'editar' : 'detalhe', $id) : Apresentacao::link($p,'novo');
        }
        header('Location: /' . $destino, true, 303);
    }

    private function dashboard(): void
    {
        $d = $this->repo->dashboard();
        echo '<div class="indicadores">';
        foreach (['veiculos'=>'Veículos','clientes'=>'Clientes','agencias'=>'Agências','locacoes'=>'Locações'] as $chave=>$rotulo) echo '<div class="indicador"><span>' . $rotulo . '</span><strong>' . $d[$chave] . '</strong><small>Registros no PostgreSQL</small></div>';
        echo '</div><div class="duas-colunas"><section class="cartao"><div class="secao-topo"><h2>Locações recentes</h2><a href="' . Apresentacao::link('locacoes') . '">Ver todas →</a></div>' . Apresentacao::tabela($d['recentes'], ['id_locacao'=>'#','nome'=>'Cliente','placa'=>'Placa','veiculo_nome'=>'Modelo','data_retirada'=>'Retirada','valor_total'=>'Total'], 'locacoes') . '</section><section class="cartao"><div class="secao-topo"><h2>Resumo da frota</h2><a href="' . Apresentacao::link('frotas') . '">Ver frotas →</a></div>' . Apresentacao::tabela($d['frotas'], ['id_frota'=>'Frota','nome_agencia'=>'Agência','quantidade_veiculos'=>'Veículos'], 'frotas') . '</section></div>';
    }

    private function cadastro(string $p, string $acao, int $id, array $old): void
    {
        [$tabela,$chave,$titulo,$campos] = Catalogo::ENTIDADES[$p];
        if ($acao === 'novo' || $acao === 'editar') {
            $registro = $acao === 'editar' ? $this->repo->encontrar($p,$id) : [];
            if ($acao === 'editar' && !$registro) throw new DomainException('Registro não encontrado.');
            echo '<div class="barra"><p>' . ($acao === 'novo' ? 'Novo cadastro' : 'Editar registro #' . $id) . '</p></div>';
            echo Apresentacao::formulario($p,$campos,array_merge($registro,$old),$this->opcoes($campos),$acao === 'editar' ? $id : null);
            return;
        }
        if ($acao === 'detalhe') {
            $registro = ($p === 'veiculos' ? $this->repo->veiculoDetalhe($id) : $this->repo->encontrar($p,$id)) ?? throw new DomainException('Registro não encontrado.');
            echo '<div class="barra"><p>Registro #' . $id . '</p><a class="botao" href="' . Apresentacao::link($p,'editar',$id) . '">Editar</a></div>';
            $rotulos = [$chave=>'Identificador']; foreach ($campos as $campo=>$config) $rotulos[$campo]=$config[0];
            if ($p==='frotas') $rotulos['quantidade_veiculos']='Quantidade de veículos';
            if ($p==='veiculos') {
                unset($rotulos['id_status'],$rotulos['id_agencia'],$rotulos['id_frota']);
                $rotulos['status_descricao']='Status'; $rotulos['nome_agencia']='Agência'; $rotulos['frota_numero']='Frota';
            }
            echo Apresentacao::detalhe($registro,$rotulos);
            if ($p==='frotas') echo '<section class="cartao"><h2>Veículos desta frota</h2>' . Apresentacao::tabela($this->repo->veiculosFrota($id), ['placa'=>'Placa','marca'=>'Marca','nome'=>'Modelo / nome','categoria'=>'Categoria','status'=>'Status'],'veiculos') . '</section>';
            return;
        }
        $busca = trim((string)($_GET['busca'] ?? ''));
        $lista = $this->repo->todos($p,$busca,(int)($_GET['pagina'] ?? 1));
        echo Apresentacao::cabecalhoLista($p,$titulo) . Apresentacao::filtro($p,$busca);
        $colunas = [$chave=>'#'];
        foreach ($campos as $campo=>$config) { if (count($colunas)>=5) break; $colunas[$campo]=$config[0]; }
        if ($p==='frotas') $colunas['quantidade_veiculos']='Veículos';
        if ($p==='veiculos') $colunas=[$chave=>'#','placa'=>'Placa','marca'=>'Marca','nome'=>'Modelo / nome','categoria'=>'Categoria','status_descricao'=>'Status','nome_agencia'=>'Agência'];
        echo '<section class="cartao">' . Apresentacao::tabela($lista['rows'],$colunas,$p) . Apresentacao::paginacao($p,$lista) . '</section>';
    }

    private function clientes(string $acao, int $id, array $old): void
    {
        if ($acao === 'novo' || $acao === 'editar') {
            $registro = $acao==='editar' ? $this->repo->cliente($id) : [];
            if ($acao==='editar' && !$registro) throw new DomainException('Cliente não encontrado.');
            $v = array_merge($registro,$old);
            $tipo = $v['tipo'] ?? 'fisica';
            $extra = '<label class="campo"><span>Tipo de cliente</span><select name="tipo" id="tipo-cliente"' . ($acao==='editar' ? ' data-fixo="1"' : '') . '><option value="fisica"' . ($tipo==='fisica'?' selected':'') . '>Pessoa física</option><option value="juridica"' . ($tipo==='juridica'?' selected':'') . '>Pessoa jurídica</option></select></label>';
            echo '<div class="barra"><p>' . ($acao==='novo'?'Novo cliente':'Editar cliente #'.$id) . '</p></div>';
            echo '<form method="post" class="cartao formulario" action="' . Apresentacao::link('clientes','salvar',$acao==='editar'?$id:0) . '">' . Apresentacao::csrf() . $extra . '<div class="grade-form">';
            foreach (Catalogo::CLIENTE as $nome=>$config) echo Apresentacao::campo($nome,$config,$v[$nome]??'');
            echo '</div><div class="tipo-grupo" data-tipo="fisica"><h2>Pessoa física</h2><div class="grade-form">';
            foreach (Catalogo::FISICA as $nome=>$config) echo Apresentacao::campo($nome,$config,$v[$nome]??'');
            echo '</div></div><div class="tipo-grupo" data-tipo="juridica"><h2>Pessoa jurídica</h2><div class="grade-form">';
            foreach (Catalogo::JURIDICA as $nome=>$config) echo Apresentacao::campo($nome,$config,$v[$nome]??'');
            echo '</div></div><div class="acoes"><button class="botao">Salvar</button><a class="botao secundario" href="' . Apresentacao::link('clientes') . '">Cancelar</a></div></form><script src="/assets/clientes.js"></script>';
            return;
        }
        if ($acao==='detalhe') {
            $c = $this->repo->cliente($id) ?? throw new DomainException('Cliente não encontrado.');
            echo '<div class="barra"><p>Cliente #' . $id . '</p><a class="botao" href="' . Apresentacao::link('clientes','editar',$id) . '">Editar</a></div>';
            $rotulos=['nome'=>'Nome','tipo'=>'Tipo','endereco'=>'Endereço','email'=>'E-mail','telefone'=>'Telefone'];
            foreach (($c['tipo']==='fisica'?Catalogo::FISICA:Catalogo::JURIDICA) as $nome=>$config) $rotulos[$nome]=$config[0];
            echo Apresentacao::detalhe($c,$rotulos); return;
        }
        $busca=trim((string)($_GET['busca']??'')); $lista=$this->repo->clientes($busca,(int)($_GET['pagina']??1));
        echo Apresentacao::cabecalhoLista('clientes','Clientes') . Apresentacao::filtro('clientes',$busca) . '<section class="cartao">' . Apresentacao::tabela($lista['rows'],['id_cliente'=>'#','nome'=>'Nome','tipo'=>'Tipo','email'=>'E-mail','telefone'=>'Telefone'],'clientes') . Apresentacao::paginacao('clientes',$lista) . '</section>';
    }

    private function locacoes(string $acao, int $id, array $old): void
    {
        if ($acao==='novo') {
            echo '<div class="barra"><p>Nova locação</p></div>' . Apresentacao::formulario('locacoes',Catalogo::LOCACAO,$old,$this->opcoes(Catalogo::LOCACAO)); return;
        }
        if ($acao==='detalhe') { $this->detalheLocacao($id); return; }
        $busca=trim((string)($_GET['busca']??'')); $lista=$this->repo->locacoes($_GET,(int)($_GET['pagina']??1));
        echo Apresentacao::cabecalhoLista('locacoes','Locações') . Apresentacao::filtro('locacoes',$busca,true) . '<section class="cartao">' . Apresentacao::tabela($lista['rows'],['id_locacao'=>'#','cliente_nome'=>'Cliente','placa'=>'Placa','veiculo_nome'=>'Modelo','data_retirada'=>'Retirada','data_prevista_devolucao'=>'Prevista','valor_total'=>'Total'],'locacoes') . Apresentacao::paginacao('locacoes',$lista) . '</section>';
    }

    private function detalheLocacao(int $id): void
    {
        $l=$this->repo->locacao($id) ?? throw new DomainException('Locação não encontrada.');
        echo '<div class="barra"><p>Locação #' . $id . '</p><a class="botao secundario" href="' . Apresentacao::link('locacoes') . '">Voltar</a></div>';
        echo '<div class="valores"><div><span>Valor total</span><strong>' . Apresentacao::dinheiro($l['valor_total']) . '</strong></div><div><span>Adicionais</span><strong>' . Apresentacao::dinheiro($l['valor_adicionais']) . '</strong></div><div><span>Diária</span><strong>' . Apresentacao::dinheiro($l['valor_diaria']) . '</strong></div></div>';
        echo Apresentacao::detalhe($l,['cliente_nome'=>'Cliente','placa'=>'Veículo','marca'=>'Marca','veiculo_nome'=>'Modelo / nome','nome_agencia'=>'Agência','data_retirada'=>'Retirada','hora_retirada'=>'Hora','data_prevista_devolucao'=>'Devolução prevista','hora_prevista_devolucao'=>'Hora prevista','data_devolucao'=>'Devolução efetiva','hora_devolucao'=>'Hora efetiva','quilometragem_retirada'=>'Km retirada','quilometragem_devolucao'=>'Km devolução','quilometragem_atual'=>'Km atual do veículo','franquia_quilometragem'=>'Franquia km','local_retirada'=>'Local de retirada','local_devolucao'=>'Local de devolução']);
        if ($l['data_devolucao']===null) {
            echo '<section class="cartao"><h2>Registrar devolução</h2><form class="grade-form" method="post" action="' . Apresentacao::link('locacoes','devolver',$id) . '">' . Apresentacao::csrf();
            foreach (['data_devolucao'=>['Data da devolução','date',true],'hora_devolucao'=>['Hora da devolução','time',true],'quilometragem_devolucao'=>['Km de devolução','number',true]] as $nome=>$config) echo Apresentacao::campo($nome,$config);
            echo '<button class="botao">Registrar devolução</button></form></section>';
        }
        echo '<div class="duas-colunas"><section class="cartao"><h2>Adicionais</h2>';
        $adicionais=$this->repo->adicionaisLocacao($id);
        if (!$adicionais) echo '<div class="vazio">Nenhum adicional vinculado.</div>';
        foreach ($adicionais as $a) echo '<div class="linha-item"><span>' . Apresentacao::e($a['descricao_adicional']) . '<small>' . Apresentacao::dinheiro($a['valor_negociado']) . ' / diária</small></span><form method="post" action="' . Apresentacao::link('locacoes','remover_adicional',$id) . '">' . Apresentacao::csrf() . '<input type="hidden" name="id_adicional" value="' . (int)$a['id_adicional'] . '"><button class="link-perigo" onclick="return confirm(\'Remover adicional?\')">Remover</button></form></div>';
        echo '<form class="mini-form" method="post" action="' . Apresentacao::link('locacoes','adicionar_adicional',$id) . '">' . Apresentacao::csrf() . Apresentacao::campo('id_adicional',['Adicional','adicionais',true],'',$this->opcoes(['id_adicional'=>['Adicional','adicionais',true]])) . Apresentacao::campo('valor_negociado',['Valor negociado por diária','money',true]) . '<button class="botao">Adicionar</button></form></section>';
        echo '<section class="cartao"><h2>Multas</h2>';
        $multas=$this->repo->multasLocacao($id);
        if (!$multas) echo '<div class="vazio">Nenhuma multa registrada.</div>';
        foreach ($multas as $m) echo '<div class="linha-item"><span>' . Apresentacao::e($m['descricao_multa']) . '<small>' . Apresentacao::e($m['data_multa']) . ' · ' . Apresentacao::dinheiro($m['valor_multa']) . '</small></span><form method="post" action="' . Apresentacao::link('locacoes','remover_multa',$id) . '">' . Apresentacao::csrf() . '<input type="hidden" name="id_multa" value="' . (int)$m['id_multa'] . '"><button class="link-perigo" onclick="return confirm(\'Excluir multa?\')">Excluir</button></form></div>';
        echo '<form class="mini-form" method="post" action="' . Apresentacao::link('locacoes','adicionar_multa',$id) . '">' . Apresentacao::csrf();
        foreach (['descricao_multa'=>['Descrição','text',true],'data_multa'=>['Data','date',true],'valor_multa'=>['Valor','money',true]] as $nome=>$config) echo Apresentacao::campo($nome,$config);
        echo '<button class="botao">Registrar multa</button></form></section></div>';
    }

    private function multas(): void
    {
        $lista=$this->repo->multas((int)($_GET['pagina']??1));
        echo '<div class="barra"><p>As multas são gerenciadas no detalhe de cada locação.</p><a class="botao" href="' . Apresentacao::link('locacoes') . '">Ver locações</a></div><section class="cartao">' . Apresentacao::tabela($lista['rows'],['id_multa'=>'#','id_locacao'=>'Locação','nome'=>'Cliente','descricao_multa'=>'Descrição','data_multa'=>'Data','valor_multa'=>'Valor']) . Apresentacao::paginacao('multas',$lista) . '</section>';
    }

    private function opcoes(array $campos): array
    {
        $opcoes=[];
        foreach ($campos as [, $tipo]) if (in_array($tipo,['clientes','agencias','frotas','veiculos','status','adicionais'],true) && !isset($opcoes[$tipo])) $opcoes[$tipo]=$this->repo->opcoes($tipo);
        return $opcoes;
    }
}
