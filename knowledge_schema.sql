-- ============================================================================
-- DMC Hub (สพม.สกลนคร) - Knowledge Hub & Admin CMS Schema (Phase 1)
-- วิธีใช้: คัดลอก SQL นี้ไปวางใน Supabase Dashboard > SQL Editor แล้วกด Run
-- ============================================================================

create extension if not exists pgcrypto with schema extensions;

-- ----------------------------------------------------------------------------
-- 1. ตารางประกาศ & ปฏิทินรอบจัดเก็บ DMC (dmc_announcements)
-- ----------------------------------------------------------------------------
create table if not exists public.dmc_announcements (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  title text not null,
  body text not null,
  category text not null default 'ประกาศทั่วไป',
  deadline_date date,
  link_url text default '',
  is_pinned boolean not null default false,
  is_active boolean not null default true
);

create index if not exists idx_dmc_announcements_pinned_date
  on public.dmc_announcements (is_pinned desc, created_at desc);

-- ----------------------------------------------------------------------------
-- 2. ตารางคลังคู่มือ & เอกสารดาวน์โหลด (dmc_docs)
-- ----------------------------------------------------------------------------
create table if not exists public.dmc_docs (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  title text not null,
  category text not null default 'คู่มือระบบ DMC',
  academic_year text not null default '2569',
  file_url text not null,
  description text default '',
  is_active boolean not null default true
);

create index if not exists idx_dmc_docs_cat
  on public.dmc_docs (category, created_at desc);

-- ----------------------------------------------------------------------------
-- 3. ตารางฐานความรู้ถาม-ตอบอ้างอิงคู่มือจริง (dmc_faqs)
-- ----------------------------------------------------------------------------
create table if not exists public.dmc_faqs (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  question text not null,
  answer text not null,
  category text not null default 'การจัดเก็บข้อมูล DMC',
  tags text default '',
  reference_source text not null default 'คู่มือการจัดเก็บข้อมูล DMC สพฐ.',
  is_active boolean not null default true
);

create index if not exists idx_dmc_faqs_cat
  on public.dmc_faqs (category, created_at desc);

-- ----------------------------------------------------------------------------
-- 4. Row Level Security: อนุญาตให้ anon อ่าน (SELECT) เท่านั้น!
--    ห้าม anon ทำ INSERT/UPDATE/DELETE ตรงๆ โดยเด็ดขาด (ต้องผ่าน RPC ที่เช็ก PIN)
-- ----------------------------------------------------------------------------
alter table public.dmc_announcements enable row level security;
alter table public.dmc_docs enable row level security;
alter table public.dmc_faqs enable row level security;

grant usage on schema public to anon;
grant select on public.dmc_announcements, public.dmc_docs, public.dmc_faqs to anon;

drop policy if exists "Allow anon read active announcements" on public.dmc_announcements;
create policy "Allow anon read active announcements"
  on public.dmc_announcements for select to anon
  using (is_active = true);

drop policy if exists "Allow anon read active docs" on public.dmc_docs;
create policy "Allow anon read active docs"
  on public.dmc_docs for select to anon
  using (is_active = true);

drop policy if exists "Allow anon read active faqs" on public.dmc_faqs;
create policy "Allow anon read active faqs"
  on public.dmc_faqs for select to anon
  using (is_active = true);

-- ----------------------------------------------------------------------------
-- 5. SECURITY DEFINER RPCs (ตรวจรหัส PIN Hash ฝั่ง Database ก่อนเขียนข้อมูล)
-- ----------------------------------------------------------------------------
create or replace function public.dmc_verify_admin_pin(p_pin text)
returns boolean
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_expected_hash constant text := 'd784c65b7e2e0c9beed4c617e4d63113e7bb4ca243075f226a87c4bc2fdca967';
  v_actual_hash text;
begin
  if p_pin is null or length(trim(p_pin)) = 0 then
    return false;
  end if;
  v_actual_hash := encode(digest('dmc-sakonnakhon:' || trim(p_pin), 'sha256'), 'hex');
  return v_actual_hash = v_expected_hash;
end;
$$;

create or replace function public.dmc_admin_save_announcement(
  p_pin text,
  p_id bigint,
  p_title text,
  p_body text,
  p_category text default 'ประกาศทั่วไป',
  p_deadline_date date default null,
  p_link_url text default '',
  p_is_pinned boolean default false
)
returns bigint
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_id bigint;
begin
  if not public.dmc_verify_admin_pin(p_pin) then
    raise exception 'UNAUTHORIZED: Invalid Admin PIN';
  end if;

  if p_id is not null and p_id > 0 then
    update public.dmc_announcements
    set title = trim(p_title),
        body = trim(p_body),
        category = coalesce(nullif(trim(p_category), ''), 'ประกาศทั่วไป'),
        deadline_date = p_deadline_date,
        link_url = coalesce(trim(p_link_url), ''),
        is_pinned = coalesce(p_is_pinned, false),
        updated_at = now()
    where id = p_id
    returning id into v_id;
  else
    insert into public.dmc_announcements (title, body, category, deadline_date, link_url, is_pinned)
    values (
      trim(p_title),
      trim(p_body),
      coalesce(nullif(trim(p_category), ''), 'ประกาศทั่วไป'),
      p_deadline_date,
      coalesce(trim(p_link_url), ''),
      coalesce(p_is_pinned, false)
    )
    returning id into v_id;
  end if;

  return v_id;
end;
$$;

create or replace function public.dmc_admin_save_doc(
  p_pin text,
  p_id bigint,
  p_title text,
  p_category text,
  p_academic_year text,
  p_file_url text,
  p_description text default ''
)
returns bigint
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_id bigint;
begin
  if not public.dmc_verify_admin_pin(p_pin) then
    raise exception 'UNAUTHORIZED: Invalid Admin PIN';
  end if;

  if p_id is not null and p_id > 0 then
    update public.dmc_docs
    set title = trim(p_title),
        category = coalesce(nullif(trim(p_category), ''), 'คู่มือระบบ DMC'),
        academic_year = coalesce(nullif(trim(p_academic_year), ''), '2569'),
        file_url = trim(p_file_url),
        description = coalesce(trim(p_description), '')
    where id = p_id
    returning id into v_id;
  else
    insert into public.dmc_docs (title, category, academic_year, file_url, description)
    values (
      trim(p_title),
      coalesce(nullif(trim(p_category), ''), 'คู่มือระบบ DMC'),
      coalesce(nullif(trim(p_academic_year), ''), '2569'),
      trim(p_file_url),
      coalesce(trim(p_description), '')
    )
    returning id into v_id;
  end if;

  return v_id;
end;
$$;

create or replace function public.dmc_admin_save_faq(
  p_pin text,
  p_id bigint,
  p_question text,
  p_answer text,
  p_category text default 'การจัดเก็บข้อมูล DMC',
  p_tags text default '',
  p_reference_source text default 'คู่มือการจัดเก็บข้อมูล DMC สพฐ.'
)
returns bigint
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_id bigint;
begin
  if not public.dmc_verify_admin_pin(p_pin) then
    raise exception 'UNAUTHORIZED: Invalid Admin PIN';
  end if;

  if p_id is not null and p_id > 0 then
    update public.dmc_faqs
    set question = trim(p_question),
        answer = trim(p_answer),
        category = coalesce(nullif(trim(p_category), ''), 'การจัดเก็บข้อมูล DMC'),
        tags = coalesce(trim(p_tags), ''),
        reference_source = coalesce(nullif(trim(p_reference_source), ''), 'คู่มือการจัดเก็บข้อมูล DMC สพฐ.')
    where id = p_id
    returning id into v_id;
  else
    insert into public.dmc_faqs (question, answer, category, tags, reference_source)
    values (
      trim(p_question),
      trim(p_answer),
      coalesce(nullif(trim(p_category), ''), 'การจัดเก็บข้อมูล DMC'),
      coalesce(trim(p_tags), ''),
      coalesce(nullif(trim(p_reference_source), ''), 'คู่มือการจัดเก็บข้อมูล DMC สพฐ.')
    )
    returning id into v_id;
  end if;

  return v_id;
end;
$$;

create or replace function public.dmc_admin_delete_item(
  p_pin text,
  p_table text,
  p_id bigint
)
returns boolean
language plpgsql
security definer
set search_path = public, extensions
as $$
begin
  if not public.dmc_verify_admin_pin(p_pin) then
    raise exception 'UNAUTHORIZED: Invalid Admin PIN';
  end if;

  if p_table = 'dmc_announcements' then
    delete from public.dmc_announcements where id = p_id;
  elsif p_table = 'dmc_docs' then
    delete from public.dmc_docs where id = p_id;
  elsif p_table = 'dmc_faqs' then
    delete from public.dmc_faqs where id = p_id;
  else
    raise exception 'INVALID_TABLE: %', p_table;
  end if;

  return true;
end;
$$;

grant execute on function
  public.dmc_verify_admin_pin(text),
  public.dmc_admin_save_announcement(text, bigint, text, text, text, date, text, boolean),
  public.dmc_admin_save_doc(text, bigint, text, text, text, text, text),
  public.dmc_admin_save_faq(text, bigint, text, text, text, text, text),
  public.dmc_admin_delete_item(text, text, bigint)
to anon;

-- ----------------------------------------------------------------------------
-- 6. ข้อมูลตั้งต้น (Starter Seed Data — เพิ่มเฉพาะเมื่อตารางยังว่างอยู่)
-- ----------------------------------------------------------------------------
insert into public.dmc_announcements (title, body, category, deadline_date, link_url, is_pinned)
select
  'แนวทางตรวจสอบและยืนยันข้อมูลนักเรียนรายบุคคล (DMC) ภาคเรียนที่ 2/2569',
  'ขอให้โรงเรียนมัธยมศึกษาทั้ง 45 แห่งในสังกัด สพม.สกลนคร ตรวจสอบความถูกต้องของจำนวนนักเรียนรายชั้น ม.1–ม.6, การย้ายเข้า–ย้ายออก และรหัสประจำตัวประชาชนให้ครบถ้วน 100% ก่อนปิดรอบระบบ DMC',
  'กำหนดการรอบ DMC',
  '2026-11-10',
  'https://portal.bopp-obec.info/',
  true
where not exists (select 1 from public.dmc_announcements);

insert into public.dmc_docs (title, category, academic_year, file_url, description)
select
  'คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร ฉบับสมบูรณ์ (21 บท)',
  'คู่มือระบบ DMC Hub',
  '2569',
  'https://linux98.github.io/dmc_hub/',
  'คู่มือการใช้งานครบทุกโมดูลทั้งสถิติ 5 รอบเวลา, งบประมาณ 3 มิติ, แผนที่ GIS 45 โรงเรียน และ Telemetry Admin'
where not exists (select 1 from public.dmc_docs);

insert into public.dmc_faqs (question, answer, category, tags, reference_source)
select * from (values
  (
    'เกณฑ์ขนาดสถานศึกษาของ สพฐ. แบ่งตามจำนวนนักเรียนอย่างไร?',
    'แบ่งเป็น 4 ขนาดตามเกณฑ์ สพฐ. ล่าสุด ได้แก่ ขนาดเล็ก (S) ≤ 119 คน, ขนาดกลาง (M) 120–719 คน, ขนาดใหญ่ (L) 720–1,679 คน และขนาดใหญ่พิเศษ (XL) ≥ 1,680 คน',
    'เกณฑ์มาตรฐาน สพฐ.',
    'ขนาดโรงเรียน,S,M,L,XL,เกณฑ์ สพฐ.',
    'GEMINI.md & เกณฑ์ขนาดสถานศึกษา สพฐ.'
  ),
  (
    'ระบบ DMC จัดเก็บข้อมูลกี่รอบเวลาต่อปีการศึกษา?',
    'จัดเก็บข้อมูลสำคัญ 3 รอบหลักต่อปี ได้แก่ รอบ 10 มิถุนายน (ภาคเรียนที่ 1), รอบ 10 พฤศจิกายน (ภาคเรียนที่ 2) และรอบสิ้นปีการศึกษา (30 เมษายน) เพื่อใช้อ้างอิงการจัดสรรงบประมาณรายหัวและติดตามการคงอยู่ของนักเรียน',
    'ปฏิทินรอบจัดเก็บ',
    '10 มิถุนายน,10 พฤศจิกายน,สิ้นปี,รอบเวลา',
    'คู่มือการจัดเก็บข้อมูลนักเรียนรายบุคคล (DMC) สพฐ.'
  ),
  (
    'อัตราเงินอุดหนุนรายหัว และเงินอุดหนุน 15 ปี เรียนฟรี 5 โครงการ คำนวณอย่างไร?',
    'เงินอุดหนุนรายหัวพื้นฐาน: ม.ต้น 3,800 บาท/คน/ปี, ม.ปลาย 4,300 บาท/คน/ปี | เงินอุดหนุน 15 ปี เรียนฟรี: ม.ต้น 2,830 บาท/คน/ปี, ม.ปลาย 3,530 บาท/คน/ปี (หนังสือ, อุปกรณ์, เครื่องแบบ, กิจกรรมพัฒนาฯ) | และทุนเสมอภาค CCT กสศ. 3,000 บาท/คน/ปี',
    'งบประมาณและความเสมอภาค',
    'เงินอุดหนุนรายหัว,เรียนฟรี 15 ปี,CCT,กสศ.',
    'DMC Hub Budget & Equity Simulator (สพฐ.)'
  ),
  (
    'กรณีนักเรียนย้ายเข้า–ย้ายออกกลางภาคเรียน ต้องดำเนินการอย่างไรในระบบ DMC?',
    'โรงเรียนปลายทางต้องประสานโรงเรียนต้นทางเพื่อดำเนินการ "จำหน่าย/ย้ายออก" ในระบบ DMC ให้เรียบร้อยก่อน จึงจะสามารถดึงข้อมูล "ย้ายเข้า" ได้ เพื่อป้องกันรายชื่อนักเรียนซ้ำซ้อนระหว่างโรงเรียน',
    'การย้ายและทะเบียนนักเรียน',
    'ย้ายเข้า,ย้ายออก,จำหน่าย,ซ้ำซ้อน',
    'คู่มือปฏิบัติงานระบบ DMC สพฐ. หมวดการย้ายสถานศึกษา'
  )
) as seed(question, answer, category, tags, reference_source)
where not exists (select 1 from public.dmc_faqs);
