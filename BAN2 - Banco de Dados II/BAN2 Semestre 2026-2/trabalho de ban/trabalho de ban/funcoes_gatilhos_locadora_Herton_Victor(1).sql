-- BAN2 - Locadora de Veiculos

-- REGRAS DE NEGOCIO:
-- 1. Cada locacao reserva o veiculo durante o intervalo
--    [data/hora de retirada, data/hora prevista de devolucao).
-- 2. Ao registrar a devolucao completa (data, hora e km), a quilometragem
--    do veiculo passa a ser o maior valor entre a atual e a devolvida.
-- 3. quantidade_veiculos representa o numero de registros de Veiculo
--    associados a cada Frota.
-- 4. valor_negociado de LocacaoAdicional e interpretado como preco diario
--    negociado para o adicional. Cobranca de no minimo 1 diaria e de
--    cada periodo de 24 horas iniciado. Uma devolucao tardia pode elevar
--    o numero de diarias, mas a antecipada nao reduz as diarias reservadas.
--    valor_total = diarias * valor_diaria + valor_adicionais + multas.

BEGIN;

-- 1) impedir locacoes sobrepostas
CREATE OR REPLACE FUNCTION fn_validar_disponibilidade_veiculo()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_inicio TIMESTAMP;
    v_fim TIMESTAMP;
BEGIN
    v_inicio := NEW.data_retirada + NEW.hora_retirada;
    v_fim := NEW.data_prevista_devolucao + NEW.hora_prevista_devolucao;

    IF v_fim <= v_inicio THEN
        RAISE EXCEPTION 'A devolucao prevista deve ser posterior a retirada.'
            USING ERRCODE = '23514';
    END IF;

    PERFORM 1
      FROM Veiculo
     WHERE id_veiculo = NEW.id_veiculo
       FOR UPDATE;

    IF EXISTS (
        SELECT 1
          FROM Locacao AS l
         WHERE l.id_veiculo = NEW.id_veiculo
           AND l.id_locacao IS DISTINCT FROM NEW.id_locacao
           AND tsrange(
                   l.data_retirada + l.hora_retirada,
                   l.data_prevista_devolucao + l.hora_prevista_devolucao,
                   '[)'
               ) && tsrange(v_inicio, v_fim, '[)')
    ) THEN
        RAISE EXCEPTION
            'Veiculo % ja possui locacao cadastrada no periodo solicitado.',
            NEW.id_veiculo
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validar_disponibilidade_veiculo ON Locacao;
CREATE TRIGGER trg_validar_disponibilidade_veiculo
BEFORE INSERT OR UPDATE OF
    id_veiculo, data_retirada, hora_retirada,
    data_prevista_devolucao, hora_prevista_devolucao
ON Locacao
FOR EACH ROW
EXECUTE FUNCTION fn_validar_disponibilidade_veiculo();


-- 2) atualizar quilometragem na devolucao
CREATE OR REPLACE FUNCTION fn_atualizar_quilometragem_veiculo()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_retirada TIMESTAMP;
    v_devolucao TIMESTAMP;
BEGIN
    IF NEW.data_devolucao IS NULL AND NEW.hora_devolucao IS NULL THEN
        IF NEW.quilometragem_devolucao IS NOT NULL THEN
            RAISE EXCEPTION
                'Informe data e hora da devolucao antes de informar a quilometragem de devolucao.'
                USING ERRCODE = '23514';
        END IF;
        RETURN NULL; 
    END IF;

    IF NEW.data_devolucao IS NULL
       OR NEW.hora_devolucao IS NULL
       OR NEW.quilometragem_devolucao IS NULL THEN
        RAISE EXCEPTION
            'A devolucao exige data, hora e quilometragem preenchidas.'
            USING ERRCODE = '23514';
    END IF;

    v_retirada := NEW.data_retirada + NEW.hora_retirada;
    v_devolucao := NEW.data_devolucao + NEW.hora_devolucao;

    IF v_devolucao < v_retirada THEN
        RAISE EXCEPTION 'A devolucao nao pode acontecer antes da retirada.'
            USING ERRCODE = '23514';
    END IF;

    IF NEW.quilometragem_retirada < 0
       OR NEW.quilometragem_devolucao < NEW.quilometragem_retirada THEN
        RAISE EXCEPTION
            'Quilometragem devolvida (%) deve ser maior ou igual a da retirada (%).',
            NEW.quilometragem_devolucao, NEW.quilometragem_retirada
            USING ERRCODE = '23514';
    END IF;

    UPDATE Veiculo
       SET quilometragem_atual = GREATEST(
           quilometragem_atual, NEW.quilometragem_devolucao
       )
     WHERE id_veiculo = NEW.id_veiculo
       AND quilometragem_atual < NEW.quilometragem_devolucao;

    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_atualizar_quilometragem_veiculo ON Locacao;
CREATE TRIGGER trg_atualizar_quilometragem_veiculo
AFTER INSERT OR UPDATE OF
    data_devolucao, hora_devolucao, quilometragem_devolucao,
    quilometragem_retirada, id_veiculo
ON Locacao
FOR EACH ROW
EXECUTE FUNCTION fn_atualizar_quilometragem_veiculo();


-- 3) atualizar quantidade de veiculos por frota
CREATE OR REPLACE FUNCTION fn_atualizar_quantidade_frota()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE Frota
           SET quantidade_veiculos = quantidade_veiculos + 1
         WHERE id_frota = NEW.id_frota;
        RETURN NULL;

    ELSIF TG_OP = 'DELETE' THEN
        UPDATE Frota
           SET quantidade_veiculos = quantidade_veiculos - 1
         WHERE id_frota = OLD.id_frota;
        RETURN NULL;

    ELSIF TG_OP = 'UPDATE'
          AND OLD.id_frota IS DISTINCT FROM NEW.id_frota THEN
        PERFORM 1
          FROM Frota
         WHERE id_frota IN (OLD.id_frota, NEW.id_frota)
         ORDER BY id_frota
         FOR NO KEY UPDATE;

        UPDATE Frota
           SET quantidade_veiculos = quantidade_veiculos - 1
         WHERE id_frota = OLD.id_frota;

        UPDATE Frota
           SET quantidade_veiculos = quantidade_veiculos + 1
         WHERE id_frota = NEW.id_frota;
    END IF;

    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_atualizar_quantidade_frota ON Veiculo;
CREATE TRIGGER trg_atualizar_quantidade_frota
AFTER INSERT OR UPDATE OF id_frota OR DELETE
ON Veiculo
FOR EACH ROW
EXECUTE FUNCTION fn_atualizar_quantidade_frota();

UPDATE Frota AS f
   SET quantidade_veiculos = (
       SELECT COUNT(*)
         FROM Veiculo AS v
        WHERE v.id_frota = f.id_frota
   );


-- 4)calcular o valor total da locacao
CREATE OR REPLACE FUNCTION fn_calcular_valor_locacao(p_id_locacao INTEGER)
RETURNS VOID
LANGUAGE plpgsql
AS $$
DECLARE
    v_locacao Locacao%ROWTYPE;
    v_inicio TIMESTAMP;
    v_fim TIMESTAMP;
    v_diarias INTEGER;
    v_soma_adicionais NUMERIC(12, 2);
    v_soma_multas NUMERIC(12, 2);
    v_total NUMERIC(12, 2);
BEGIN
    SELECT *
      INTO v_locacao
      FROM Locacao
     WHERE id_locacao = p_id_locacao
     FOR NO KEY UPDATE;

    IF NOT FOUND THEN
        RETURN;
    END IF;

    IF v_locacao.valor_diaria < 0 THEN
        RAISE EXCEPTION 'O valor da diaria nao pode ser negativo.'
            USING ERRCODE = '23514';
    END IF;

    IF EXISTS (
        SELECT 1 FROM LocacaoAdicional
         WHERE id_locacao = p_id_locacao AND valor_negociado < 0
    ) THEN
        RAISE EXCEPTION 'O valor negociado do adicional nao pode ser negativo.'
            USING ERRCODE = '23514';
    END IF;

    IF EXISTS (
        SELECT 1 FROM Multas
         WHERE id_locacao = p_id_locacao AND valor_multa < 0
    ) THEN
        RAISE EXCEPTION 'O valor da multa nao pode ser negativo.'
            USING ERRCODE = '23514';
    END IF;

    v_inicio := v_locacao.data_retirada + v_locacao.hora_retirada;
    v_fim := v_locacao.data_prevista_devolucao
           + v_locacao.hora_prevista_devolucao;

    IF v_locacao.data_devolucao IS NOT NULL
       AND v_locacao.hora_devolucao IS NOT NULL THEN
        v_fim := GREATEST(
            v_fim,
            v_locacao.data_devolucao + v_locacao.hora_devolucao
        );
    END IF;

    IF v_fim <= v_inicio THEN
        RAISE EXCEPTION 'Periodo invalido para calculo do valor da locacao.'
            USING ERRCODE = '23514';
    END IF;

    v_diarias := GREATEST(
        1,
        CEIL(EXTRACT(EPOCH FROM (v_fim - v_inicio)) / 86400.0)::INTEGER
    );

    SELECT COALESCE(SUM(valor_negociado), 0) * v_diarias
      INTO v_soma_adicionais
      FROM LocacaoAdicional
     WHERE id_locacao = p_id_locacao;

    SELECT COALESCE(SUM(valor_multa), 0)
      INTO v_soma_multas
      FROM Multas
     WHERE id_locacao = p_id_locacao;

    v_total := v_diarias * v_locacao.valor_diaria
             + v_soma_adicionais
             + v_soma_multas;

    UPDATE Locacao
       SET valor_adicionais = v_soma_adicionais,
           valor_total = v_total
     WHERE id_locacao = p_id_locacao
       AND (
           valor_adicionais IS DISTINCT FROM v_soma_adicionais
           OR valor_total IS DISTINCT FROM v_total
       );
END;
$$;

CREATE OR REPLACE FUNCTION fn_disparar_calculo_locacao()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_TABLE_NAME = 'locacao' THEN
        PERFORM fn_calcular_valor_locacao(NEW.id_locacao);

    ELSIF TG_OP = 'DELETE' THEN
        PERFORM fn_calcular_valor_locacao(OLD.id_locacao);

    ELSIF TG_OP = 'UPDATE' AND OLD.id_locacao <> NEW.id_locacao THEN
        PERFORM fn_calcular_valor_locacao(OLD.id_locacao);
        PERFORM fn_calcular_valor_locacao(NEW.id_locacao);

    ELSE
        PERFORM fn_calcular_valor_locacao(NEW.id_locacao);
    END IF;

    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_recalcular_valor_locacao ON Locacao;
CREATE TRIGGER trg_recalcular_valor_locacao
AFTER INSERT OR UPDATE OF
    data_retirada, hora_retirada,
    data_prevista_devolucao, hora_prevista_devolucao,
    data_devolucao, hora_devolucao, valor_diaria
ON Locacao
FOR EACH ROW
EXECUTE FUNCTION fn_disparar_calculo_locacao();

DROP TRIGGER IF EXISTS trg_recalcular_valor_adicionais ON LocacaoAdicional;
CREATE TRIGGER trg_recalcular_valor_adicionais
AFTER INSERT OR UPDATE OR DELETE
ON LocacaoAdicional
FOR EACH ROW
EXECUTE FUNCTION fn_disparar_calculo_locacao();

DROP TRIGGER IF EXISTS trg_recalcular_valor_multas ON Multas;
CREATE TRIGGER trg_recalcular_valor_multas
AFTER INSERT OR UPDATE OR DELETE
ON Multas
FOR EACH ROW
EXECUTE FUNCTION fn_disparar_calculo_locacao();

DO $$
DECLARE
    v_id INTEGER;
BEGIN
    FOR v_id IN SELECT id_locacao FROM Locacao ORDER BY id_locacao LOOP
        PERFORM fn_calcular_valor_locacao(v_id);
    END LOOP;
END;
$$;

COMMIT;
