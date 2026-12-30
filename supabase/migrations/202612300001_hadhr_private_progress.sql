-- Private, user-owned progress snapshots. No public reads or analytics.
create table public.hadhr_progress (
  user_id uuid primary key references auth.users(id) on delete cascade,
  revision bigint not null default 1 check (revision > 0),
  generation integer not null default 1 check (generation > 0),
  snapshot jsonb not null default '{"version":1,"listened":{},"read":{},"ranges":{},"readChanged":{},"resume":null}'::jsonb,
  updated_at timestamptz not null default now(),
  constraint hadhr_snapshot_valid check (
    jsonb_typeof(snapshot)='object' and snapshot->>'version'='1'
    and octet_length(snapshot::text) <= 2000000
  )
);
alter table public.hadhr_progress enable row level security;
revoke all on public.hadhr_progress from anon, public;
grant select,insert,update on public.hadhr_progress to authenticated;
create policy "read own progress" on public.hadhr_progress for select to authenticated using ((select auth.uid())=user_id);
create policy "insert own progress" on public.hadhr_progress for insert to authenticated with check ((select auth.uid())=user_id);
create policy "update own progress" on public.hadhr_progress for update to authenticated using ((select auth.uid())=user_id) with check ((select auth.uid())=user_id);
