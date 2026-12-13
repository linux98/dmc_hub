-- ============================================================================
-- DMC Hub (สพม.สกลนคร) - Competition Upgrade Schema (Phase B & C)
-- 1. Supabase Auth RBAC Policies (authenticated role)
-- 2. Zero Dropout Action Loop Table (public.dmc_dropout_cases)
--    * ยึดกฎเหล็ก GEMINI.md: ไม่มีข้อมูลครู/บุคลากร และไม่เก็บเลขบัตรประชาชน (PII)
-- ============================================================================

-- 1) Upgrade RLS on Knowledge Hub tables for Supabase Auth (authenticated admins)
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'dmc_announcements') THEN
    DROP POLICY IF EXISTS "Auth admins manage announcements" ON public.dmc_announcements;
    CREATE POLICY "Auth admins manage announcements"
      ON public.dmc_announcements FOR ALL TO authenticated
      USING (auth.role() = 'authenticated')
      WITH CHECK (auth.role() = 'authenticated');
  END IF;

  IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'dmc_docs') THEN
    DROP POLICY IF EXISTS "Auth admins manage docs" ON public.dmc_docs;
    CREATE POLICY "Auth admins manage docs"
      ON public.dmc_docs FOR ALL TO authenticated
      USING (auth.role() = 'authenticated')
      WITH CHECK (auth.role() = 'authenticated');
  END IF;

  IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'dmc_faqs') THEN
    DROP POLICY IF EXISTS "Auth admins manage faqs" ON public.dmc_faqs;
    CREATE POLICY "Auth admins manage faqs"
      ON public.dmc_faqs FOR ALL TO authenticated
      USING (auth.role() = 'authenticated')
      WITH CHECK (auth.role() = 'authenticated');
  END IF;
END $$;

-- 2) Zero Dropout Action Loop Table (School & Anonymous Case Level Only)
CREATE TABLE IF NOT EXISTS public.dmc_dropout_cases (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  school_id text NOT NULL,
  school_name text NOT NULL,
  grade_level text NOT NULL DEFAULT 'ม.3',
  case_ref text NOT NULL,
  risk_type text NOT NULL DEFAULT 'เสี่ยงหลุดระหว่างเทอม',
  status text NOT NULL DEFAULT 'detected' CHECK (status IN ('detected', 'notified', 'visited', 'resolved')),
  action_note text DEFAULT '',
  resolved_outcome text DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_dropout_cases_status ON public.dmc_dropout_cases (status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_dropout_cases_school ON public.dmc_dropout_cases (school_id);

ALTER TABLE public.dmc_dropout_cases ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Public read dropout cases" ON public.dmc_dropout_cases;
CREATE POLICY "Public read dropout cases"
  ON public.dmc_dropout_cases FOR SELECT TO anon, authenticated
  USING (true);

DROP POLICY IF EXISTS "Auth admins manage dropout cases" ON public.dmc_dropout_cases;
CREATE POLICY "Auth admins manage dropout cases"
  ON public.dmc_dropout_cases FOR ALL TO authenticated
  USING (auth.role() = 'authenticated')
  WITH CHECK (auth.role() = 'authenticated');

GRANT SELECT ON public.dmc_dropout_cases TO anon, authenticated;
GRANT INSERT, UPDATE, DELETE ON public.dmc_dropout_cases TO authenticated;

-- 3) PIN-Verified RPC Fallback (for Executive PIN 6547 when not signed in via Email/Password)
CREATE OR REPLACE FUNCTION public.admin_upsert_dropout_case(
  p_pin text,
  p_id uuid DEFAULT NULL,
  p_school_id text DEFAULT '',
  p_school_name text DEFAULT '',
  p_grade_level text DEFAULT 'ม.3',
  p_case_ref text DEFAULT '',
  p_risk_type text DEFAULT 'เสี่ยงหลุดระหว่างเทอม',
  p_status text DEFAULT 'detected',
  p_action_note text DEFAULT '',
  p_resolved_outcome text DEFAULT ''
)
RETURNS uuid
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
  v_id uuid;
BEGIN
  IF p_pin IS DISTINCT FROM '6547' THEN
    RAISE EXCEPTION 'รหัสผ่านผู้ดูแลไม่ถูกต้อง';
  END IF;

  IF p_id IS NOT NULL THEN
    UPDATE public.dmc_dropout_cases
    SET school_id = COALESCE(NULLIF(p_school_id, ''), school_id),
        school_name = COALESCE(NULLIF(p_school_name, ''), school_name),
        grade_level = COALESCE(NULLIF(p_grade_level, ''), grade_level),
        case_ref = COALESCE(NULLIF(p_case_ref, ''), case_ref),
        risk_type = COALESCE(NULLIF(p_risk_type, ''), risk_type),
        status = COALESCE(NULLIF(p_status, ''), status),
        action_note = COALESCE(p_action_note, action_note),
        resolved_outcome = COALESCE(p_resolved_outcome, resolved_outcome),
        updated_at = now()
    WHERE id = p_id
    RETURNING id INTO v_id;
    RETURN v_id;
  ELSE
    INSERT INTO public.dmc_dropout_cases (
      school_id, school_name, grade_level, case_ref, risk_type, status, action_note, resolved_outcome
    ) VALUES (
      p_school_id, p_school_name, p_grade_level, p_case_ref, p_risk_type, p_status, p_action_note, p_resolved_outcome
    )
    RETURNING id INTO v_id;
    RETURN v_id;
  END IF;
END;
$$;

CREATE OR REPLACE FUNCTION public.admin_delete_dropout_case(
  p_pin text,
  p_id uuid
)
RETURNS boolean
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
  IF p_pin IS DISTINCT FROM '6547' THEN
    RAISE EXCEPTION 'รหัสผ่านผู้ดูแลไม่ถูกต้อง';
  END IF;
  DELETE FROM public.dmc_dropout_cases WHERE id = p_id;
  RETURN true;
END;
$$;

GRANT EXECUTE ON FUNCTION public.admin_upsert_dropout_case(text, uuid, text, text, text, text, text, text, text, text) TO anon, authenticated;
GRANT EXECUTE ON FUNCTION public.admin_delete_dropout_case(text, uuid) TO anon, authenticated;

-- 4) Seed initial sample Zero Dropout cases (idempotent)
INSERT INTO public.dmc_dropout_cases (school_id, school_name, grade_level, case_ref, risk_type, status, action_note, resolved_outcome)
SELECT * FROM (VALUES
  ('47012002', 'โรงเรียนสกลนครพัฒนศึกษา', 'ม.3', 'ZD-69-001', 'รอยต่อ ม.3→ม.4', 'resolved', 'แนะแนวศึกษาต่อสายอาชีพและทวิภาคีร่วมกับวิทยาลัยเทคนิคสกลนคร', 'ศึกษาต่อสายอาชีพ/ทวิภาคี'),
  ('47012014', 'โรงเรียนคำเพิ่มพิทยา', 'ม.2', 'ZD-69-002', 'ฐานะยากจนพิเศษ CCT', 'resolved', 'ประสานทุนเสมอภาค กสศ. และจัดรถรับ-ส่งนักเรียนร่วมกับชุมชน', 'คงอยู่ในระบบปกติ'),
  ('47022005', 'โรงเรียนโพนพิทยาคม', 'ม.4', 'ZD-69-003', 'เสี่ยงหลุดระหว่างเทอม', 'visited', 'กลุ่มส่งเสริมการจัดการศึกษาลงพื้นที่เยี่ยมบ้านและวางแผนเรียนเสริม', 'ติดตามต่อเนื่อง'),
  ('47012015', 'โรงเรียนท่านผู้หญิงจันทิมาพึ่งบารมี', 'ม.3', 'ZD-69-004', 'รอยต่อ ม.3→ม.4', 'notified', 'แจ้งประสานโรงเรียนปลายทางเตรียมโควตาเรียนต่อ ม.4 / อาชีวศึกษา', ''),
  ('47032003', 'โรงเรียนนิคมน้ำอูนเจริญวิทยา', 'ม.1', 'ZD-69-005', 'ขาดเรียนต่อเนื่อง', 'resolved', 'ประสานผู้ปกครองและจัดระบบดูแลช่วยเหลือนักเรียนรายกรณีสำเร็จ', 'คงอยู่ในระบบปกติ'),
  ('47012009', 'โรงเรียนดงมะไฟวิทยา', 'ม.5', 'ZD-69-006', 'เสี่ยงหลุดระหว่างเทอม', 'detected', 'ตรวจพบจากเรดาร์เตือนภัย 4D รอบ 2/2569 รอแจ้งประสานโรงเรียน', '')
) AS seed(school_id, school_name, grade_level, case_ref, risk_type, status, action_note, resolved_outcome)
WHERE NOT EXISTS (SELECT 1 FROM public.dmc_dropout_cases);
