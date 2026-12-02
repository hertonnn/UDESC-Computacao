@extends('layouts.app')
@section('title', $id ? 'Editar cliente' : 'Novo cliente')
@section('content')
<div class="page-heading"><div><span class="eyebrow">CLIENTES / {{ $id ? 'EDIÇÃO' : 'NOVO CADASTRO' }}</span><h1>{{ $id ? 'Editar cliente' : 'Novo cliente' }}<span class="heading-dot">.</span></h1><p>Preencha os dados cadastrais e o tipo de pessoa.</p></div><a class="button button-ghost" href="{{ route('clientes.index') }}">Voltar à lista</a></div>
@include('components.photo-banner')
<form class="form-layout" method="post" action="{{ $id ? route('clientes.update',$id) : route('clientes.store') }}">@csrf @if($id) @method('PUT') @endif
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">IDENTIFICAÇÃO</span><h2>Dados do cliente</h2></div><span class="form-step">01 / 02</span></div>
        <div class="form-grid"><label class="field field-half" for="tipo"><span>Tipo de cliente <em>*</em></span><select id="tipo" name="tipo" data-client-type @if($id) data-fixed="true" @endif><option value="fisica" @selected(old('tipo',$cliente['tipo'] ?? 'fisica')==='fisica')>Pessoa física</option><option value="juridica" @selected(old('tipo',$cliente['tipo'] ?? 'fisica')==='juridica')>Pessoa jurídica</option></select></label>
        @foreach (\App\Domain\Catalogo::CLIENTE as $name=>$config) <x-field :name="$name" :config="$config" :value="$cliente[$name] ?? ''" /> @endforeach</div>
    </section>
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">DOCUMENTAÇÃO</span><h2>Dados específicos</h2></div><span class="form-step">02 / 02</span></div>
        <div data-client-group="fisica"><div class="form-grid">@foreach (\App\Domain\Catalogo::FISICA as $name=>$config) <x-field :name="$name" :config="$config" :value="$cliente[$name] ?? ''" /> @endforeach</div></div>
        <div data-client-group="juridica"><div class="form-grid">@foreach (\App\Domain\Catalogo::JURIDICA as $name=>$config) <x-field :name="$name" :config="$config" :value="$cliente[$name] ?? ''" /> @endforeach</div></div>
    </section>
    <div class="form-actions"><a class="button button-ghost" href="{{ route('clientes.index') }}">Cancelar</a><button class="button button-primary" type="submit">Salvar cliente <x-icon name="arrow" /></button></div>
</form>
@endsection
