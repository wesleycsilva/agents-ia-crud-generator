-- Script de inicialização do banco de dados para o sistema de geração de CRUD
-- Este arquivo é executado automaticamente quando o container PostgreSQL é criado

-- Criar schema se não existir
CREATE SCHEMA IF NOT EXISTS public;

-- Tabela de exemplo: usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    data_nascimento DATE,
    ativo BOOLEAN DEFAULT TRUE,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de exemplo: produtos
CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    descricao TEXT,
    preco DECIMAL(10,2) NOT NULL,
    estoque INTEGER DEFAULT 0,
    categoria VARCHAR(50),
    ativo BOOLEAN DEFAULT TRUE,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de exemplo: pedidos
CREATE TABLE IF NOT EXISTS pedidos (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id),
    data_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pendente',
    valor_total DECIMAL(10,2) DEFAULT 0,
    observacoes TEXT
);

-- Tabela de exemplo: itens do pedido
CREATE TABLE IF NOT EXISTS itens_pedido (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER REFERENCES pedidos(id),
    produto_id INTEGER REFERENCES produtos(id),
    quantidade INTEGER NOT NULL,
    preco_unitario DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) GENERATED ALWAYS AS (quantidade * preco_unitario) STORED
);

-- Inserir dados de exemplo
INSERT INTO usuarios (nome, email, telefone, data_nascimento) VALUES 
('João Silva', 'joao@email.com', '(11) 99999-9999', '1990-05-15'),
('Maria Santos', 'maria@email.com', '(11) 88888-8888', '1985-12-03'),
('Pedro Oliveira', 'pedro@email.com', '(11) 77777-7777', '1992-08-20'),
('Ana Costa', 'ana@email.com', '(11) 66666-6666', '1988-03-10'),
('Carlos Lima', 'carlos@email.com', '(11) 55555-5555', '1995-11-25');

INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES 
('Notebook Dell', 'Notebook Dell Inspiron 15 3000', 2500.00, 10, 'Informática'),
('Smartphone Samsung', 'Galaxy A54 5G 128GB', 1200.00, 25, 'Celulares'),
('Mesa de Escritório', 'Mesa de madeira 120x60cm', 350.00, 5, 'Móveis'),
('Cadeira Gamer', 'Cadeira gamer com apoio lombar', 450.00, 8, 'Móveis'),
('Monitor LG', 'Monitor 24" Full HD', 600.00, 15, 'Informática');

INSERT INTO pedidos (usuario_id, status, valor_total, observacoes) VALUES 
(1, 'concluido', 3700.00, 'Pedido urgente'),
(2, 'pendente', 1200.00, 'Aguardando pagamento'),
(3, 'processando', 800.00, 'Em separação'),
(4, 'concluido', 450.00, 'Entregue'),
(5, 'cancelado', 0.00, 'Cliente desistiu');

INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES 
(1, 1, 1, 2500.00),
(1, 5, 2, 600.00),
(2, 2, 1, 1200.00),
(3, 3, 1, 350.00),
(3, 4, 1, 450.00),
(4, 4, 1, 450.00);

-- Criar índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email);
CREATE INDEX IF NOT EXISTS idx_produtos_categoria ON produtos(categoria);
CREATE INDEX IF NOT EXISTS idx_pedidos_usuario ON pedidos(usuario_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_status ON pedidos(status);
CREATE INDEX IF NOT EXISTS idx_itens_pedido_pedido ON itens_pedido(pedido_id);
CREATE INDEX IF NOT EXISTS idx_itens_pedido_produto ON itens_pedido(produto_id);

-- Comentários nas tabelas
COMMENT ON TABLE usuarios IS 'Tabela de usuários do sistema';
COMMENT ON TABLE produtos IS 'Catálogo de produtos';
COMMENT ON TABLE pedidos IS 'Pedidos realizados pelos usuários';
COMMENT ON TABLE itens_pedido IS 'Itens que compõem cada pedido';

-- Comentários nas colunas principais
COMMENT ON COLUMN usuarios.email IS 'Email único do usuário';
COMMENT ON COLUMN produtos.preco IS 'Preço do produto em reais';
COMMENT ON COLUMN pedidos.status IS 'Status do pedido: pendente, processando, concluido, cancelado';
COMMENT ON COLUMN itens_pedido.subtotal IS 'Subtotal calculado automaticamente';
