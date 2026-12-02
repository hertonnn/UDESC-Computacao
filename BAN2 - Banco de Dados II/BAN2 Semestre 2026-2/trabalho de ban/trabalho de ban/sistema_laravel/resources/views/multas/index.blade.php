@extends('layouts.app')
@section('title', 'Multas')
@section('content')
<div class="page-heading"><div><span class="eyebrow">OPERAÇÃO / OCORRÊNCIAS</span><h1>Multas<span class="heading-dot">.</span></h1><p>Consulte multas vinculadas às locações. O registro e a exclusão são feitos no detalhe da locação.</p></div><a class="button button-primary" href="{{ route('locacoes.index') }}">Ver locações <x-icon name="arrow" /></a></div>
@include('components.photo-banner')
<div class="section-meta"><span class="total-pill">{{ $lista['total'] }} multas registradas</span></div><section class="panel listing-panel"><div class="table-scroll"><table class="data-table"><thead><tr><th>Multa</th><th>Locação</th><th>Cliente</th><th>Descrição</th><th>Data</th><th class="align-right">Valor</th><th class="align-right">Ação</th></tr></thead><tbody>
@forelse($lista['rows'] as $m)<tr><td><span class="record-id">#{{ $m['id_multa'] }}</span></td><td><a class="record-id" href="{{ route('locacoes.show',$m['id_locacao']) }}">#{{ $m['id_locacao'] }}</a></td><td class="strong-cell">{{ $m['nome'] }}</td><td>{{ $m['descricao_multa'] }}</td><td>{{ date('d/m/Y',strtotime($m['data_multa'])) }}</td><td class="align-right money-cell">R$ {{ number_format((float)$m['valor_multa'],2,',','.') }}</td><td class="align-right"><a class="row-action" href="{{ route('locacoes.show',$m['id_locacao']) }}">Abrir locação <x-icon name="arrow" /></a></td></tr>
@empty <tr><td colspan="7" class="empty-cell">Nenhuma multa registrada.</td></tr> @endforelse
</tbody></table></div>@include('components.pagination',['lista'=>$lista])</section>
@endsection
