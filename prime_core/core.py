"""Deterministic evidence checks. No network, credentials, or model execution."""
from __future__ import annotations
import json
import re
import hashlib
import math
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

MAX_INPUT = 1_000_000
MAX_ITEMS = 100
ATOM = '{http://www.w3.org/2005/Atom}'
ID = re.compile(r'[a-zA-Z0-9_-]{1,64}\Z')

def read_bounded(path: Path, limit: int = MAX_INPUT) -> bytes:
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('input_too_large')
    return data

def read_json(path: Path):
    def pairs(entries):
        result = {}
        for key, value in entries:
            if key in result:
                raise ValueError('duplicate_json_key')
            result[key] = value
        return result
    def invalid_constant(_):
        raise ValueError('nonfinite_json_number')
    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError('nonfinite_json_number')
        return number
    return json.loads(read_bounded(path).decode("utf-8-sig"), object_pairs_hook=pairs,
                      parse_constant=invalid_constant, parse_float=finite_float)

def require_text(value, field, limit=8000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError('invalid_' + field)
    return value

def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError('invalid_id')
    return value

def safe_reference(value):
    """Syntax check only; does not open URLs or certify safety/ownership."""
    if (not isinstance(value, str) or len(value) > 2048 or '\\' in value
            or any(c.isspace() or ord(c)<32 or ord(c)==127 for c in value)):
        return False
    try:
        p = urlsplit(value)
        return (p.scheme == 'https' and bool(p.hostname) and '.' in p.hostname
                and p.username is None and p.password is None and p.port in (None, 443))
    except ValueError:
        return False

def evaluate_case(case):
    """Check literal quotations and references; never certify factual truth."""
    if not isinstance(case, dict):
        raise ValueError('invalid_case')
    case_id = identifier(case.get('case_id'))
    language = case.get('language')
    if language not in ('pt-BR', 'en'):
        raise ValueError('unsupported_language')
    require_text(case.get('prompt'), 'prompt')
    require_text(case.get('response'), 'response')
    sources = case.get('sources')
    claims = case.get('claims')
    if not isinstance(sources, list) or not 1 <= len(sources) <= 20:
        raise ValueError('invalid_sources')
    if not isinstance(claims, list) or not 1 <= len(claims) <= 50:
        raise ValueError('invalid_claims')
    source_map = {}
    for src in sources:
        if not isinstance(src, dict):
            raise ValueError('invalid_source')
        sid = identifier(src.get('id'))
        if sid in source_map:
            raise ValueError('duplicate_source_id')
        source_map[sid] = require_text(src.get('text'), 'source_text', 50_000)
    decisions, seen = [], set()
    for claim in claims:
        if not isinstance(claim, dict):
            raise ValueError('invalid_claim')
        cid = identifier(claim.get('id'))
        if cid in seen:
            raise ValueError('duplicate_claim_id')
        seen.add(cid)
        require_text(claim.get('text'), 'claim_text')
        refs = claim.get('evidence', [])
        if not isinstance(refs, list) or len(refs) > 20:
            raise ValueError('invalid_evidence')
        checks = []
        for ref in refs:
            if not isinstance(ref, dict):
                raise ValueError('invalid_reference')
            sid = identifier(ref.get('source_id'))
            quote = require_text(ref.get('quote'), 'quote', 2000)
            verdict = ('unknown_source' if sid not in source_map else
                       'literal_match' if quote in source_map[sid] else 'quote_not_found')
            checks.append({'source_id': sid, 'check': verdict})
        status = ('no_evidence' if not checks else 'literal_match' if all(c['check']=='literal_match' for c in checks)
                  else 'evidence_issue')
        decisions.append({'claim_id':cid,'status':status,'checks':checks,'human_review_required':True})
    matched = sum(d['status']=='literal_match' for d in decisions)
    return {'case_id':case_id,'language':language,'claim_count':len(decisions),
            'claims_with_all_quotes_matched':matched,'literal_match_rate':matched/len(decisions),
            'claims':decisions,'factual_truth_verified':False,'human_review_required':True,
            'model_calls':0,'external_actions':0,
            'note':'Literal quotation matching is not entailment, truth, or overall response quality.'}

def parse_snapshot(raw):
    """Limited UTF-8 RSS/Atom parsing; snapshots only, no network."""
    if not isinstance(raw, bytes):
        raise ValueError('snapshot_unavailable')
    if len(raw) > MAX_INPUT:
        raise ValueError('input_too_large')
    decoded = raw.decode('utf-8-sig')
    if '\x00' in decoded or re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b', decoded, re.I):
        raise ValueError('xml_declaration_forbidden')
    # ElementTree accepts a Unicode string even when its XML declaration
    # claims a different encoding. Enforce the byte-level UTF-8 contract first.
    declaration = re.match(r'<\?xml\s+([^?]*)\?>', decoded)
    if declaration:
        encoding = re.search(r'''\bencoding\s*=\s*(['"])([^'"]+)\1''', declaration.group(1))
        if encoding and encoding.group(2).lower() != 'utf-8':
            raise ValueError('unsupported_xml_encoding')
    root = ET.fromstring(decoded)
    if root.tag == 'rss':
        if root.get('version') != '2.0':
            raise ValueError('unsupported_rss_version')
        channels = root.findall('channel')
        if len(channels) != 1:
            raise ValueError('invalid_rss_channel_count')
        if root.findall('item'):
            raise ValueError('misplaced_rss_item')
        entries = channels[0].findall('item')
        def fields(x): return (x.findtext('title',''), x.findtext('link',''))
    elif root.tag == ATOM+'feed':
        entries = root.findall(ATOM+'entry')
        def fields(x):
            link = next((n.get('href','') for n in x.findall(ATOM+'link') if n.get('rel','alternate')=='alternate'),'')
            return x.findtext(ATOM+'title',''), link
    else:
        raise ValueError('unsupported_feed')
    if len(entries)>MAX_ITEMS:
        raise ValueError('too_many_items')
    return [{'title':title.strip()[:500],'url':url.strip()} for title,url in map(fields, entries)]

def collect_snapshots(snapshots, seen=()):
    """Collect independent source outcomes, without leaking raw feed content to report."""
    if not isinstance(snapshots, dict) or not 1 <= len(snapshots) <= 20:
        raise ValueError('invalid_snapshot_count')
    memory=set(seen); report=[]; counts={'received':0,'new':0,'duplicate':0,'invalid':0}
    for name, raw in snapshots.items():
        identifier(name)
        try:
            rows=parse_snapshot(raw)
        except (ValueError, ET.ParseError) as exc:
            # Store controlled error codes, never the untrusted payload.
            code = 'invalid_xml_or_encoding' if isinstance(exc,(ET.ParseError,UnicodeError)) else str(exc)
            report.append({'source_id':name,'ok':False,'error_code':code});continue
        report.append({'source_id':name,'ok':True,'items':len(rows)})
        for item in rows:
            counts['received']+=1
            if not item['title'] or not safe_reference(item['url']):
                counts['invalid']+=1;continue
            # Preserve case-sensitive paths and query values; do not normalize the whole URL.
            uid=hashlib.sha256(item['url'].encode('utf-8')).hexdigest()
            if uid in memory: counts['duplicate']+=1;continue
            memory.add(uid);counts['new']+=1
    good=sum(r['ok'] for r in report)
    status='healthy' if good==len(report) else 'partial_error' if good else 'all_sources_failed'
    return {'status':status,'sources_ok':good,'sources_total':len(report),'availability':good/len(report),
            'counts':counts,'sources':report,'human_review_required':True,'model_calls':0,'external_actions':0},memory

def exit_status(report):
    """Data health is separate from software regression success."""
    return {'healthy':0,'partial_error':2,'all_sources_failed':3}[report['status']]
