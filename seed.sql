-- Sample data. All people are made up.
-- Dates are relative to now() so the queries always return something.

INSERT INTO customers (full_name, email) VALUES
    ('Tariro Example', 'tariro@example.com'),   -- id 1
    ('Farai Sample',   'farai@example.com'),    -- id 2
    ('Rudo Test',      'rudo@example.com'),     -- id 3
    ('Tendai Demo',    'tendai@example.com');   -- id 4, never sends a transfer

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Recipient One',   '+263000000001'),    -- id 1
    (1, 'Recipient Two',   '+263000000002'),    -- id 2
    (2, 'Recipient Three', '+263000000003'),    -- id 3
    (3, 'Recipient Four',  '+263000000004'),    -- id 4
    (4, 'Recipient Five',  '+263000000005');    -- id 5

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1, 100.00,  3.00,  103.00, 'PAID',      date_trunc('month', now()) + interval '1 hour'),
    (1, 2, 250.00,  7.50,  257.50, 'PAID',      date_trunc('month', now()) + interval '2 hours'),
    (1, 1,  50.00,  2.00,   52.00, 'PENDING',   now() - interval '3 hours'),
    (1, 2,  20.00,  2.00,   22.00, 'PENDING',   now() - interval '10 minutes'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',     date_trunc('month', now()) + interval '3 hours'),
    (2, 3,  75.00,  2.25,   77.25, 'FAILED',    now() - interval '2 days'),
    (2, 3, 300.00,  9.00,  309.00, 'PENDING',   now() - interval '1 day'),
    (3, 4,  10.00,  2.00,   12.00, 'CANCELLED', now() - interval '5 days'),
    (3, 4, 400.00, 12.00,  412.00, 'PAID',      date_trunc('month', now()) + interval '4 hours'),
    (3, 4, 500.00, 15.00,  515.00, 'PAID',      now() - interval '40 days'),
    (3, 4,  66.67,  2.00,   68.67, 'PENDING',   now() - interval '2 hours');
