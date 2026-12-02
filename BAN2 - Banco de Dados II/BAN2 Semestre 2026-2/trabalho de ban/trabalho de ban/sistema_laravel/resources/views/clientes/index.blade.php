@extends('layouts.app')
@section('title', 'Clientes')
@section('content')
<div class="page-heading"><div><span class="eyebrow">RELACIONAMENTO</span><h1>Clientes<span class="heading-dot">.</span></h1><p>Gerencie pessoas físicas e jurídicas em um único lugar.</p></div><a class="button button-primary" href="{{ route('clientes.create') }}"><x-icon name="plus" /> Novo cliente</a></div>
@include('components.photo-banner')
<div class="section-meta"><span class="total-pill">{{ $lista['total'] }} clientes encontrados</span></div>
<section class="panel listing-panel"><div class="listing-toolbar"><form action="{{ route('clientes.index') }}" method="get" class="search-form"><x-icon name="search" /><input type="search" name="busca" placeholder="Buscar cliente por nome..." value="{{ $busca }}"><button class="button button-filter">Buscar</button></form></div>
    <div class="table-scroll"><table class="data-table"><thead><tr><th>Cliente</th><th>Tipo</th><th>Contato</th><th>Telefone</th><th class="align-right">Ação</th></tr></thead><tbody>
        @forelse ($lista['rows'] as $c)
            <tr><td><a class="entity-cell" href="{{ route('clientes.show',$c['id_cliente']) }}"><span class="entity-avatar">{{ mb_strtoupper(mb_substr($c['nome'],0,1)) }}</span><span><strong>{{ $c['nome'] }}</strong><small>#{{ $c['id_cliente'] }}</small></span></a></td><td><span class="chip {{ $c['tipo']==='Jurídica' ? 'chip-purple' : 'chip-blue' }}">{{ $c['tipo'] }}</span></td><td>{{ $c['email'] }}</td><td>{{ $c['telefone'] }}</td><td class="align-right"><a class="row-action" href="{{ route('clientes.show',$c['id_cliente']) }}">Visualizar <x-icon name="arrow" /></a></td></tr>
        @empty <tr><td colspan="5" class="empty-cell">Nenhum cliente encontrado para esta busca.</td></tr> @endforelse
    </tbody></table></div>
    @include('components.pagination', ['lista'=>$lista])
</section>
@endsection
