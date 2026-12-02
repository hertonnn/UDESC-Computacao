<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#0c2036">
    <title>@yield('title', 'Dashboard') · Locadora BAN2</title>
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
    <link rel="stylesheet" href="{{ asset('css/photo-banner.css') }}">
    <script src="{{ asset('js/app.js') }}" defer></script>
</head>
<body>
<div class="app-shell">
    <aside class="sidebar" id="sidebar">
        <a class="brand" href="{{ route('dashboard') }}" aria-label="Locadora BAN2 - início">
            <span class="brand-mark"><x-icon name="veiculos" /></span>
            <span class="brand-text"><strong>Vértice<span>.</span></strong><small>LOCADORA · BAN2</small></span>
        </a>
        <div class="sidebar-body">
            <p class="nav-label">VISÃO GERAL</p>
            <a class="nav-link {{ request()->routeIs('dashboard') ? 'active' : '' }}" href="{{ route('dashboard') }}"><x-icon name="dashboard" /><span>Dashboard</span></a>
            <p class="nav-label">OPERAÇÃO</p>
            <a class="nav-link {{ request()->routeIs('locacoes.*') ? 'active' : '' }}" href="{{ route('locacoes.index') }}"><x-icon name="locacoes" /><span>Locações</span></a>
            <a class="nav-link {{ request()->routeIs('clientes.*') ? 'active' : '' }}" href="{{ route('clientes.index') }}"><x-icon name="clientes" /><span>Clientes</span></a>
            <a class="nav-link {{ request()->is('cadastros/veiculos*') ? 'active' : '' }}" href="{{ route('cadastros.index', 'veiculos') }}"><x-icon name="veiculos" /><span>Veículos</span></a>
            <a class="nav-link {{ request()->routeIs('multas.index') ? 'active' : '' }}" href="{{ route('multas.index') }}"><x-icon name="multas" /><span>Multas</span></a>
            <p class="nav-label">CADASTROS</p>
            @foreach (['agencias'=>'Agências','frotas'=>'Frotas','adicionais'=>'Adicionais','manutencoes'=>'Manutenções','status'=>'Status'] as $areaNav=>$rotuloNav)
                <a class="nav-link {{ request()->is('cadastros/'.$areaNav.'*') ? 'active' : '' }}" href="{{ route('cadastros.index', $areaNav) }}"><x-icon :name="$areaNav" /><span>{{ $rotuloNav }}</span></a>
            @endforeach
        </div>
        <div class="sidebar-foot"><span class="live-dot"></span><div><strong>Banco conectado</strong><small>PostgreSQL · locadora</small></div></div>
    </aside>

    <div class="main-area">
        <header class="topbar">
            <button class="menu-trigger" type="button" data-menu-toggle aria-label="Abrir menu"><span></span><span></span><span></span></button>
            <div class="topbar-location"><span>PAINEL ADMINISTRATIVO</span><x-icon name="chevron" /><strong>@yield('title', 'Dashboard')</strong></div>
            <div class="topbar-right"><span class="environment"><span class="live-dot"></span> Sistema operacional</span><span class="avatar">BAN2</span></div>
        </header>

        <main class="page-content">
            @if (session('sucesso'))<div class="alert alert-success" role="status"><x-icon name="status" /><span>{{ session('sucesso') }}</span><button type="button" data-dismiss aria-label="Fechar"><x-icon name="close" /></button></div>@endif
            @if ($errors->any())<div class="alert alert-error" role="alert"><x-icon name="multas" /><span>{{ $errors->first() }}</span><button type="button" data-dismiss aria-label="Fechar"><x-icon name="close" /></button></div>@endif
            @yield('content')
        </main>
        <footer class="page-footer"><span>Vértice Locadora · Banco de Dados II</span><span>Dados em tempo real do PostgreSQL</span></footer>
    </div>
</div>
<div class="mobile-overlay" data-menu-close></div>
</body>
</html>
