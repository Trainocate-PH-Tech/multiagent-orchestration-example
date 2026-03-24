CREATE TABLE portfolio (
    user_id TEXT,
    asset TEXT,
    sector TEXT,
    value NUMERIC
);

INSERT INTO portfolio VALUES
('user_1', 'AAPL', 'tech', 50000),
('user_1', 'MSFT', 'tech', 30000),
('user_1', 'XOM', 'energy', 20000);
