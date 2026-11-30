-- ============================================================================
-- DMC Hub (สพม.สกลนคร) - Supabase Anonymous Event Log Schema
-- วิธีใช้: คัดลอก SQL นี้ไปวางใน Supabase Dashboard > SQL Editor แล้วกด Run
-- ============================================================================

create table if not exists public.dmc_event_logs (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  device_id text not null,
  session_id text not null,
  event_type text not null,
  event_target text,
  event_detail jsonb default '{}'::jsonb,
  os text,
  browser text,
  screen text,
  mode text default 'web',
  ip_address text,
  region text,
  isp text
);

-- If table already exists, ensure IP/Region/ISP columns are added:
alter table public.dmc_event_logs
  add column if not exists ip_address text,
  add column if not exists region text,
  add column if not exists isp text;

-- Indexes for fast Usage Analytics Dashboard queries
create index if not exists idx_dmc_event_logs_created_at
  on public.dmc_event_logs (created_at desc);

create index if not exists idx_dmc_event_logs_device_id
  on public.dmc_event_logs (device_id);

create index if not exists idx_dmc_event_logs_event_type
  on public.dmc_event_logs (event_type);

-- Enable Row Level Security (Append-Only for anon)
alter table public.dmc_event_logs enable row level security;

-- Grant explicit schema & table permissions to anon role
grant usage on schema public to anon;
grant insert, select on public.dmc_event_logs to anon;

-- Allow any visitor browser (anon) to INSERT new event logs
create policy "Allow anon insert event logs"
  on public.dmc_event_logs
  for insert
  to anon
  with check (true);

-- Allow Usage Analytics Dashboard (gated by SHA-256 Passcode in DMC Hub) to SELECT logs
create policy "Allow anon select event logs"
  on public.dmc_event_logs
  for select
  to anon
  using (true);

-- Note: No UPDATE or DELETE policies are created for anon, keeping logs append-only.
