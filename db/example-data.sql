-- Made-up data to work with. Never runs on the server.
INSERT INTO visits (at) SELECT now() - interval '1 hour' * n FROM generate_series(1, 100) AS n;
