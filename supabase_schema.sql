-- Nassau Candy Cloud Computing Project
-- Run this script once in Supabase Dashboard > SQL Editor.

create table if not exists public.shipment_records (
    row_id bigint primary key,
    payload jsonb not null,
    created_at timestamptz not null default now()
);

-- This demo uses the public/publishable key from the server-side Streamlit app.
-- RLS limits anonymous users to reading and inserting public shipment demo data.
alter table public.shipment_records enable row level security;

grant select, insert on table public.shipment_records to anon;

drop policy if exists "Public can read shipment demo data" on public.shipment_records;
create policy "Public can read shipment demo data"
on public.shipment_records
for select
to anon
using (true);

drop policy if exists "Public can add shipment demo data" on public.shipment_records;
create policy "Public can add shipment demo data"
on public.shipment_records
for insert
to anon
with check (true);
