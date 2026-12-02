@extends('layouts.app')
@section('title', 'Locações')
@section('content')
<div class="page-heading"><div><span class="eyebrow">OPERAÇÃO / RESERVAS</span><h1>Locações<span class="heading-dot">.</span></h1><p>Acompanhe reservas, devoluções e valores calculados pelo banco.</p></div><a class="button button-primary" href="{{ route('locacoes.create') }}"><x-icon name="plus" /> Nova locação</a></div>
@include('components.photo-banner')
<div class="section-meta"><span class="total-pill">{{ $lista['total'] }} locações encontradas</span></div>
<section class="panel listing-panel"><form class="listing-toolbar advanced-toolbar" method="get" action="{{ route('locacoes.index') }}"><div class="search-form"><x-icon name="search" /><input type="search" name="busca" placeholder="Cliente, placa ou modelo do veículo..." value="{{ $filtros['busca'] }}"></div><label class="date-filter"><span>De</span><input type="date" name="de" value="{{ $filtros['de'] }}"></label><label class="date-filter"><span>Até</span><input type="date" name="ate" value="{{ $filtros['ate'] }}"></label><button class="button button-filter" type="submit"><x-icon name="filter" /> Filtrar</button></form>
    <div class="table-scroll"><table class="data-table"><thead><tr><th>Locação</th><th>Cliente</th><th>Veículo</th><th>Período</th><th>Situação</th><th class="align-right">Total</th><th class="align-right">Ação</th></tr></thead><tbody>
        @forelse($lista['rows'] as $l)
        <tr><td><a class="record-id" href="{{ route('locacoes.show',$l['id_locacao']) }}">#{{ str_pad((string)$l['id_locacao'],4,'0',STR_PAD_LEFT) }}</a></td><td class="strong-cell">{{ $l['cliente_nome'] }}</td><td><span class="plate">{{ $l['placa'] }}</span><span class="vehicle-model">{{ $l['marca'] }} {{ $l['veiculo_nome'] }}</span></td><td><span class="period-cell">{{ date('d/m/Y',strtotime($l['data_retirada'])) }}<small>até {{ date('d/m/Y',strtotime($l['data_prevista_devolucao'])) }}</small></span></td><td><span class="chip {{ $l['data_devolucao'] ? 'chip-green' : 'chip-amber' }}">{{ $l['data_devolucao'] ? 'Devolvida' : 'Em aberto' }}</span></td><td class="align-right money-cell">R$ {{ number_format((float)$l['valor_total'],2,',','.') }}</td><td class="align-right"><a class="row-action" href="{{ route('locacoes.show',$l['id_locacao']) }}">Visualizar <x-icon name="arrow" /></a></td></tr>
        @empty <tr><td colspan="7" class="empty-cell">Nenhuma locação encontrada.</td></tr> @endforelse
    </tbody></table></div>
    @include('components.pagination',['lista'=>$lista])
</section>
@endsection
