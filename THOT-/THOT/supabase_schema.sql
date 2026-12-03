create table if not exists public.thot_state (
    id integer primary key check (id = 1),
    data jsonb not null,
    updated_at timestamptz not null default now()
);

alter table public.thot_state enable row level security;

revoke all on public.thot_state from anon, authenticated;
grant all on public.thot_state to service_role;
