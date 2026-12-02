-- Tipos compostos e enumerações
CREATE TYPE tipo_sexo AS ENUM ('M', 'F', 'Indefinido');

CREATE TYPE filiacao_tipo AS (
    nome_pai VARCHAR(100),
    nome_mae VARCHAR(100)
);

-- Tabela Veterinário (utiliza array para o campo multivalorado "Convênio")
CREATE TABLE Veterinario (
    crm VARCHAR(20) PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    convenios VARCHAR[] 
);

-- Tabela Animal (Superclasse)
CREATE TABLE Animal (
    identificacao INT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    raca VARCHAR(50),
    sexo tipo_sexo
);

-- Especialização de Animal: Matriz
CREATE TABLE Matriz (
    PRIMARY KEY (identificacao)
) INHERITS (Animal);

-- Especialização de Animal: Reprodutor
CREATE TABLE Reprodutor (
    PRIMARY KEY (identificacao)
) INHERITS (Animal);

-- Relacionamento N:M entre Matriz e Reprodutor
CREATE TABLE Cobertura (
    id_matriz INT REFERENCES Matriz(identificacao),
    id_reprodutor INT REFERENCES Reprodutor(identificacao),
    data_cobertura DATE,
    PRIMARY KEY (id_matriz, id_reprodutor, data_cobertura)
);

-- Especialização de Reprodutor: Adquirido (utiliza tipo composto para "Nome Pai" e "Nome Mãe")
CREATE TABLE Adquirido (
    filiacao filiacao_tipo,
    valor NUMERIC(10, 2),
    PRIMARY KEY (identificacao)
) INHERITS (Reprodutor);

-- Especialização de Reprodutor: Cria
CREATE TABLE Cria (
    data_desmame DATE,
    PRIMARY KEY (identificacao)
) INHERITS (Reprodutor);

-- Agregação / Relacionamento Consulta (entre Veterinário e Animal)
CREATE TABLE Consulta (
    id_consulta SERIAL PRIMARY KEY,
    crm_vet VARCHAR(20) REFERENCES Veterinario(crm),
    id_animal INT REFERENCES Animal(identificacao),
    data_consulta DATE,
    resultado TEXT
);

-- Relacionamento de Sequência (Auto-relacionamento N:M de Consultas)
CREATE TABLE Sequencia_Consulta (
    id_consulta_origem INT REFERENCES Consulta(id_consulta),
    id_consulta_destino INT REFERENCES Consulta(id_consulta),
    PRIMARY KEY (id_consulta_origem, id_consulta_destino)
);

-- Tabela Tratamento (Relacionamento de Consequência 1:N a partir da Consulta)
CREATE TABLE Tratamento (
    id_consulta INT REFERENCES Consulta(id_consulta),
    data_tratamento DATE,
    descricao TEXT,
    PRIMARY KEY (id_consulta, data_tratamento)
);