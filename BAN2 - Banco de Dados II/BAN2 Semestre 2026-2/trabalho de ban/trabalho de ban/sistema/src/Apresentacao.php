<?php
declare(strict_types=1);
namespace App;

final class Apresentacao
{
    public static function e(mixed $valor): string { return htmlspecialchars((string)($valor ?? ''), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
    public static function dinheiro(mixed $valor): string { return 'R$ ' . number_format((float)$valor, 2, ',', '.'); }
    public static function link(string $p, string $acao = 'listar', int $id = 0): string { return '?p=' . rawurlencode($p) . '&acao=' . $acao . ($id ? '&id=' . $id : ''); }
    public static function campo(string $nome, array $config, mixed $valor = '', array $opcoes = []): string
    {
        [$rotulo, $tipo, $obrigatorio] = $config;
        $id = 'campo_' . $nome;
        $html = '<label class="campo" for="' . self::e($id) . '"><span>' . self::e($rotulo) . '</span>';
        if (in_array($tipo, ['clientes','agencias','frotas','veiculos','status','adicionais'], true)) {
            $html .= '<select id="' . self::e($id) . '" name="' . self::e($nome) . '"' . ($obrigatorio ? ' required' : '') . '><option value="">Selecione...</option>';
            foreach ($opcoes[$tipo] ?? [] as $opcao) $html .= '<option value="' . self::e($opcao['id']) . '"' . ((string)$valor === (string)$opcao['id'] ? ' selected' : '') . '>' . self::e($opcao['texto']) . '</option>';
            $html .= '</select>';
        } else {
            $input = match ($tipo) { 'money' => 'number', 'number' => 'number', default => $tipo };
            $v = $tipo === 'time' && $valor ? substr((string)$valor, 0, 5) : $valor;
            $html .= '<input id="' . self::e($id) . '" name="' . self::e($nome) . '" type="' . self::e($input) . '" value="' . self::e($v) . '"' . ($obrigatorio ? ' required' : '') . ($tipo === 'money' ? ' min="0" step="0.01"' : ($tipo === 'number' ? ' min="0" step="1"' : '')) . '>';
        }
        return $html . '</label>';
    }
    public static function formulario(string $p, array $campos, array $valores, array $opcoes, ?int $id = null, string $extra = ''): string
    {
        $html = '<form method="post" class="cartao formulario" action="' . self::e(self::link($p, 'salvar', $id ?? 0)) . '">' . self::csrf() . $extra . '<div class="grade-form">';
        foreach ($campos as $nome => $config) $html .= self::campo($nome, $config, $valores[$nome] ?? '', $opcoes);
        return $html . '</div><div class="acoes"><button class="botao" type="submit">Salvar</button><a class="botao secundario" href="' . self::e(self::link($p)) . '">Cancelar</a></div></form>';
    }
    public static function csrf(): string { return '<input type="hidden" name="_csrf" value="' . self::e($_SESSION['csrf'] ?? '') . '">'; }
    public static function abrir(string $titulo, string $ativo, ?string $mensagem = null, bool $erro = false): void
    {
        $nav = ['dashboard'=>'Dashboard','clientes'=>'Clientes','veiculos'=>'Veículos','locacoes'=>'Locações','agencias'=>'Agências','frotas'=>'Frotas','adicionais'=>'Adicionais','multas'=>'Multas','manutencoes'=>'Manutenções','status'=>'Status'];
        echo '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' . self::e($titulo) . ' · Locadora BAN2</title><link rel="stylesheet" href="/assets/style.css"></head><body><div class="app"><aside class="lateral"><a class="marca" href="/">◆ <span>Locadora<span class="marca-fina">BAN2</span></span></a><p class="nav-grupo">GERENCIAMENTO</p><nav>';
        foreach ($nav as $p => $label) echo '<a class="' . ($ativo === $p ? 'ativo' : '') . '" href="' . self::e(self::link($p)) . '">' . self::e($label) . '</a>';
        echo '</nav><div class="rodape-lateral">Sistema acadêmico · PostgreSQL</div></aside><div class="conteudo"><header class="topo"><button class="menu" type="button" aria-label="Abrir menu" onclick="document.body.classList.toggle(\'menu-aberto\')">☰</button><div><span class="sobretitulo">ADMINISTRAÇÃO</span><h1>' . self::e($titulo) . '</h1></div><span class="topo-selo">BAN2</span></header><main>';
        if ($mensagem) echo '<div class="alerta ' . ($erro ? 'erro' : 'sucesso') . '" role="alert">' . self::e($mensagem) . '</div>';
    }
    public static function fechar(): void { echo '</main></div></div></body></html>'; }
    public static function tabela(array $linhas, array $colunas, ?string $p = null, string $acao = 'detalhe'): string
    {
        if (!$linhas) return '<div class="vazio">Nenhum registro encontrado.</div>';
        $html = '<div class="tabela-wrap"><table><thead><tr>';
        foreach ($colunas as $rotulo) $html .= '<th>' . self::e($rotulo) . '</th>';
        if ($p) $html .= '<th>Ações</th>';
        $html .= '</tr></thead><tbody>';
        foreach ($linhas as $linha) {
            $html .= '<tr>';
            foreach ($colunas as $chave => $rotulo) {
                $v = $linha[$chave] ?? '';
                if (str_starts_with($chave, 'valor_') || str_starts_with($chave, 'custo_')) $v = self::dinheiro($v);
                $html .= '<td>' . self::e($v) . '</td>';
            }
            if ($p) {
                $chave = match ($p) {'clientes'=>'id_cliente','locacoes'=>'id_locacao', default=>Catalogo::ENTIDADES[$p][1]};
                $html .= '<td><a class="link-acao" href="' . self::e(self::link($p, $acao, (int)$linha[$chave])) . '">Abrir →</a></td>';
            }
            $html .= '</tr>';
        }
        return $html . '</tbody></table></div>';
    }
    public static function paginacao(string $p, array $dados): string
    {
        $total = (int)$dados['total']; $pagina = (int)$dados['pagina'];
        if ($total <= 20) return '<p class="resumo">' . $total . ' registro(s)</p>';
        $q = $_GET; $html = '<div class="paginacao"><span>' . $total . ' registros</span>';
        foreach (['← Anterior' => $pagina - 1, 'Próxima →' => $pagina + 1] as $label => $numero) {
            if ($numero < 1 || ($numero - 1) * 20 >= $total) continue;
            $q['pagina'] = $numero; $html .= '<a href="?' . self::e(http_build_query($q)) . '">' . self::e($label) . '</a>';
        }
        return $html . '</div>';
    }
    public static function cabecalhoLista(string $p, string $titulo, bool $criar = true): string
    {
        return '<div class="barra"><p>Consulte e gerencie os registros cadastrados.</p>' . ($criar ? '<a class="botao" href="' . self::e(self::link($p,'novo')) . '">+ Novo cadastro</a>' : '') . '</div>';
    }
    public static function filtro(string $p, string $busca = '', bool $periodo = false): string
    {
        $html = '<form class="filtros" method="get"><input type="hidden" name="p" value="' . self::e($p) . '"><input type="search" name="busca" placeholder="Pesquisar..." value="' . self::e($busca) . '">';
        if ($periodo) $html .= '<label>De <input type="date" name="de" value="' . self::e($_GET['de'] ?? '') . '"></label><label>Até <input type="date" name="ate" value="' . self::e($_GET['ate'] ?? '') . '"></label>';
        return $html . '<button class="botao secundario">Filtrar</button></form>';
    }
    public static function detalhe(array $linha, array $rotulos): string
    {
        $html = '<div class="cartao detalhes">';
        foreach ($rotulos as $chave => $rotulo) {
            $v = $linha[$chave] ?? '—';
            if ($v === null || $v === '') $v = '—';
            if (str_starts_with($chave, 'valor_') || str_starts_with($chave, 'custo_')) $v = self::dinheiro($v);
            $html .= '<div><small>' . self::e($rotulo) . '</small><strong>' . self::e($v) . '</strong></div>';
        }
        return $html . '</div>';
    }
}
