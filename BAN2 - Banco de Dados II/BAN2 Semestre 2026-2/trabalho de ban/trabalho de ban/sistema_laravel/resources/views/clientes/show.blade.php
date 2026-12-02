@extends('layouts.app')
@section('title', 'Detalhes do cliente')
@section('content')
<div class="page-heading"><div><span class="eyebrow">CLIENTES / DETALHES</span><h1>{{ $cliente['nome'] }}<span class="heading-dot">.</span></h1><p>Cadastro #{{ $cliente['id_cliente'] }} · {{ $cliente['tipo']==='fisica' ? 'Pessoa física' : 'Pessoa jurídica' }}</p></div><div class="heading-actions"><a class="button button-ghost" href="{{ route('clientes.index') }}">Voltar</a><a class="button button-primary" href="{{ route('clientes.edit',$cliente['id_cliente']) }}">Editar cliente</a></div></div>
@include('components.photo-banner')
<div class="profile-banner"><span class="profile-avatar">{{ mb_strtoupper(mb_substr($cliente['nome'],0,1)) }}</span><div><span>CADASTRO ATIVO</span><strong>{{ $cliente['nome'] }}</strong><small>{{ $cliente['email'] }}</small></div><span class="chip chip-light">{{ $cliente['tipo']==='fisica' ? 'Pessoa física' : 'Pessoa jurídica' }}</span></div>
<div class="detail-grid"><section class="panel detail-panel"><div class="panel-heading"><h2>Contato e endereço</h2></div><div class="detail-list"><div><span>Nome</span><strong>{{ $cliente['nome'] }}</strong></div><div><span>E-mail</span><strong>{{ $cliente['email'] }}</strong></div><div><span>Telefone</span><strong>{{ $cliente['telefone'] }}</strong></div><div><span>Endereço</span><strong>{{ $cliente['endereco'] }}</strong></div></div></section>
<section class="panel detail-panel"><div class="panel-heading"><h2>Documentação</h2></div><div class="detail-list">
@if ($cliente['tipo']==='fisica')<div><span>CPF</span><strong>{{ $cliente['cpf'] }}</strong></div><div><span>RG</span><strong>{{ $cliente['rg'] }}</strong></div><div><span>CNH</span><strong>{{ $cliente['cnh'] }}</strong></div><div><span>Nascimento</span><strong>{{ date('d/m/Y',strtotime($cliente['data_nascimento'])) }}</strong></div>
@else <div><span>CNPJ</span><strong>{{ $cliente['cnpj'] }}</strong></div><div><span>Razão social</span><strong>{{ $cliente['razao_social'] }}</strong></div><div><span>Inscrição estadual</span><strong>{{ $cliente['inscricao_estadual'] }}</strong></div> @endif
</div></section></div>
@endsection
