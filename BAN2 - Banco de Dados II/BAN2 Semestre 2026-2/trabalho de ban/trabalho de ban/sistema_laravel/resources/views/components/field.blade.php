@php
    [$rotulo, $tipo, $obrigatorio] = $config;
    $valorAtual = old($name, $value ?? '');
    $htmlTipo = $tipo === 'money' || $tipo === 'number' ? 'number' : $tipo;
    if ($tipo === 'time' && $valorAtual) $valorAtual = substr((string)$valorAtual, 0, 5);
@endphp
<label class="field" for="{{ $name }}">
    <span>{{ $rotulo }} @if($obrigatorio)<em>*</em>@endif</span>
    @if (in_array($tipo, ['clientes','agencias','frotas','veiculos','status','adicionais']))
        <select id="{{ $name }}" name="{{ $name }}" @if($obrigatorio) required @endif>
            <option value="">Selecione {{ strtolower($rotulo) }}...</option>
            @foreach (($opcoes[$tipo] ?? []) as $opcao)
                <option value="{{ $opcao['id'] }}" @selected((string)$valorAtual === (string)$opcao['id'])>{{ $opcao['texto'] }}</option>
            @endforeach
        </select>
    @else
        <input id="{{ $name }}" name="{{ $name }}" type="{{ $htmlTipo }}" value="{{ $valorAtual }}"
            @if($obrigatorio) required @endif
            @if($tipo === 'money') min="0" step="0.01" @elseif($tipo === 'number') min="0" step="1" @endif>
    @endif
</label>
