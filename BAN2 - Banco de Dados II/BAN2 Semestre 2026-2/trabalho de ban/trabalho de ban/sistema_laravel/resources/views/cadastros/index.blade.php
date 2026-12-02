@extends('layouts.app')
@section('title', $titulo)
@section('content')
@php
    $colunas = array_slice(array_map(fn($c) => $c[0], $campos), 0, 4, true);
    if ($area === 'veiculos') $colunas = ['placa'=>'Placa','marca'=>'Marca','nome'=>'Modelo / nome','categoria'=>'Categoria','status_descricao'=>'Status','nome_agencia'=>'Agência'];
    if ($area === 'frotas') $colunas['quantidade_veiculos'] = 'Veículos';
@endphp
<div class="page-heading"><div><span class="eyebrow">CADASTROS / {{ mb_strtoupper($titulo) }}</span><h1>{{ $titulo }}<span class="heading-dot">.</span></h1><p>Consulte e organize os registros da locadora.</p></div><a class="button button-primary" href="{{ route('cadastros.create',$area) }}"><x-icon name="plus" /> Novo registro</a></div>
@include('components.photo-banner')
<div class="section-meta"><span class="total-pill">{{ $lista['total'] }} registros encontrados</span></div>
<section class="panel listing-panel"><div class="listing-toolbar"><form action="{{ route('cadastros.index',$area) }}" method="get" class="search-form"><x-icon name="search" /><input type="search" name="busca" placeholder="Pesquisar {{ strtolower($titulo) }}..." value="{{ $busca }}"><button class="button button-filter">Buscar</button></form></div>
    <div class="table-scroll"><table class="data-table"><thead><tr><th>#</th>@foreach ($colunas as $rotulo)<th>{{ $rotulo }}</th>@endforeach<th class="align-right">Ação</th></tr></thead><tbody>
        @forelse ($lista['rows'] as $registro)
            <tr><td><a class="record-id" href="{{ route('cadastros.show',[$area,$registro[$chave]]) }}">#{{ str_pad((string)$registro[$chave],3,'0',STR_PAD_LEFT) }}</a></td>
            @foreach ($colunas as $campo=>$rotulo)
                @php $valor = $registro[$campo] ?? '—'; @endphp
                <td>@if($campo==='placa')<span class="plate">{{ $valor }}</span>@elseif($campo==='status_descricao')<span class="chip chip-blue">{{ $valor }}</span>@elseif(str_starts_with($campo,'valor_') || str_starts_with($campo,'custo_'))<span class="money-cell">R$ {{ number_format((float)$valor,2,',','.') }}</span>@else {{ $valor }} @endif</td>
            @endforeach
            <td class="align-right"><a class="row-action" href="{{ route('cadastros.show',[$area,$registro[$chave]]) }}">Visualizar <x-icon name="arrow" /></a></td></tr>
        @empty <tr><td colspan="{{ count($colunas)+2 }}" class="empty-cell">Nenhum registro encontrado.</td></tr> @endforelse
    </tbody></table></div>
    @include('components.pagination', ['lista'=>$lista])
</section>
@endsection
