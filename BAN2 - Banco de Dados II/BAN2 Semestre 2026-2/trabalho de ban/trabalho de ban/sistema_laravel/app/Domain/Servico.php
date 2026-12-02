<?php
declare(strict_types=1);
namespace App\Domain;

use DateTimeImmutable;
use DomainException;
use PDOException;

final class Servico
{
    public function __construct(private Repositorio $repo) {}

    public function salvarCadastro(string $entidade, array $entrada, ?int $id): int
    {
        $campos = Catalogo::ENTIDADES[$entidade][3] ?? throw new DomainException('Cadastro inválido.');
        $dados = $this->validarCampos($campos, $entrada);
        if ($entidade === 'veiculos') {
            $frota = $this->repo->encontrar('frotas', (int)$dados['id_frota']);
            if (!$frota || (int)$frota['id_agencia'] !== (int)$dados['id_agencia']) throw new DomainException('A frota deve pertencer à agência do veículo.');
            if ($id !== null) {
                $atual = $this->repo->encontrar('veiculos', $id) ?? throw new DomainException('Veículo não encontrado.');
                if ((int)$dados['quilometragem_atual'] < (int)$atual['quilometragem_atual']) throw new DomainException('O km atual do veículo não pode diminuir.');
            }
            if ((int)$dados['ano_fabricacao'] < 1900 || (int)$dados['ano_fabricacao'] > (int)date('Y') + 1) throw new DomainException('Ano de fabricação inválido.');
            if ((int)$dados['capacidade_passageiros'] < 1) throw new DomainException('Informe pelo menos um passageiro.');
        }
        if ($entidade === 'frotas') {
            if (!$this->repo->encontrar('agencias', (int)$dados['id_agencia'])) throw new DomainException('Agência inválida.');
            if ($id !== null) {
                $atual = $this->repo->encontrar('frotas', $id) ?? throw new DomainException('Frota não encontrada.');
                if ((int)$atual['id_agencia'] !== (int)$dados['id_agencia'] && $this->repo->veiculosFrota($id)) throw new DomainException('Transfira os veículos antes de mudar a agência da frota.');
            }
        }
        if ($entidade === 'manutencoes' && (int)$dados['quilometragem_saida'] < (int)$dados['quilometragem_entrada']) throw new DomainException('Km de saída menor que a entrada.');
        return $this->repo->salvar($entidade, $dados, $id);
    }

    public function salvarCliente(array $entrada, ?int $id): int
    {
        $tipo = $entrada['tipo'] ?? '';
        if (!in_array($tipo, ['fisica','juridica'], true)) throw new DomainException('Selecione o tipo de cliente.');
        if ($id !== null) {
            $anterior = $this->repo->cliente($id);
            if (!$anterior) throw new DomainException('Cliente não encontrado.');
            if ($anterior['tipo'] !== $tipo) throw new DomainException('O tipo de cliente não pode ser alterado após o cadastro.');
        }
        $principal = $this->validarCampos(Catalogo::CLIENTE, $entrada);
        $especifico = $this->validarCampos($tipo === 'fisica' ? Catalogo::FISICA : Catalogo::JURIDICA, $entrada);
        return $this->repo->gravarCliente($principal, $tipo, $especifico, $id);
    }

    public function criarLocacao(array $entrada): int
    {
        $dados = $this->validarCampos(Catalogo::LOCACAO, $entrada);
        $inicio = $this->dataHora($dados['data_retirada'], $dados['hora_retirada']);
        $fim = $this->dataHora($dados['data_prevista_devolucao'], $dados['hora_prevista_devolucao']);
        if ($fim <= $inicio) throw new DomainException('A devolução prevista deve ser posterior à retirada.');
        if (!$this->repo->cliente((int)$dados['id_cliente'])) throw new DomainException('Cliente inválido.');
        $veiculo = $this->repo->encontrar('veiculos', (int)$dados['id_veiculo']);
        if (!$veiculo) throw new DomainException('Veículo inválido.');
        if ((int)$dados['quilometragem_retirada'] < (int)$veiculo['quilometragem_atual']) throw new DomainException('O km de retirada não pode ser menor que o km atual do veículo.');
        if (!$this->repo->encontrar('agencias', (int)$dados['id_agencia'])) throw new DomainException('Agência inválida.');
        // O gatilho PostgreSQL faz a validação definitiva de períodos simultâneos.
        return $this->repo->criarLocacao($dados);
    }

    public function devolver(int $id, array $entrada): void
    {
        $locacao = $this->repo->locacao($id) ?? throw new DomainException('Locação não encontrada.');
        if ($locacao['data_devolucao'] !== null) throw new DomainException('Esta locação já foi devolvida.');
        $dados = $this->validarCampos([
            'data_devolucao' => ['Data', 'date', true], 'hora_devolucao' => ['Hora', 'time', true],
            'quilometragem_devolucao' => ['Quilometragem', 'number', true],
        ], $entrada);
        if ($this->dataHora($dados['data_devolucao'], $dados['hora_devolucao']) < $this->dataHora($locacao['data_retirada'], $locacao['hora_retirada'])) throw new DomainException('A devolução não pode ocorrer antes da retirada.');
        if ((int)$dados['quilometragem_devolucao'] < (int)$locacao['quilometragem_retirada']) throw new DomainException('Km de devolução menor que o de retirada.');
        $this->repo->registrarDevolucao($id, $dados);
    }

    public function adicionarAdicional(int $id, array $entrada): void
    {
        $this->exigirLocacao($id);
        $adicional = (int)($entrada['id_adicional'] ?? 0);
        if (!$this->repo->encontrar('adicionais', $adicional)) throw new DomainException('Adicional inválido.');
        $valor = $this->valorMonetario($entrada['valor_negociado'] ?? null);
        $this->repo->vincularAdicional($id, $adicional, $valor);
    }
    public function removerAdicional(int $id, int $adicional): void
    {
        $this->exigirLocacao($id); $this->repo->removerAdicional($id, $adicional);
    }
    public function adicionarMulta(int $id, array $entrada): void
    {
        $this->exigirLocacao($id);
        $dados = $this->validarCampos([
            'descricao_multa' => ['Descrição', 'text', true], 'data_multa' => ['Data', 'date', true],
            'valor_multa' => ['Valor', 'money', true],
        ], $entrada);
        $this->repo->criarMulta($id, $dados);
    }
    public function removerMulta(int $id, int $multa): void
    {
        $this->exigirLocacao($id); $this->repo->removerMulta($id, $multa);
    }

    public function validarCampos(array $campos, array $entrada): array
    {
        $dados = [];
        foreach ($campos as $nome => [$rotulo, $tipo, $obrigatorio]) {
            $valor = trim((string)($entrada[$nome] ?? ''));
            if ($obrigatorio && $valor === '') throw new DomainException("Preencha: $rotulo.");
            if ($tipo === 'email' && !filter_var($valor, FILTER_VALIDATE_EMAIL)) throw new DomainException('E-mail inválido.');
            if ($tipo === 'date') {
                $data = DateTimeImmutable::createFromFormat('!Y-m-d', $valor);
                if (!$data || $data->format('Y-m-d') !== $valor) throw new DomainException("Data inválida: $rotulo.");
            }
            if ($tipo === 'time' && !preg_match('/^([01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$/', $valor)) throw new DomainException("Hora inválida: $rotulo.");
            if ($tipo === 'number' || isset(Catalogo::ENTIDADES[$tipo]) || $tipo === 'clientes') {
                if (!preg_match('/^\d+$/', $valor)) throw new DomainException("Número inválido: $rotulo.");
                if ($tipo !== 'number' && (int)$valor < 1) throw new DomainException("Selecione: $rotulo.");
            }
            if ($tipo === 'money') $valor = $this->valorMonetario($valor);
            $dados[$nome] = $valor;
        }
        return $dados;
    }

    private function valorMonetario(?string $valor): string
    {
        $valor = trim((string)$valor);
        if (!preg_match('/^\d+(?:[.,]\d{1,2})?$/', $valor)) throw new DomainException('Informe um valor monetário válido e não negativo.');
        return str_replace(',', '.', $valor);
    }
    private function dataHora(string $data, string $hora): DateTimeImmutable
    {
        return new DateTimeImmutable($data . ' ' . $hora);
    }
    private function exigirLocacao(int $id): void
    {
        if (!$this->repo->locacao($id)) throw new DomainException('Locação não encontrada.');
    }
    public static function mensagemErro(\Throwable $e): string
    {
        if ($e instanceof DomainException) return $e->getMessage();
        if ($e instanceof PDOException) {
            $estado = $e->errorInfo[0] ?? $e->getCode();
            if ($estado === '23505') return 'Já existe um registro com esse identificador (placa, documento, código ou adicional).';
            if ($estado === '23503') return 'O registro informado não existe ou está em uso por outro cadastro.';
            if ($estado === '23514') return str_contains(strtolower($e->getMessage()), 'possui locacao')
                ? 'Veículo indisponível no período solicitado.' : 'Os dados foram recusados por uma regra do banco. Confira datas, valores e quilometragem.';
            if ($estado === '23502' || $estado === '22001' || $estado === '22003') return 'Confira os campos obrigatórios, os tamanhos e os valores informados.';
        }
        return 'Não foi possível concluir a operação. Confira os dados e tente novamente.';
    }
}

