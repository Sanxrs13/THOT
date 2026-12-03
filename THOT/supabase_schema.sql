create table if not exists public.thot_state (
    id integer primary key check (id = 1),
    data jsonb not null,
    updated_at timestamptz not null default now()
);

create or replace function public.thot_state_actualizar_fecha()
returns trigger language plpgsql as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists thot_state_actualizar_fecha on public.thot_state;
create trigger thot_state_actualizar_fecha
before update on public.thot_state
for each row execute function public.thot_state_actualizar_fecha();

alter table public.thot_state enable row level security;

revoke all on public.thot_state from anon, authenticated;
grant all on public.thot_state to service_role;
