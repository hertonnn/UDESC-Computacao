@extends('layouts.app')
@section('title', $id ? 'Editar '.$titulo : 'Novo registro')
@section('content')
<div class="page-heading"><div><span class="eyebrow">{{ mb_strtoupper($titulo) }} / {{ $id ? 'EDIÇÃO' : 'NOVO CADASTRO' }}</span><h1>{{ $id ? 'Editar registro' : 'Novo registro' }}<span class="heading-dot">.</span></h1><p>{{ $id ? 'Atualize os dados abaixo.' : 'Preencha os dados para adicionar um novo registro.' }}</p></div><a class="button button-ghost" href="{{ route('cadastros.index',$area) }}">Voltar à lista</a></div>
@include('components.photo-banner')
<form class="form-layout" method="post" action="{{ $id ? route('cadastros.update',[$area,$id]) : route('cadastros.store',$area) }}">@csrf @if($id) @method('PUT') @endif
    <section class="panel form-panel"><div class="panel-heading"><div><span class="eyebrow">{{ mb_strtoupper($titulo) }}</span><h2>Informações do registro</h2></div><span class="form-step">DADOS OBRIGATÓRIOS</span></div><div class="form-grid">
        @foreach ($campos as $name=>$config) <x-field :name="$name" :config="$config" :value="$registro[$name] ?? ''" :opcoes="$opcoes" /> @endforeach
    </div></section>
    @if ($area === 'veiculos')<div class="form-note"><x-icon name="status" /><span>A frota selecionada deve pertencer à agência do veículo. A quantidade da frota é atualizada automaticamente pelo banco.</span></div>@endif
    @if ($area === 'frotas')<div class="form-note"><x-icon name="status" /><span>A quantidade de veículos será atualizada pelos gatilhos do PostgreSQL.</span></div>@endif
    <div class="form-actions"><a class="button button-ghost" href="{{ route('cadastros.index',$area) }}">Cancelar</a><button class="button button-primary" type="submit">Salvar registro <x-icon name="arrow" /></button></div>
</form>
@endsection
