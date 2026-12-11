BEGIN;

CREATE ROLE backtest_presets_app NOLOGIN;

CREATE SEQUENCE public.backtest_preset_revision AS bigint;

CREATE TABLE public.backtest_presets (
    owner_id text NOT NULL,
    name text NOT NULL CHECK (char_length(name) BETWEEN 1 AND 80),
    settings jsonb NOT NULL CHECK (jsonb_typeof(settings) = 'object'),
    revision bigint NOT NULL DEFAULT nextval('public.backtest_preset_revision'),
    PRIMARY KEY (owner_id, name)
);

ALTER SEQUENCE public.backtest_preset_revision OWNED BY public.backtest_presets.revision;
ALTER TABLE public.backtest_presets ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.backtest_presets FROM PUBLIC, anon, authenticated, service_role;
REVOKE ALL ON SEQUENCE public.backtest_preset_revision FROM PUBLIC, anon, authenticated, service_role;
GRANT USAGE ON SCHEMA public TO backtest_presets_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.backtest_presets TO backtest_presets_app;
GRANT USAGE ON SEQUENCE public.backtest_preset_revision TO backtest_presets_app;
CREATE POLICY preset_owner ON public.backtest_presets TO backtest_presets_app
    USING (owner_id = current_setting('backtest.owner_id', true))
    WITH CHECK (owner_id = current_setting('backtest.owner_id', true));

COMMIT;
