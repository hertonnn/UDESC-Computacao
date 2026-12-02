@extends('layouts.app')
@section('title', 'Nova locação')
@section('content')
<div class="page-heading"><div><span class="eyebrow">LOCAÇÕES / NOVA RESERVA</span><h1>Nova locação<span class="heading-dot">.</span></h1><p>Defina o veículo, o período e as condições da locação.</p></div><a class="button button-ghost" href="{{ route('locacoes.index') }}">Voltar à lista</a></div>
@include('components.photo-banner')
<form class="form-layout" method="post" action="{{ route('locacoes.store') }}">@csrf
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">PASSO 01</span><h2>Cliente e veículo</h2></div><span class="form-step">SELEÇÃO</span></div><div class="form-grid">
        @foreach (array_slice($campos,0,3,true) as $name=>$config) <x-field :name="$name" :config="$config" :opcoes="$opcoes" /> @endforeach
    </div><p class="form-hint">Selecione uma agência e um veículo cadastrados. A disponibilidade será confirmada pelo banco ao salvar.</p></section>
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">PASSO 02</span><h2>Período da locação</h2></div><span class="form-step">DATAS E HORAS</span></div><div class="form-grid">
        @foreach (array_slice($campos,3,4,true) as $name=>$config) <x-field :name="$name" :config="$config" /> @endforeach
    </div></section>
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">PASSO 03</span><h2>Valores e retirada</h2></div><span class="form-step">CONDIÇÕES</span></div><div class="form-grid">
        @foreach (array_slice($campos,7,null,true) as $name=>$config) <x-field :name="$name" :config="$config" /> @endforeach
    </div></section>
    <div class="form-note"><x-icon name="status" /><span>O PostgreSQL valida conflitos de período e calcula o total. Adicionais e multas podem ser registrados depois que a locação for criada.</span></div>
    <div class="form-actions"><a class="button button-ghost" href="{{ route('locacoes.index') }}">Cancelar</a><button class="button button-primary" type="submit">Criar locação <x-icon name="arrow" /></button></div>
</form>
@endsection
