@php
    $secao = request()->segment(1);
    $areaBanner = $secao === 'cadastros' ? request()->segment(2) : $secao;
    $banners = [
        'veiculos' => ['Frota de destaque', 'Conheça os modelos que movem cada viagem.', 'porsche-imola.webp', 'Porsche 911 GT3 R amarelo na pista'],
        'locacoes' => ['Cada corrida começa aqui', 'Reservas, retiradas e devoluções conectadas ao PostgreSQL.', 'corvette.webp', 'Corvette de corrida na pista'],
        'clientes' => ['Pessoas em primeiro lugar', 'Um cadastro completo para acompanhar cada jornada.', 'porsche-963.jpg', 'Porsche 963 de corrida'],
        'multas' => ['Controle em cada detalhe', 'Ocorrências ligadas aos contratos e aos valores da locação.', 'corvette.webp', 'Corvette de corrida na pista'],
        'agencias' => ['Presença em movimento', 'Agências e frotas organizadas para atender cada região.', 'rexy.jpg', 'Porsche 911 GT3 R verde na pista'],
        'frotas' => ['Uma frota em expansão', 'Cada veículo pertence a uma frota e a uma agência.', 'porsche-963.jpg', 'Porsche 963 de corrida'],
        'adicionais' => ['Mais para cada viagem', 'Serviços extras vinculados às locações e aos seus valores.', 'roxy.jpg', 'Porsche 911 GT3 R rosa'],
        'manutencoes' => ['Desempenho com cuidado', 'Histórico de serviços e quilometragem dos veículos.', 'corvette.webp', 'Corvette de corrida na pista'],
        'status' => ['Operação sob controle', 'Disponibilidade, reservas e manutenção em tempo real.', 'rexy.jpg', 'Porsche 911 GT3 R verde na pista'],
    ];
    [$tituloBanner, $textoBanner, $imagemBanner, $altBanner] = $banners[$areaBanner] ?? ['Sua operação em movimento', 'Clientes, frota e reservas em um só lugar.', 'rexy.jpg', 'Porsche 911 GT3 R verde na pista'];
@endphp
<section class="photo-banner {{ request()->routeIs('dashboard') ? 'photo-banner-dashboard' : '' }}" aria-label="Destaque da locadora">
    <div class="photo-banner-image"><img src="{{ asset('images/'.$imagemBanner) }}" alt="{{ $altBanner }}" loading="{{ request()->routeIs('dashboard') ? 'eager' : 'lazy' }}"></div>
    <div class="photo-banner-content">
        <span class="photo-banner-kicker"><span class="live-dot"></span> VÉRTICE · LOCADORA BAN2</span>
        <h2>{{ $tituloBanner }}</h2>
        <span class="photo-banner-rule"></span>
        <p>{{ $textoBanner }}</p>
        <div class="photo-banner-links"><a href="{{ route('cadastros.index', 'veiculos') }}">Explorar frota <x-icon name="arrow" /></a><a href="{{ route('locacoes.index') }}">Ver locações <x-icon name="arrow" /></a></div>
    </div>
</section>
