-- Atualização idempotente para bancos criados antes do campo nome.
BEGIN;
ALTER TABLE Veiculo ADD COLUMN IF NOT EXISTS nome VARCHAR(128);
UPDATE Veiculo
SET nome = 'Modelo não informado'
WHERE nome IS NULL OR btrim(nome) = '';
ALTER TABLE Veiculo ALTER COLUMN nome SET NOT NULL;
COMMIT;
