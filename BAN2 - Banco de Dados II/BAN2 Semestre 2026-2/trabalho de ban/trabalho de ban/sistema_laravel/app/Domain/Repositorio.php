<?php
declare(strict_types=1);
namespace App\Domain;

use PDO;
use InvalidArgumentException;

final class Repositorio
{
    public function __construct(public readonly PDO $db) {}

    public function todos(string $entidade, string $busca = '', int $pagina = 1): array
    {
        if ($entidade === 'veiculos') return $this->listarVeiculos($busca, $pagina);
        [$tabela, $id, , $campos] = $this->meta($entidade);
        $pagina = max(1, $pagina);
        $colunasBusca = match ($entidade) {
            'agencias' => ['cod_agencia', 'nome_agencia', 'cidade'],
            'veiculos' => ['placa', 'marca', 'nome', 'categoria'],
            'adicionais' => ['descricao_adicional'],
            'manutencoes' => ['tipo_manutencao', 'descricao_servicos'],
            'status' => ['descricao'], default => [],
        };
        $where = $busca !== '' && $colunasBusca ? " WHERE concat_ws(' ', " . implode(', ', $colunasBusca) . ') ILIKE :busca' : '';
        $params = $where ? [':busca' => '%' . $busca . '%'] : [];
        $total = (int)$this->umValor("SELECT COUNT(*) FROM $tabela$where", $params);
        $stmt = $this->db->prepare("SELECT * FROM $tabela$where ORDER BY $id DESC LIMIT 20 OFFSET :offset");
        foreach ($params as $key => $value) $stmt->bindValue($key, $value);
        $stmt->bindValue(':offset', ($pagina - 1) * 20, PDO::PARAM_INT);
        $stmt->execute();
        return ['rows' => $stmt->fetchAll(), 'total' => $total, 'pagina' => $pagina];
    }

    public function listarVeiculos(string $busca = '', int $pagina = 1): array
    {
        $where = $busca !== '' ? " WHERE concat_ws(' ', v.placa, v.marca, v.nome, v.categoria) ILIKE :busca" : '';
        $params = $where ? ['busca'=>'%'.$busca.'%'] : [];
        $from = ' FROM Veiculo v JOIN Agencia a ON a.id_agencia=v.id_agencia JOIN Frota f ON f.id_frota=v.id_frota JOIN Status s ON s.id_status=v.id_status';
        $total = (int)$this->umValor('SELECT COUNT(*)'.$from.$where,$params);
        $rows = $this->pagina('SELECT v.*, a.nome_agencia, s.descricao AS status_descricao, f.id_frota AS frota_numero'.$from.$where.' ORDER BY v.id_veiculo DESC',$params,$pagina);
        return ['rows'=>$rows,'total'=>$total,'pagina'=>max(1,$pagina)];
    }

    public function veiculoDetalhe(int $id): ?array
    {
        return $this->linha('SELECT v.*, a.nome_agencia, s.descricao AS status_descricao, f.id_frota AS frota_numero FROM Veiculo v JOIN Agencia a ON a.id_agencia=v.id_agencia JOIN Frota f ON f.id_frota=v.id_frota JOIN Status s ON s.id_status=v.id_status WHERE v.id_veiculo=:id',['id'=>$id]);
    }

    public function encontrar(string $entidade, int $id): ?array
    {
        [$tabela, $chave] = $this->meta($entidade);
        return $this->linha("SELECT * FROM $tabela WHERE $chave = :id", [':id' => $id]);
    }

    public function salvar(string $entidade, array $dados, ?int $id = null): int
    {
        [$tabela, $chave, , $campos] = $this->meta($entidade);
        $dados = array_intersect_key($dados, $campos);
        if (!$dados) throw new InvalidArgumentException('Nenhum campo informado.');
        if ($id === null) {
            $colunas = array_keys($dados);
            $sql = "INSERT INTO $tabela (" . implode(', ', $colunas) . ') VALUES (' . implode(', ', array_map(fn($c) => ':' . $c, $colunas)) . ") RETURNING $chave";
        } else {
            $sql = "UPDATE $tabela SET " . implode(', ', array_map(fn($c) => "$c = :$c", array_keys($dados))) . " WHERE $chave = :_id RETURNING $chave";
            $dados['_id'] = $id;
        }
        $stmt = $this->db->prepare($sql);
        $stmt->execute($dados);
        $result = $stmt->fetchColumn();
        if ($result === false) throw new InvalidArgumentException('Registro não encontrado.');
        return (int)$result;
    }

    public function opcoes(string $entidade): array
    {
        if ($entidade === 'clientes') return $this->linhas('SELECT id_cliente AS id, nome AS texto FROM Cliente ORDER BY nome');
        [$tabela, $id] = $this->meta($entidade);
        $expressao = match ($entidade) {
            'agencias' => "nome_agencia || ' (' || cod_agencia || ')'",
            'veiculos' => "placa || ' · ' || marca || ' ' || nome",
            'frotas' => "'Frota #' || id_frota || ' · Agência #' || id_agencia",
            'status' => 'descricao',
            'adicionais' => 'descricao_adicional',
            default => "CAST($id AS text)",
        };
        return $this->linhas("SELECT $id AS id, $expressao AS texto FROM $tabela ORDER BY texto");
    }

    public function dashboard(): array
    {
        $totais = [];
        foreach (['Veiculo' => 'veiculos', 'Cliente' => 'clientes', 'Agencia' => 'agencias', 'Locacao' => 'locacoes'] as $tabela => $nome) {
            $totais[$nome] = (int)$this->umValor("SELECT COUNT(*) FROM $tabela");
        }
        $totais['recentes'] = $this->linhas('SELECT l.id_locacao, c.nome, v.placa, v.marca, v.nome AS veiculo_nome, l.data_retirada, l.valor_total FROM Locacao l JOIN Cliente c ON c.id_cliente=l.id_cliente JOIN Veiculo v ON v.id_veiculo=l.id_veiculo ORDER BY l.id_locacao DESC LIMIT 5');
        $totais['frotas'] = $this->linhas('SELECT f.id_frota, a.nome_agencia, f.quantidade_veiculos FROM Frota f JOIN Agencia a ON a.id_agencia=f.id_agencia ORDER BY a.nome_agencia, f.id_frota LIMIT 10');
        $totais['status_veiculos'] = $this->linhas('SELECT s.descricao, COUNT(v.id_veiculo) AS quantidade FROM Status s LEFT JOIN Veiculo v ON v.id_status=s.id_status GROUP BY s.id_status, s.descricao ORDER BY quantidade DESC, s.descricao');
        $totais['abertas'] = (int)$this->umValor('SELECT COUNT(*) FROM Locacao WHERE data_devolucao IS NULL');
        $totais['valor_locacoes'] = $this->umValor('SELECT COALESCE(SUM(valor_total),0) FROM Locacao');
        return $totais;
    }

    public function clientes(string $busca = '', int $pagina = 1): array
    {
        $where = $busca !== '' ? ' WHERE c.nome ILIKE :busca' : '';
        $params = $where ? [':busca' => '%' . $busca . '%'] : [];
        $total = (int)$this->umValor("SELECT COUNT(*) FROM Cliente c$where", $params);
        $rows = $this->pagina("SELECT c.*, CASE WHEN f.id_cliente IS NOT NULL THEN 'Física' WHEN j.id_cliente IS NOT NULL THEN 'Jurídica' ELSE 'Sem tipo' END AS tipo FROM Cliente c LEFT JOIN Fisica f ON f.id_cliente=c.id_cliente LEFT JOIN Juridica j ON j.id_cliente=c.id_cliente$where ORDER BY c.id_cliente DESC", $params, $pagina);
        return ['rows' => $rows, 'total' => $total, 'pagina' => max(1, $pagina)];
    }

    public function cliente(int $id): ?array
    {
        return $this->linha("SELECT c.*, f.cpf, f.rg, f.cnh, f.data_nascimento, j.cnpj, j.razao_social, j.inscricao_estadual, CASE WHEN f.id_cliente IS NOT NULL THEN 'fisica' WHEN j.id_cliente IS NOT NULL THEN 'juridica' ELSE '' END AS tipo FROM Cliente c LEFT JOIN Fisica f ON f.id_cliente=c.id_cliente LEFT JOIN Juridica j ON j.id_cliente=c.id_cliente WHERE c.id_cliente=:id", ['id' => $id]);
    }

    public function locacoes(array $filtros, int $pagina = 1): array
    {
        $where = []; $params = [];
        if (($filtros['busca'] ?? '') !== '') { $where[] = "concat_ws(' ', c.nome, v.placa, v.marca, v.nome) ILIKE :busca"; $params['busca'] = '%' . $filtros['busca'] . '%'; }
        if (($filtros['de'] ?? '') !== '') { $where[] = 'l.data_retirada >= :de'; $params['de'] = $filtros['de']; }
        if (($filtros['ate'] ?? '') !== '') { $where[] = 'l.data_retirada <= :ate'; $params['ate'] = $filtros['ate']; }
        $clausula = $where ? ' WHERE ' . implode(' AND ', $where) : '';
        $from = ' FROM Locacao l JOIN Cliente c ON c.id_cliente=l.id_cliente JOIN Veiculo v ON v.id_veiculo=l.id_veiculo JOIN Agencia a ON a.id_agencia=l.id_agencia';
        $total = (int)$this->umValor('SELECT COUNT(*)' . $from . $clausula, $params);
        $rows = $this->pagina('SELECT l.*, c.nome AS cliente_nome, v.placa, v.marca, v.nome AS veiculo_nome, a.nome_agencia' . $from . $clausula . ' ORDER BY l.id_locacao DESC', $params, $pagina);
        return ['rows' => $rows, 'total' => $total, 'pagina' => max(1, $pagina)];
    }

    public function locacao(int $id): ?array
    {
        return $this->linha('SELECT l.*, c.nome AS cliente_nome, v.placa, v.marca, v.nome AS veiculo_nome, v.quilometragem_atual, a.nome_agencia FROM Locacao l JOIN Cliente c ON c.id_cliente=l.id_cliente JOIN Veiculo v ON v.id_veiculo=l.id_veiculo JOIN Agencia a ON a.id_agencia=l.id_agencia WHERE l.id_locacao=:id', ['id' => $id]);
    }

    public function adicionaisLocacao(int $id): array
    {
        return $this->linhas('SELECT la.*, a.descricao_adicional FROM LocacaoAdicional la JOIN Adicional a ON a.id_adicional=la.id_adicional WHERE la.id_locacao=:id ORDER BY a.descricao_adicional', ['id' => $id]);
    }
    public function multasLocacao(int $id): array
    {
        return $this->linhas('SELECT * FROM Multas WHERE id_locacao=:id ORDER BY id_multa DESC', ['id' => $id]);
    }
    public function multas(int $pagina = 1): array
    {
        $total = (int)$this->umValor('SELECT COUNT(*) FROM Multas');
        $rows = $this->pagina('SELECT m.*, c.nome FROM Multas m JOIN Locacao l ON l.id_locacao=m.id_locacao JOIN Cliente c ON c.id_cliente=l.id_cliente ORDER BY m.id_multa DESC',[], $pagina);
        return ['rows'=>$rows,'total'=>$total,'pagina'=>max(1,$pagina)];
    }
    public function veiculosFrota(int $id): array
    {
        return $this->linhas('SELECT v.id_veiculo, v.placa, v.marca, v.nome, v.categoria, s.descricao AS status FROM Veiculo v JOIN Status s ON s.id_status=v.id_status WHERE v.id_frota=:id ORDER BY v.placa', ['id' => $id]);
    }

    public function gravarCliente(array $principal, string $tipo, array $especifico, ?int $id): int
    {
        $aninhada = $this->db->inTransaction();
        if ($aninhada) $this->db->exec('SAVEPOINT cliente_cadastro');
        else $this->db->beginTransaction();
        try {
            $id = $this->salvar('clientes_interno', $principal, $id);
            $tabela = $tipo === 'fisica' ? 'Fisica' : 'Juridica';
            $colunas = array_keys($especifico);
            if ($this->umValor("SELECT 1 FROM $tabela WHERE id_cliente=:id", ['id' => $id])) {
                $sets = implode(', ', array_map(fn($c) => "$c=:$c", $colunas));
                $this->executar("UPDATE $tabela SET $sets WHERE id_cliente=:id", $especifico + ['id' => $id]);
            } else {
                $this->executar("INSERT INTO $tabela (id_cliente, " . implode(', ', $colunas) . ") VALUES (:id, " . implode(', ', array_map(fn($c) => ":$c", $colunas)) . ')', $especifico + ['id' => $id]);
            }
            if ($aninhada) $this->db->exec('RELEASE SAVEPOINT cliente_cadastro');
            else $this->db->commit();
            return $id;
        } catch (\Throwable $e) {
            if ($aninhada) $this->db->exec('ROLLBACK TO SAVEPOINT cliente_cadastro');
            else $this->db->rollBack();
            throw $e;
        }
    }

    public function criarLocacao(array $dados): int
    {
        $colunas = array_keys($dados);
        $sql = 'INSERT INTO Locacao (' . implode(', ', $colunas) . ') VALUES (' . implode(', ', array_map(fn($c) => ":$c", $colunas)) . ') RETURNING id_locacao';
        return (int)$this->umValor($sql, $dados);
    }

    public function registrarDevolucao(int $id, array $dados): void
    {
        $this->executar('UPDATE Locacao SET data_devolucao=:data_devolucao, hora_devolucao=:hora_devolucao, quilometragem_devolucao=:quilometragem_devolucao WHERE id_locacao=:id', $dados + ['id' => $id]);
    }

    public function vincularAdicional(int $locacao, int $adicional, string $valor): void
    {
        $this->executar('INSERT INTO LocacaoAdicional (id_locacao,id_adicional,valor_negociado) VALUES (:l,:a,:v)', ['l'=>$locacao,'a'=>$adicional,'v'=>$valor]);
    }
    public function removerAdicional(int $locacao, int $adicional): void
    {
        $this->executar('DELETE FROM LocacaoAdicional WHERE id_locacao=:l AND id_adicional=:a', ['l'=>$locacao,'a'=>$adicional]);
    }
    public function criarMulta(int $locacao, array $dados): void
    {
        $this->executar('INSERT INTO Multas (id_locacao,descricao_multa,data_multa,valor_multa) VALUES (:l,:descricao_multa,:data_multa,:valor_multa)', $dados + ['l'=>$locacao]);
    }
    public function removerMulta(int $locacao, int $multa): void
    {
        $this->executar('DELETE FROM Multas WHERE id_locacao=:l AND id_multa=:m', ['l'=>$locacao,'m'=>$multa]);
    }
    public function executar(string $sql, array $params = []): void
    {
        $stmt = $this->db->prepare($sql); $stmt->execute($params);
    }

    public function linha(string $sql, array $params = []): ?array
    {
        $stmt = $this->db->prepare($sql); $stmt->execute($params);
        return $stmt->fetch() ?: null;
    }
    public function linhas(string $sql, array $params = []): array
    {
        $stmt = $this->db->prepare($sql); $stmt->execute($params);
        return $stmt->fetchAll();
    }
    public function umValor(string $sql, array $params = []): mixed
    {
        $stmt = $this->db->prepare($sql); $stmt->execute($params);
        return $stmt->fetchColumn();
    }
    private function pagina(string $sql, array $params, int $pagina): array
    {
        $stmt = $this->db->prepare($sql . ' LIMIT 20 OFFSET :offset');
        foreach ($params as $key => $value) $stmt->bindValue(':' . ltrim($key, ':'), $value);
        $stmt->bindValue(':offset', (max(1, $pagina) - 1) * 20, PDO::PARAM_INT);
        $stmt->execute(); return $stmt->fetchAll();
    }
    private function meta(string $entidade): array
    {
        if ($entidade === 'clientes_interno') return ['Cliente', 'id_cliente', 'Clientes', Catalogo::CLIENTE];
        return Catalogo::ENTIDADES[$entidade] ?? throw new InvalidArgumentException('Área inválida.');
    }
}

