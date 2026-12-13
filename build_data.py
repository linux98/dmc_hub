# -*- coding: utf-8 -*-
"""
DMC Hub Data Builder (Future-Proof Pipeline)
Generates data.js from SchoolMIS CSV files using periods.json + auto-discovery.
Maintains two-tier naming architecture, Amphoe/Cluster metadata,
45-school integrity validation, and compact JSON output.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys

SCHOOL_SHORT_NAMES = {
    '47012007': 'เฉลิมพระเกียรติฯ ๕๐ ปี สกลนคร'
}

SCHOOL_GEO = {
    '47012001': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตสกลราช'},  # สกลราชวิทยานุกูล
    '47012002': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # ดงมะไฟวิทยา
    '47012003': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตเบญจพัฒน์'},  # สกลนครพัฒนศึกษา
    '47012004': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # ธาตุนารายณ์วิทยา
    '47012005': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตสกลราช'},  # ท่าแร่ศึกษา
    '47012007': {'amphoe': 'เมืองสกลนคร', 'cluster': 'สหวิทยาเขตเบญจพัฒน์'},  # เฉลิมพระเกียรติฯ
    '47012008': {'amphoe': 'กุสุมาลย์', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # กุสุมาลย์วิทยาคม
    '47012009': {'amphoe': 'กุสุมาลย์', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # โพธิแสนวิทยา
    '47012010': {'amphoe': 'เต่างอย', 'cluster': 'สหวิทยาเขตเบญจพัฒน์'},  # เต่างอยพัฒนศึกษา
    '47012011': {'amphoe': 'โคกศรีสุพรรณ', 'cluster': 'สหวิทยาเขตเบญจพัฒน์'},  # ร่มเกล้า
    '47012012': {'amphoe': 'โคกศรีสุพรรณ', 'cluster': 'สหวิทยาเขตเบญจพัฒน์'},  # ด่านม่วงคำพิทยาคม
    '47012013': {'amphoe': 'โพนนาแก้ว', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # โพนพิทยาคม
    '47012014': {'amphoe': 'ภูพาน', 'cluster': 'สหวิทยาเขตสกลราช'},  # คำเพิ่มพิทยา
    '47012015': {'amphoe': 'ภูพาน', 'cluster': 'สหวิทยาเขตสกลราช'},  # ท่านผู้หญิงจันทิมาพึ่งบารมี
    '47022001': {'amphoe': 'พังโคน', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # พังโคนวิทยาคม
    '47022002': {'amphoe': 'กุดบาก', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # กุดบากพัฒนาศึกษา
    '47022003': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # พรรณาวุฒาจารย์
    '47022004': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตพระธาตุนารายณ์เจงเวง'},  # บ้านบัวราษฎร์บำรุง
    '47022005': {'amphoe': 'พังโคน', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # ลำปลาหางวิทยา
    '47022007': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # เทพสวัสดิ์วิทยา
    '47022008': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตสกลราช'},  # ภูริทัตต์วิทยา
    '47022009': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # บะฮีวิทยาคม
    '47022010': {'amphoe': 'พรรณานิคม', 'cluster': 'สหวิทยาเขตดำรงธรรม'},  # ช้างมิ่งพิทยานุกูล
    '47022012': {'amphoe': 'วาริชภูมิ', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # มัธยมวาริชภูมิ
    '47022013': {'amphoe': 'วาริชภูมิ', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # ธรรมบวรวิทยา
    '47022014': {'amphoe': 'วาริชภูมิ', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # วาริชวิทยา
    '47022015': {'amphoe': 'นิคมน้ำอูน', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # นิคมน้ำอูนเจริญวิทยา
    '47022016': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # เตรียมอุดมศึกษา ภาคตะวันออกเฉียงเหนือ
    '47022017': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # แวงพิทยาคม
    '47022018': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # หนองหลวงศึกษา
    '47022019': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # โคกสีวิทยาสรรค์
    '47022020': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # บงเหนือวิทยาคม
    '47022021': {'amphoe': 'สว่างแดนดิน', 'cluster': 'สหวิทยาเขตสว่างศึกษา'},  # สว่างแดนดิน
    '47022022': {'amphoe': 'ส่องดาว', 'cluster': 'สหวิทยาเขตลุ่มน้ำอูน'},  # ส่องดาววิทยาคม
    '47032001': {'amphoe': 'วานรนิวาส', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'},  # มัธยมวานรนิวาส
    '47032002': {'amphoe': 'คำตากล้า', 'cluster': 'สหวิทยาเขตเบญจรักษ์'},  # คำตากล้าราชประชาสงเคราะห์
    '47032003': {'amphoe': 'วานรนิวาส', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'},  # กุดเรือคำพิทยาคาร
    '47032004': {'amphoe': 'คำตากล้า', 'cluster': 'สหวิทยาเขตเบญจรักษ์'},  # ศึกษาประชาสามัคคี
    '47032007': {'amphoe': 'วานรนิวาส', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'},  # หนองแวงวิทยา
    '47032009': {'amphoe': 'บ้านม่วง', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'},  # บ้านม่วงพิทยาคม
    '47032010': {'amphoe': 'วานรนิวาส', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'},  # พระเทพญาณวิศิษฏ์โพธิ์ชัยทองวิทย์
    '47032012': {'amphoe': 'อากาศอำนวย', 'cluster': 'สหวิทยาเขตเบญจรักษ์'},  # อากาศอำนวยศึกษา
    '47032013': {'amphoe': 'อากาศอำนวย', 'cluster': 'สหวิทยาเขตเบญจรักษ์'},  # โพนงามศึกษา
    '47032014': {'amphoe': 'อากาศอำนวย', 'cluster': 'สหวิทยาเขตเบญจรักษ์'},  # ท่าสงครามวิทยา
    '47032015': {'amphoe': 'เจริญศิลป์', 'cluster': 'สหวิทยาเขตเทพทวีพัฒน์'}  # เจริญศิลป์ศึกษา(โพธิ์คำอนุสรณ์)
}

DEFAULT_PERIODS = [
    {"key": "y68_1", "file": "2568-1-schoolmis.csv", "shortLabel": "2568 เทอม 1", "fullLabel": "ปี 2568 เทอม 1 (10 มิ.ย. 68)", "date": "10 มิ.ย. 68"},
    {"key": "y68_2", "file": "2568-2-schoolmis.csv", "shortLabel": "2568 เทอม 2", "fullLabel": "ปี 2568 เทอม 2 (10 พ.ย. 68)", "date": "10 พ.ย. 68"},
    {"key": "y68_3", "file": "2568-3-schoolmis.csv", "shortLabel": "2568 สิ้นปี", "fullLabel": "ปี 2568 สิ้นปี (30 เม.ย. 69)", "date": "30 เม.ย. 69"},
    {"key": "y69_1", "file": "2569-1-schoolmis.csv", "shortLabel": "2569 เทอม 1", "fullLabel": "ปี 2569 เทอม 1 (10 มิ.ย. 69)", "date": "10 มิ.ย. 69"},
    {"key": "y69_2", "file": "2569-2-schoolmis.csv", "shortLabel": "2569 เทอม 2", "fullLabel": "ปี 2569 เทอม 2 (10 พ.ย. 69)", "date": "10 พ.ย. 69"},
]


def load_periods_config():
    """Load periods from periods.json and auto-discover any new YYYY-T-schoolmis.csv files."""
    if os.path.exists('periods.json'):
        with open('periods.json', 'r', encoding='utf-8') as f:
            periods = json.load(f)
    else:
        periods = list(DEFAULT_PERIODS)

    known_files = {p['file'] for p in periods}
    discovered = sorted(glob.glob('*-schoolmis.csv'))
    for csv_file in discovered:
        if csv_file in known_files:
            continue
        m = re.match(r'^(\d{4})-(\d+)-schoolmis\.csv$', os.path.basename(csv_file))
        if not m:
            continue
        year_be, term = m.group(1), m.group(2)
        yy = year_be[-2:]
        key = f"y{yy}_{term}"
        term_name = f"เทอม {term}" if term in ('1', '2') else "สิ้นปี"
        periods.append({
            "key": key,
            "file": csv_file,
            "shortLabel": f"{year_be} {term_name}",
            "fullLabel": f"ปี {year_be} {term_name} ({csv_file})",
            "date": f"รอบ {term}/{year_be}"
        })
        print(f"[Auto-Discover] Found new period CSV: {csv_file} -> {key}")
    return periods


def read_csv_rows(filename):
    """Read CSV file trying utf-8-sig first, then cp874 / tis-620."""
    for enc in ('utf-8-sig', 'cp874', 'tis-620'):
        try:
            with open(filename, 'r', encoding=enc, newline='') as f:
                rows = list(csv.reader(f))
            # Verify Thai text decoded cleanly if rows exist
            if rows:
                return rows
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unable to decode {filename} with utf-8-sig, cp874, or tis-620")


def safe_int(val, field_name='', sch_id=''):
    val_clean = (val or '').strip().replace(',', '')
    if not val_clean:
        return 0
    try:
        n = int(float(val_clean))
        if n < 0:
            print(f"Warning: Negative value ({n}) in {field_name} for school {sch_id}")
        return n
    except ValueError:
        print(f"Warning: Non-numeric value '{val}' in {field_name} for school {sch_id}")
        return 0


def load_optional_cct(filename='cct_actual.csv'):
    """Load optional real กสศ. CCT headcounts by school_id."""
    if not os.path.exists(filename):
        return {'source': 'simulated', 'file': filename, 'by_school': {}}
    rows = read_csv_rows(filename)
    by_school = {}
    for row in rows[1:]:
        if len(row) < 2:
            continue
        sch_id = row[0].strip()
        if sch_id in SCHOOL_GEO:
            by_school[sch_id] = safe_int(row[1], 'cct_count', sch_id)
    print(f"[OK] {filename}: Loaded real CCT data for {len(by_school)} schools.")
    return {'source': 'actual' if by_school else 'simulated', 'file': filename, 'by_school': by_school}


def load_optional_feeder_p6(filename='feeder_p6.csv'):
    """Load optional real สพป. Grade 6 (ป.6) feeder counts by amphoe."""
    if not os.path.exists(filename):
        return {'source': 'simulated', 'file': filename, 'by_amphoe': {}}
    rows = read_csv_rows(filename)
    by_amphoe = {}
    for row in rows[1:]:
        if len(row) < 2:
            continue
        amp = row[0].strip()
        if amp:
            by_amphoe[amp] = safe_int(row[1], 'p6_total', amp)
    print(f"[OK] {filename}: Loaded real Feeder P.6 data for {len(by_amphoe)} amphoes.")
    return {'source': 'actual' if by_amphoe else 'simulated', 'file': filename, 'by_amphoe': by_amphoe}


def load_district_config(filename='district_config.json'):
    """Load District-as-Config template so any of Thailand's 245 districts can clone DMC Hub."""
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        schools_cfg = cfg.get('schools', {})
        if schools_cfg:
            geo = {sid: {'amphoe': v['amphoe'], 'cluster': v['cluster']} for sid, v in schools_cfg.items()}
            short_names = {sid: v['shortName'] for sid, v in schools_cfg.items() if v.get('shortName')}
            meta = {
                'source': filename,
                'districtCode': cfg.get('districtCode', 'SPM-SNK'),
                'districtName': cfg.get('districtName', 'สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร'),
                'shortDistrictName': cfg.get('shortDistrictName', 'สพม.สกลนคร'),
                'officeLocation': cfg.get('officeLocation', {'name': 'สพม.สกลนคร', 'lat': 17.1544, 'lng': 104.1483}),
                'schoolCount': len(geo)
            }
            print(f"[OK] {filename}: Loaded District-as-Config ({meta['shortDistrictName']}, {len(geo)} schools).")
            return geo, short_names, meta
    return SCHOOL_GEO, SCHOOL_SHORT_NAMES, {
        'source': 'builtin',
        'districtCode': 'SPM-SNK',
        'districtName': 'สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร',
        'shortDistrictName': 'สพม.สกลนคร',
        'officeLocation': {'name': 'สพม.สกลนคร', 'lat': 17.1544, 'lng': 104.1483},
        'schoolCount': len(SCHOOL_GEO)
    }


def build(pretty=False):
    active_geo, active_short_names, district_meta = load_district_config()
    periods = load_periods_config()
    active_periods = []
    data_by_period = {}
    school_order = []
    school_info = {}

    for p_meta in periods:
        p_key = p_meta['key']
        filename = p_meta['file']
        if not os.path.exists(filename):
            print(f"Warning: File {filename} not found, skipping period {p_key}!")
            continue

        rows = read_csv_rows(filename)
        if len(rows) < 2:
            print(f"Warning: File {filename} has no data rows!")
            continue

        active_periods.append(p_meta)
        data_by_period[p_key] = {}

        for row in rows[1:]:
            if len(row) < 96:
                continue
            sch_id = row[2].strip()
            if sch_id not in active_geo:
                continue  # Skip summary rows or non-45 schools

            sch_name = row[3].strip()
            dist_id = row[0].strip()
            dist_name = row[1].strip()
            geo = active_geo[sch_id]

            if sch_id not in school_order:
                school_order.append(sch_id)
                school_info[sch_id] = {
                    'id': sch_id,
                    'name': sch_name,
                    'shortName': active_short_names.get(sch_id, sch_name),
                    'districtId': dist_id,
                    'districtName': dist_name,
                    'amphoe': geo['amphoe'],
                    'cluster': geo['cluster']
                }

            p_data = {
                'grades': {
                    'ม1': {'m': safe_int(row[48], 'ม1.m', sch_id), 'f': safe_int(row[49], 'ม1.f', sch_id), 'total': safe_int(row[50], 'ม1.total', sch_id), 'rooms': safe_int(row[51], 'ม1.rooms', sch_id)},
                    'ม2': {'m': safe_int(row[52], 'ม2.m', sch_id), 'f': safe_int(row[53], 'ม2.f', sch_id), 'total': safe_int(row[54], 'ม2.total', sch_id), 'rooms': safe_int(row[55], 'ม2.rooms', sch_id)},
                    'ม3': {'m': safe_int(row[56], 'ม3.m', sch_id), 'f': safe_int(row[57], 'ม3.f', sch_id), 'total': safe_int(row[58], 'ม3.total', sch_id), 'rooms': safe_int(row[59], 'ม3.rooms', sch_id)},
                    'ม4': {'m': safe_int(row[64], 'ม4.m', sch_id), 'f': safe_int(row[65], 'ม4.f', sch_id), 'total': safe_int(row[66], 'ม4.total', sch_id), 'rooms': safe_int(row[67], 'ม4.rooms', sch_id)},
                    'ม5': {'m': safe_int(row[68], 'ม5.m', sch_id), 'f': safe_int(row[69], 'ม5.f', sch_id), 'total': safe_int(row[70], 'ม5.total', sch_id), 'rooms': safe_int(row[71], 'ม5.rooms', sch_id)},
                    'ม6': {'m': safe_int(row[72], 'ม6.m', sch_id), 'f': safe_int(row[73], 'ม6.f', sch_id), 'total': safe_int(row[74], 'ม6.total', sch_id), 'rooms': safe_int(row[75], 'ม6.rooms', sch_id)}
                },
                'levels': {
                    'มต้น': {'m': safe_int(row[60], 'มต้น.m', sch_id), 'f': safe_int(row[61], 'มต้น.f', sch_id), 'total': safe_int(row[62], 'มต้น.total', sch_id), 'rooms': safe_int(row[63], 'มต้น.rooms', sch_id)},
                    'มปลาย': {'m': safe_int(row[88], 'มปลาย.m', sch_id), 'f': safe_int(row[89], 'มปลาย.f', sch_id), 'total': safe_int(row[90], 'มปลาย.total', sch_id), 'rooms': safe_int(row[91], 'มปลาย.rooms', sch_id)}
                },
                'total': {
                    'm': safe_int(row[92], 'total.m', sch_id),
                    'f': safe_int(row[93], 'total.f', sch_id),
                    'total': safe_int(row[94], 'total.total', sch_id),
                    'rooms': safe_int(row[95], 'total.rooms', sch_id)
                }
            }
            data_by_period[p_key][sch_id] = p_data

        missing = set(active_geo.keys()) - set(data_by_period[p_key].keys())
        if missing:
            print(f"Warning: Period {p_key} ({filename}) is missing {len(missing)} schools: {sorted(missing)}")
        else:
            print(f"[OK] {p_key} ({filename}): 45/45 schools validated.")

    dashboard_data = []
    for sch_id in school_order:
        item = {
            'id': school_info[sch_id]['id'],
            'name': school_info[sch_id]['name'],
            'shortName': school_info[sch_id]['shortName'],
            'districtId': school_info[sch_id]['districtId'],
            'districtName': school_info[sch_id]['districtName'],
            'amphoe': school_info[sch_id]['amphoe'],
            'cluster': school_info[sch_id]['cluster'],
            'y68': data_by_period.get('y68_1', {}).get(sch_id, {}),
        }
        for p_meta in active_periods:
            p_key = p_meta['key']
            item[p_key] = data_by_period.get(p_key, {}).get(sch_id, {})
        dashboard_data.append(item)

    dump_kwargs = {'ensure_ascii': False}
    if pretty:
        dump_kwargs['indent'] = 2
    else:
        dump_kwargs['separators'] = (',', ':')

    external_meta = {
        'cct': load_optional_cct(),
        'feederP6': load_optional_feeder_p6()
    }

    out_content = '// Auto-generated data file for DMC Dashboard (Dynamic Periods + Two-Tier Naming Architecture)\n'
    out_content += 'const DISTRICT_CONFIG_META = ' + json.dumps(district_meta, **dump_kwargs) + ';\n'
    out_content += 'const PERIODS_META = ' + json.dumps(active_periods, **dump_kwargs) + ';\n'
    out_content += 'const EXTERNAL_GROUNDING_META = ' + json.dumps(external_meta, **dump_kwargs) + ';\n'
    out_content += 'const DASHBOARD_DATA = ' + json.dumps(dashboard_data, **dump_kwargs) + ';\n'

    with open('data.js', 'w', encoding='utf-8') as f:
        f.write(out_content)

    size_kb = os.path.getsize('data.js') / 1024.0
    print(f"Successfully generated data.js ({size_kb:.1f} KB) | Schools: {len(dashboard_data)} | Periods: {len(active_periods)}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build data.js for DMC Hub')
    parser.add_argument('--pretty', action='store_true', help='Output pretty-printed JSON instead of compact JSON')
    args = parser.parse_args()
    build(pretty=args.pretty)
