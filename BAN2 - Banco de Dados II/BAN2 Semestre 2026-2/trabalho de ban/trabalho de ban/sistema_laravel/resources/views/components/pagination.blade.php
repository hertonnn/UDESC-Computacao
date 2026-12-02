@php $paginas = (int)ceil($lista['total'] / 20); @endphp
<div class="table-footer">
    <span>Exibindo {{ $lista['total'] ? (($lista['pagina'] - 1) * 20 + 1) : 0 }}–{{ min($lista['total'], $lista['pagina'] * 20) }} de {{ $lista['total'] }} registros</span>
    @if ($paginas > 1)
        <div class="page-buttons">
            @if ($lista['pagina'] > 1)<a href="{{ request()->fullUrlWithQuery(['pagina'=>$lista['pagina']-1]) }}">Anterior</a>@endif
            <span>Página {{ $lista['pagina'] }} de {{ $paginas }}</span>
            @if ($lista['pagina'] < $paginas)<a href="{{ request()->fullUrlWithQuery(['pagina'=>$lista['pagina']+1]) }}">Próxima</a>@endif
        </div>
    @endif
</div>
