@extends('layouts.app')
@section('title', 'Detalhes de '.$titulo)
@section('content')
@php
    $rotulos = [$chave=>'Identificador'];
    foreach ($campos as $campo=>$config) $rotulos[$campo] = $config[0];
    if ($area==='frotas') $rotulos['quantidade_veiculos']='Quantidade de veículos';
    if ($area==='veiculos') {
        unset($rotulos['id_status'],$rotulos['id_agencia'],$rotulos['id_frota']);
        $rotulos['status_descricao']='Status'; $rotulos['nome_agencia']='Agência'; $rotulos['frota_numero']='Frota';
    }
@endphp
<div class="page-heading"><div><span class="eyebrow">{{ mb_strtoupper($titulo) }} / DETALHES</span><h1>{{ $area==='veiculos' ? $registro['placa'] : ($area==='agencias' ? $registro['nome_agencia'] : $titulo.' #'.$registro[$chave]) }}<span class="heading-dot">.</span></h1><p>Registro #{{ $registro[$chave] }} · Informações armazenadas no PostgreSQL.</p></div><div class="heading-actions"><a class="button button-ghost" href="{{ route('cadastros.index',$area) }}">Voltar</a><a class="button button-primary" href="{{ route('cadastros.edit',[$area,$registro[$chave]]) }}">Editar registro</a></div></div>
@include('components.photo-banner')
@if ($area==='veiculos')<div class="vehicle-banner"><div class="vehicle-symbol"><x-icon name="veiculos" /></div><div><span>VEÍCULO DA FROTA</span><strong>{{ $registro['marca'] }} {{ $registro['nome'] }}</strong><small>{{ $registro['categoria'] }} · {{ $registro['nome_agencia'] }} / Frota #{{ $registro['frota_numero'] }}</small></div><span class="chip chip-light">{{ $registro['status_descricao'] }}</span></div>@endif
<section class="panel detail-panel"><div class="panel-heading"><div><span class="eyebrow">FICHA COMPLETA</span><h2>Dados do registro</h2></div></div><div class="detail-cards">
    @foreach ($rotulos as $campo=>$rotulo)
        @php $valor=$registro[$campo] ?? null; @endphp
        <div class="detail-tile"><span>{{ $rotulo }}</span><strong>@if($valor===null || $valor==='') — @elseif(str_starts_with($campo,'valor_') || str_starts_with($campo,'custo_')) R$ {{ number_format((float)$valor,2,',','.') }} @elseif($campo==='placa') <span class="plate">{{ $valor }}</span> @else {{ $valor }} @endif</strong></div>
    @endforeach
</div></section>
@if ($area==='frotas')<section class="panel listing-panel"><div class="panel-heading"><h2>Veículos desta frota</h2><span class="total-pill">{{ count($veiculosFrota) }} veículos</span></div><div class="table-scroll"><table class="data-table"><thead><tr><th>Placa</th><th>Marca</th><th>Modelo / nome</th><th>Categoria</th><th>Status</th><th class="align-right">Ação</th></tr></thead><tbody>
    @forelse ($veiculosFrota as $v)<tr><td><span class="plate">{{ $v['placa'] }}</span></td><td>{{ $v['marca'] }}</td><td>{{ $v['nome'] }}</td><td>{{ $v['categoria'] }}</td><td><span class="chip chip-blue">{{ $v['status'] }}</span></td><td class="align-right"><a class="row-action" href="{{ route('cadastros.show',['veiculos',$v['id_veiculo']]) }}">Visualizar <x-icon name="arrow" /></a></td></tr>
    @empty <tr><td colspan="6" class="empty-cell">Esta frota ainda não tem veículos.</td></tr> @endforelse
</tbody></table></div></section>@endif
@endsection
