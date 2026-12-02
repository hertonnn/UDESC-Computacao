@extends('layouts.app')
@section('title', 'Dashboard')
@section('content')
<div class="page-heading"><div><span class="eyebrow">VISÃO GERAL</span><h1>Bem-vindo ao painel<span class="heading-dot">.</span></h1><p>Acompanhe a operação da locadora com informações atualizadas diretamente do banco.</p></div><a class="button button-primary" href="{{ route('locacoes.create') }}"><x-icon name="plus" /> Nova locação</a></div>
@include('components.photo-banner')


<section class="stats-grid" aria-label="Indicadores da locadora">
    @foreach ([['veiculos','Veículos na frota','veiculos','blue'],['clientes','Clientes cadastrados','clientes','violet'],['agencias','Agências ativas','agencias','teal'],['locacoes','Locações registradas','locacoes','amber']] as [$chave,$rotulo,$icone,$cor])
    <a class="stat-card" href="{{ $chave === 'clientes' ? route('clientes.index') : ($chave === 'locacoes' ? route('locacoes.index') : route('cadastros.index', $chave)) }}"><span class="stat-icon {{ $cor }}"><x-icon :name="$icone" /></span><span class="stat-arrow"><x-icon name="arrow" /></span><strong>{{ number_format($dados[$chave], 0, ',', '.') }}</strong><span class="stat-label">{{ $rotulo }}</span><small>Dados atualizados do banco</small></a>
    @endforeach
</section>

<div class="dashboard-grid">
    <section class="panel recent-panel"><div class="panel-heading"><div><span class="eyebrow">MOVIMENTAÇÃO</span><h2>Locações recentes</h2></div><a class="text-link" href="{{ route('locacoes.index') }}">Ver todas <x-icon name="arrow" /></a></div>
        <div class="table-scroll"><table class="data-table"><thead><tr><th>Locação</th><th>Cliente</th><th>Veículo</th><th>Retirada</th><th class="align-right">Valor</th></tr></thead><tbody>
            @forelse ($dados['recentes'] as $l)
                <tr><td><a class="record-id" href="{{ route('locacoes.show', $l['id_locacao']) }}">#{{ str_pad((string)$l['id_locacao'], 4, '0', STR_PAD_LEFT) }}</a></td><td class="strong-cell">{{ $l['nome'] }}</td><td><span class="plate">{{ $l['placa'] }}</span><span class="vehicle-model">{{ $l['marca'] }} {{ $l['veiculo_nome'] }}</span></td><td>{{ date('d/m/Y', strtotime($l['data_retirada'])) }}</td><td class="align-right money-cell">R$ {{ number_format((float)$l['valor_total'], 2, ',', '.') }}</td></tr>
            @empty <tr><td colspan="5" class="empty-cell">Ainda não há locações cadastradas.</td></tr> @endforelse
        </tbody></table></div>
    </section>
    <section class="panel insight-panel"><div class="panel-heading"><div><span class="eyebrow">FROTA</span><h2>Visão da operação</h2></div><span class="small-badge">AO VIVO</span></div>
        <div class="mini-metrics"><div><span>Locações sem devolução</span><strong>{{ $dados['abertas'] }}</strong></div><div><span>Valor das locações</span><strong>R$ {{ number_format((float)$dados['valor_locacoes'], 2, ',', '.') }}</strong></div></div>
        <div class="distribution"><h3>Veículos por status</h3>
            @foreach ($dados['status_veiculos'] as $status)
                @php $percentual = $dados['veiculos'] ? round(($status['quantidade'] / $dados['veiculos']) * 100) : 0; @endphp
                <div class="distribution-row"><div><span>{{ $status['descricao'] }}</span><strong>{{ $status['quantidade'] }}</strong></div><div class="bar-track"><span style="width:{{ $percentual }}%"></span></div></div>
            @endforeach
        </div>
    </section>
</div>

<section class="panel fleet-panel"><div class="panel-heading"><div><span class="eyebrow">ESTRUTURA</span><h2>Frotas por agência</h2></div><a class="text-link" href="{{ route('cadastros.index', 'frotas') }}">Gerenciar frotas <x-icon name="arrow" /></a></div><div class="fleet-grid">
    @forelse ($dados['frotas'] as $frota)
        <a class="fleet-item" href="{{ route('cadastros.show', ['frotas', $frota['id_frota']]) }}"><span class="fleet-icon"><x-icon name="frotas" /></span><span><strong>{{ $frota['nome_agencia'] }}</strong><small>Frota #{{ $frota['id_frota'] }}</small></span><b>{{ $frota['quantidade_veiculos'] }} <small>veículos</small></b></a>
    @empty <p class="empty-cell">Nenhuma frota cadastrada.</p> @endforelse
</div></section>
@endsection
