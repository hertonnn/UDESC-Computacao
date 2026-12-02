<?php
declare(strict_types=1);
namespace App\Domain;

final class Catalogo
{
    // Somente identificadores definidos aqui podem compor consultas SQL.
    public const ENTIDADES = [
        'agencias' => ['Agencia', 'id_agencia', 'Agências', [
            'cod_agencia' => ['Código', 'text', true], 'nome_agencia' => ['Nome', 'text', true],
            'cidade' => ['Cidade', 'text', true], 'endereco' => ['Endereço', 'text', true],
            'telefone_agencia' => ['Telefone', 'text', true],
        ]],
        'frotas' => ['Frota', 'id_frota', 'Frotas', [
            'id_agencia' => ['Agência', 'agencias', true],
        ]],
        'veiculos' => ['Veiculo', 'id_veiculo', 'Veículos', [
            'placa' => ['Placa', 'text', true], 'marca' => ['Marca', 'text', true],
            'nome' => ['Modelo / nome', 'text', true],
            'cor' => ['Cor', 'text', true], 'ano_fabricacao' => ['Ano de fabricação', 'number', true],
            'capacidade_passageiros' => ['Passageiros', 'number', true],
            'tipo_combustivel' => ['Combustível', 'text', true], 'categoria' => ['Categoria', 'text', true],
            'quilometragem_atual' => ['Quilometragem atual', 'number', true],
            'id_status' => ['Status', 'status', true], 'id_agencia' => ['Agência', 'agencias', true],
            'id_frota' => ['Frota', 'frotas', true],
        ]],
        'adicionais' => ['Adicional', 'id_adicional', 'Adicionais', [
            'descricao_adicional' => ['Descrição', 'text', true], 'valor_diaria' => ['Valor da diária', 'money', true],
        ]],
        'manutencoes' => ['Manutencao', 'id_manutencao', 'Manutenções', [
            'data_manutencao' => ['Data', 'date', true], 'tipo_manutencao' => ['Tipo', 'text', true],
            'custo_manutencao' => ['Custo', 'money', true], 'descricao_servicos' => ['Serviços', 'text', true],
            'quilometragem_entrada' => ['Km de entrada', 'number', true],
            'quilometragem_saida' => ['Km de saída', 'number', true], 'id_veiculo' => ['Veículo', 'veiculos', true],
        ]],
        'status' => ['Status', 'id_status', 'Status', [
            'descricao' => ['Descrição', 'text', true],
        ]],
    ];

    public const LOCACAO = [
        'id_cliente' => ['Cliente', 'clientes', true], 'id_veiculo' => ['Veículo', 'veiculos', true],
        'id_agencia' => ['Agência', 'agencias', true], 'data_retirada' => ['Data de retirada', 'date', true],
        'hora_retirada' => ['Hora de retirada', 'time', true],
        'data_prevista_devolucao' => ['Data prevista de devolução', 'date', true],
        'hora_prevista_devolucao' => ['Hora prevista de devolução', 'time', true],
        'valor_diaria' => ['Valor da diária', 'money', true],
        'quilometragem_retirada' => ['Km de retirada', 'number', true],
        'franquia_quilometragem' => ['Franquia de km', 'number', true],
        'local_retirada' => ['Local de retirada', 'text', true],
        'local_devolucao' => ['Local de devolução', 'text', true],
    ];

    public const CLIENTE = [
        'nome' => ['Nome', 'text', true], 'endereco' => ['Endereço', 'text', true],
        'email' => ['E-mail', 'email', true], 'telefone' => ['Telefone', 'text', true],
    ];
    public const FISICA = [
        'cpf' => ['CPF', 'text', true], 'rg' => ['RG', 'text', true],
        'cnh' => ['CNH', 'text', true], 'data_nascimento' => ['Data de nascimento', 'date', true],
    ];
    public const JURIDICA = [
        'cnpj' => ['CNPJ', 'text', true], 'razao_social' => ['Razão social', 'text', true],
        'inscricao_estadual' => ['Inscrição estadual', 'text', true],
    ];
}

