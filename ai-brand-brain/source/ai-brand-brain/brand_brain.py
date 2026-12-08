#!/usr/bin/env python3
"""Local Brand Brain records, checkpoints and faithful workbook exports. No network."""
import argparse
import copy
import collections
import datetime as dt
import hashlib
import html
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import uuid
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
XML = '{http://www.w3.org/XML/1998/namespace}'
STATUSES = {'unanswered', 'proposed', 'confirmed', 'needs_confirmation', 'not_applicable', 'skipped'}
SAFE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')
DOMAINS = ('facts', 'audience', 'voice', 'offers', 'rules', 'content', 'goals')

def unique_object(pairs):
    out={}
    for key,value in pairs:
        if key in out: raise ValueError('Duplicate JSON key: '+key)
        out[key]=value
    return out

def read(path):
    value=json.loads(pathlib.Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique_object)
    return expand_profile(value) if isinstance(value,dict) and value.get('schema_version')==2 else value

META_FIELDS={'F147','F148','F149'}
STATUS_MAP={'answers':'confirmed','proposed':'proposed','needs_confirmation':'needs_confirmation','not_applicable':'not_applicable','unanswered':'unanswered'}

def record_key(fid,eid='default'):
    return fid if eid=='default' else fid+'/'+eid

def expand_profile(raw):
    """Lossless compact storage; omitted fields are tracked unanswered via the book map."""
    if raw.get('schema_version')!=2: return copy.deepcopy(raw)
    if 'records' in raw: raise ValueError('Do not mix schema-1 records into the compact schema-2 profile')
    m,fields=mapping();out={k:copy.deepcopy(v) for k,v in raw.items() if k not in set(STATUS_MAP)|{'skipped','evidence','default_evidence','evidence_for','categories','entities','import_audit'}}
    out.update(schema_version=1,_storage_format='compact-v2',records=[])
    out['events']=out.get('events',[])
    if 'import_audit' in raw: out['import_audit']=copy.deepcopy(raw['import_audit'])
    def make(fid,eid):
        return {'field_id':fid,'entity_id':eid,'status':'unanswered','category':fields[fid]['category'],'value':'','source':'','confirmed_at':None}
    out['records']=[make(f['id'],'default') for f in m['fields']]
    for group,eids in raw.get('entities',{}).items():
        if group not in m['groups'] or not isinstance(eids,list) or len(eids)!=len(set(eids)): raise ValueError('Invalid compact entity list')
        for eid in eids:
            if eid=='default' or not isinstance(eid,str) or not SAFE.fullmatch(eid): raise ValueError('Invalid compact entity ID')
            out['records'].extend(make(fid,eid) for fid in m['groups'][group])
    by_key={record_key(r['field_id'],r['entity_id']):r for r in out['records']};seen=set()
    for bucket,status in STATUS_MAP.items():
        values=raw.get(bucket,{})
        if not isinstance(values,dict): raise ValueError('Compact '+bucket+' must be an object')
        for key,value in values.items():
            if key not in by_key or key in seen or key in META_FIELDS: raise ValueError('Unknown, duplicate or generated compact field: '+key)
            if not isinstance(value,str): raise ValueError('Compact answers must be text')
            seen.add(key);r=by_key[key]
            evidence_id=raw.get('evidence_for',{}).get(key,raw.get('default_evidence'))
            evidence=raw.get('evidence',{}).get(evidence_id,{})
            r.update(status=status,value=value,source=evidence.get('source',''),confirmed_at=evidence.get('confirmed_at'),category=raw.get('categories',{}).get(key,r['category']))
    for key in raw.get('skipped',[]):
        if key not in by_key or key in seen or key in META_FIELDS: raise ValueError('Invalid or duplicate skipped field')
        seen.add(key)
        evidence=raw.get('evidence',{}).get(raw.get('evidence_for',{}).get(key,raw.get('default_evidence')),{})
        by_key[key].update(status='skipped',source=evidence.get('source',''),confirmed_at=evidence.get('confirmed_at'),category=raw.get('categories',{}).get(key,by_key[key]['category']))
    for key in set(raw.get('evidence_for',{}))|set(raw.get('categories',{})):
        if key not in seen: raise ValueError('Evidence/category references an absent answer: '+key)
    if out.get('version',0)>0:
        stamp=out.get('updated_at')
        for fid,value in {'F147':'v'+str(out['version']),'F148':out.get('primary_home',''),'F149':str(stamp or '')[:10]}.items():
            by_key[fid].update(status='confirmed',value=value,source='Version metadata generated from this saved checkpoint',confirmed_at=stamp)
    return out

def compact_profile(data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m,fields=validate(data)
    out={k:copy.deepcopy(v) for k,v in data.items() if k not in {'records','_storage_format'}}
    out['schema_version']=2
    out['entities']={g:list(dict.fromkeys(r['entity_id'] for r in data['records'] if r['field_id'] in fids and r['entity_id']!='default')) for g,fids in m['groups'].items()}
    out.update({b:{} for b in STATUS_MAP});out['skipped']=[];out['evidence']={};out['evidence_for']={};out['categories']={}
    evidence_ids={};references={}
    reverse={v:k for k,v in STATUS_MAP.items()}
    for r in data['records']:
        if r['field_id'] in META_FIELDS: continue
        if r['status']=='unanswered' and not r.get('source') and not r.get('value') and r['category']==fields[r['field_id']]['category']: continue
        key=record_key(r['field_id'],r['entity_id'])
        if r['status']=='skipped':out['skipped'].append(key)
        else:out[reverse[r['status']]][key]=r['value']
        evidence=(r.get('source',''),r.get('confirmed_at'))
        if evidence not in evidence_ids:
            eid='e'+str(len(evidence_ids)+1);evidence_ids[evidence]=eid
            out['evidence'][eid]={'source':evidence[0],'confirmed_at':evidence[1]}
        references[key]=evidence_ids[evidence]
        if r['category']!=fields[r['field_id']]['category']:out['categories'][key]=r['category']
    default=collections.Counter(references.values()).most_common(1)
    out['default_evidence']=default[0][0] if default else None
    out['evidence_for']={k:v for k,v in references.items() if v!=out['default_evidence']}
    return out

def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'

def write(path, value):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = value if isinstance(value, str) else dump(value)
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')

def digest(data):
    value=expand_profile(data) if data.get('schema_version')==2 else copy.deepcopy(data)
    value.pop('_storage_format',None)
    value.pop('runtime_edition',None)
    value['records']=sorted(value['records'],key=lambda r:(r['field_id'],r['entity_id']))
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def mapping():
    m = read(ROOT / 'field-map.json')
    return m, {f['id']: f for f in m['fields']}

def validate(data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m, fields = mapping()
    if data.get('schema_version') != 1: raise ValueError('Unsupported answer-file version')
    if data.get('book_version') != m['book_version']: raise ValueError('Book and answer versions differ; map them before merging')
    if not isinstance(data.get('version'), int) or data['version'] < 0: raise ValueError('Invalid profile version')
    if not isinstance(data.get('name'), str): raise ValueError('Brand name must be text')
    if not SAFE.fullmatch(data.get('brand_id', '')): raise ValueError('Invalid brand ID')
    seen = set()
    for r in data['records']:
        fid, eid = r.get('field_id'), r.get('entity_id')
        if fid not in fields: raise ValueError('Unknown field: ' + str(fid))
        if not isinstance(eid, str) or not SAFE.fullmatch(eid): raise ValueError('Invalid entity ID')
        if not fields[fid]['repeat_group'] and eid != 'default': raise ValueError('This field is not repeatable: ' + fid)
        if (fid, eid) in seen: raise ValueError('Duplicate answer record')
        seen.add((fid, eid))
        if r.get('status') not in STATUSES: raise ValueError('Invalid answer status')
        if r['status']=='skipped' and not fields[fid]['optional']:
            raise ValueError('Main workbook fields cannot be skipped: '+fid)
        if r['status']=='not_applicable' and (not r.get('value','').strip() or not r.get('source')):
            raise ValueError('Not applicable needs the buyer-confirmed reason: '+fid)
        if not isinstance(r.get('value'), str) or not isinstance(r.get('source', ''), str): raise ValueError('Answer/source must be text')
        if fid in {'F061','F116'} and '\\n' in r['value'] and fid not in data.get('literal_escape_fields',[]):
            raise ValueError('Sign-off contains a literal newline escape. Save a real line break: '+fid)
        if r.get('category') not in {'fact', 'goal', 'plan', 'writing_sample', 'rule', 'source'}: raise ValueError('Invalid answer category')
        if r['status'] == 'confirmed' and (not r['value'].strip() or not r.get('confirmed_at') or not r.get('source')):
            raise ValueError('Confirmed answers need a value, source and confirmation date')
        if fields[fid]['category'] in {'goal', 'plan', 'writing_sample'} and r['category'] != fields[fid]['category']:
            raise ValueError('Keep goals, plans and writing samples labelled: ' + fid)
    for f in fields.values():
        if (f['id'], 'default') not in seen: raise ValueError('Missing tracked workbook field: ' + f['id'])
    if data['name']!=confirmed(data,'F001'): raise ValueError('Profile name and confirmed business name differ')
    for group, fids in m['groups'].items():
        entity_ids = {r['entity_id'] for r in data['records'] if r['field_id'] in fids}
        for eid in entity_ids:
            if any((fid, eid) not in seen for fid in fids): raise ValueError('Incomplete entity coverage: ' + group + '/' + eid)
    if data['version']>0:
        expected={'F147':'v'+str(data['version']),'F148':data.get('primary_home',''),'F149':str(data.get('updated_at',''))[:10]}
        for fid,value in expected.items():
            r=next((r for r in data['records'] if r['field_id']==fid and r['entity_id']=='default'),None)
            if not value or not r or r['status']!='confirmed' or r['value']!=value:
                raise ValueError('Version/home/date metadata must match the saved profile: '+fid)
    audit=data.get('import_audit')
    if audit:
        keys=audit.get('source_answer_keys',[])
        if not isinstance(keys,list) or len(keys)!=len(set(keys)) or ('source_answer_count' in audit and audit['source_answer_count']!=len(keys)): raise ValueError('Import source-answer inventory/count differs')
        records={record_key(r['field_id'],r['entity_id']):r for r in data['records']}
        exceptions={**audit.get('excluded',{}),**audit.get('removed_after_import',{})}
        for key in keys:
            if key in exceptions and isinstance(exceptions[key],str) and exceptions[key].strip(): continue
            if key not in records or records[key]['status']=='unanswered': raise ValueError('Imported source answer was lost: '+key)
    reviews=data.get('section_reviews',{});decisions=data.get('optional_decisions',{})
    if not isinstance(reviews,dict) or not isinstance(decisions,dict):raise ValueError('Section reviews and optional choices must be objects')
    main_names={f['section'] for f in fields.values() if not f['optional']}
    optional_names={f['section'] for f in fields.values() if f['optional']}
    for section,review in reviews.items():
        if section not in main_names or not isinstance(review,dict) or not isinstance(review.get('at'),str) or not review['at'].strip():raise ValueError('Section review needs its exact main-section name and at timestamp: '+str(section))
        if any(r['status'] not in {'confirmed','not_applicable'} for r in visible_records(data,fields) if fields[r['field_id']]['section']==section and not fields[r['field_id']]['optional']):raise ValueError('Reviewed section still has unresolved main answers: '+section)
    for section,decision in decisions.items():
        if section not in optional_names or not isinstance(decision,dict) or decision.get('choice') not in {'include','decline'} or not isinstance(decision.get('at'),str) or not decision['at'].strip():raise ValueError('Optional choice needs exact section, choice include/decline and at timestamp: '+str(section))
    final=data.get('final_review')
    if final is not None:
        if not isinstance(final,dict) or not isinstance(final.get('version'),int) or not isinstance(final.get('at'),str) or not final['at'].strip() or final['version']>data['version']:raise ValueError('Final review needs its approved answer version and at timestamp')
        if final['version']==data['version'] and not workflow(data)['ready_for_final_review']:raise ValueError('Final review cannot approve incomplete main reviews or optional choices')
    return m, fields

def lookup(data, fid, eid='default'):
    return next((r for r in data['records'] if r['field_id'] == fid and r['entity_id'] == eid), None)

def confirmed(data, fid, eid='default'):
    r = lookup(data, fid, eid)
    return r['value'] if r and r['status'] == 'confirmed' else ''

def entities(data, group, usable=False):
    m, _ = mapping(); fids = m['groups'][group]
    es = sorted({r['entity_id'] for r in data['records'] if r['field_id'] in fids and (not usable or r['status'] == 'confirmed')})
    real = [e for e in es if e != 'default']
    # A first, manually imported block may legitimately use default. Adding a
    # named block must not hide those answers; only empty placeholders disappear.
    meaningful_default = any(r['field_id'] in fids and r['entity_id']=='default' and
        (r.get('value','').strip() or r['status'] in {'not_applicable','skipped'}) and
        (not usable or r['status']=='confirmed') for r in data['records'])
    return (['default'] if meaningful_default else []) + real or ['default']

def offer_state(data, eid):
    status = confirmed(data, 'F082', eid).strip().lower()
    if status not in {'active', 'coming soon', 'paused', 'retired'}: return 'unconfirmed'
    return status

def apply_patch(data, patch, authorised=False):
    if data.get('schema_version')==2: data=expand_profile(data)
    m, fields = validate(data)
    if patch.get('base_version') != data['version']: raise ValueError('The saved version changed. Read it again and prepare a new patch.')
    if patch.get('base_hash') and patch['base_hash'] != digest(data): raise ValueError('Answer file changed at the same version; reconcile before saving.')
    out = copy.deepcopy(data); stamp = now(); touched = []
    out.pop('final_review',None)
    if patch.get('import_audit'):
        out['import_audit']=copy.deepcopy(patch['import_audit'])
    if patch.get('brand_id', data['brand_id']) != data['brand_id']: raise ValueError('This patch belongs to another brand')
    for change in patch.get('changes', []):
        fid = change['field_id']; eid = change.get('entity_id', 'default')
        if fid not in fields: raise ValueError('Unknown field ' + fid)
        field = fields[fid]
        if not SAFE.fullmatch(eid): raise ValueError('Invalid entity ID')
        if not field['repeat_group'] and eid != 'default': raise ValueError('Non-repeatable field')
        if field['repeat_group']:
            for gf in m['groups'][field['repeat_group']]:
                if lookup(out, gf, eid) is None:
                    out['records'].append({'field_id':gf,'entity_id':eid,'status':'unanswered','category':fields[gf]['category'],'value':'','source':'','confirmed_at':None})
        r = lookup(out, fid, eid)
        status = change.get('status', 'proposed')
        if r['status']=='confirmed' and status!='confirmed' and not authorised:
            raise ValueError('Keep the saved confirmed answer. Review the competing proposal before changing it: '+fid)
        if status in {'confirmed','not_applicable','skipped'} and not authorised: raise ValueError('Only explicitly user-confirmed answers or decisions may be saved as resolved')
        value = change.get('value', '')
        if not isinstance(value, str): raise ValueError('Answer values must be text')
        source = change.get('source', '')
        if status == 'confirmed' and not source: raise ValueError('Record the user/source that confirmed this answer')
        if status in {'unanswered', 'skipped'}: value = ''
        if status=='not_applicable' and (not value.strip() or not source): raise ValueError('Record the buyer-confirmed reason this does not apply')
        if status=='skipped' and not field['optional']: raise ValueError('Main fields cannot be skipped: '+fid)
        r.update(status=status, value=value, source=source, category=change.get('category', field['category']), confirmed_at=stamp if status == 'confirmed' else None)
        if status=='unanswered' and out.get('import_audit') and record_key(fid,eid) in out['import_audit'].get('source_answer_keys',[]):
            if not authorised or not source: raise ValueError('Clearing an imported answer needs an explicit buyer request and source')
            out['import_audit'].setdefault('removed_after_import',{})[record_key(fid,eid)]=source
        touched.append(fid + '/' + eid)
    for removal in patch.get('delete_entities', []):
        if not authorised: raise ValueError('Removing an entity needs an explicit user request')
        group, eid = removal['group'], removal['entity_id']
        if group not in m['groups'] or eid == 'default': raise ValueError('Invalid entity removal; clear default answers with changes instead')
        fids = m['groups'][group]
        if not any(r['entity_id']==eid and r['field_id'] in fids for r in out['records']): raise ValueError('Entity to remove was not found')
        if out.get('import_audit'):
            for fid in fids:
                if record_key(fid,eid) in out['import_audit'].get('source_answer_keys',[]):out['import_audit'].setdefault('removed_after_import',{})[record_key(fid,eid)]='Buyer explicitly requested entity removal'
        out['records'] = [r for r in out['records'] if not (r['entity_id'] == eid and r['field_id'] in fids)]
        for fid in fids: out.setdefault('section_reviews',{}).pop(fields[fid]['section'],None)
        touched.append('removed ' + group + '/' + eid)
    # An edit reopens its own section review, not the whole interview.
    for c in patch.get('changes',[]):
        out.setdefault('section_reviews',{}).pop(fields[c['field_id']]['section'],None)
    for decision in patch.get('optional_decisions',[]):
        if not authorised: raise ValueError('Optional-section choices need the buyer\'s decision')
        section=decision['section']; choice=decision['choice']
        if section not in {f['section'] for f in fields.values() if f['optional']} or choice not in {'include','decline'}: raise ValueError('Invalid optional-section decision')
        out.setdefault('optional_decisions',{})[section]={'choice':choice,'at':stamp}
        touched.append('optional '+section)
    for section in patch.get('approve_sections',[]):
        if not authorised: raise ValueError('Section review needs buyer approval')
        state=workflow(out)
        first=next((s for s in state['main_sections'] if not s['reviewed']),None)
        if not first or first['section']!=section: raise ValueError('Review main sections in book order; the next section is '+(first['section'] if first else 'none'))
        if first['remaining']: raise ValueError('Resolve the required fields before approving '+section)
        out.setdefault('section_reviews',{})[section]={'at':stamp}
        touched.append('reviewed '+section)
    if patch.get('review_complete'):
        if not authorised: raise ValueError('Final review needs explicit buyer approval')
        state=workflow(out)
        if not state['ready_for_final_review']: raise ValueError('Final review blocked: finish main fields, ordered section reviews and optional choices first')
        touched.append('final review')
    if not touched: raise ValueError('No changes supplied')
    out['name'] = confirmed(out, 'F001')
    if any(c.get('field_id')=='F148' and c.get('status')=='confirmed' for c in patch.get('changes',[])):
        out['primary_home']=confirmed(out,'F148')
    out['version'] += 1; out['updated_at'] = stamp
    for fid, value in {'F147':'v' + str(out['version']), 'F148':out['primary_home'], 'F149':stamp[:10]}.items():
        lookup(out, fid).update(value=value, status='confirmed', source='Version metadata generated from this saved checkpoint', confirmed_at=stamp, category='fact')
    # Store a terse change index, not old personal values. The caller can retain a private backup.
    out['events'].append({'version':out['version'],'at':stamp,'fields':touched})
    if patch.get('review_complete'): out['final_review']={'version':out['version'],'at':stamp}
    validate(out)
    return out

def workflow(data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m,fields=mapping(); visible=visible_records(data,fields)
    ordered=sorted(m['fields'],key=lambda f:f['slot'].get('body_index',min(f['slot'].get('body_indices',[99999]))))
    sections=list(dict.fromkeys(f['section'] for f in ordered if not f['optional']))
    resolved={'confirmed','not_applicable'}
    main=[]
    for section in sections:
        missing=[r['field_id']+'/'+r['entity_id'] for f in ordered if f['section']==section and not f['optional'] for r in visible if r['field_id']==f['id'] and r['status'] not in resolved]
        main.append({'section':section,'remaining':missing,'reviewed':section in data.get('section_reviews',{})})
    optional=list(dict.fromkeys(f['section'] for f in ordered if f['optional']))
    pending=[]
    for section in optional:
        choice=data.get('optional_decisions',{}).get(section,{}).get('choice')
        missing=[r['field_id']+'/'+r['entity_id'] for r in visible if fields[r['field_id']]['section']==section and fields[r['field_id']]['optional'] and r['status'] not in resolved|{'skipped'}]
        if choice not in {'include','decline'} or (choice=='include' and missing): pending.append({'section':section,'choice':choice,'remaining':missing})
    next_section=next((s for s in main if s['remaining'] or not s['reviewed']),None)
    ready=next_section is None and not pending
    return {'main_sections':main,'next_main_section':next_section,'optional_pending':pending,'ready_for_final_review':ready,'final_approved':ready and (data.get('final_review') or {}).get('version')==data['version']}

def summary(data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m, fields = validate(data)
    counts = {s:0 for s in sorted(STATUSES)}
    visible=visible_records(data,fields)
    for r in visible: counts[r['status']] += 1
    missing = [r['field_id'] + '/' + r['entity_id'] for r in visible if r['status'] not in {'confirmed','not_applicable'} and not fields[r['field_id']]['optional']]
    return {'brand':data['name'] or 'Not named yet','version':data['version'],'updated_at':data['updated_at'],'hash':digest(data),'counts':counts,'main_fields_remaining':missing,'workflow':workflow(data)}

def visible_records(data,fields):
    visible={g:set(entities(data,g)) for g in mapping()[0]['groups']}
    return [r for r in data['records'] if not fields[r['field_id']]['repeat_group'] or r['entity_id'] in visible[fields[r['field_id']]['repeat_group']]]

def references(data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m, fields = validate(data)
    head = f"Brand: {data['name'] or 'Not named yet'}\nAnswer version: v{data['version']}\nUpdated: {data['updated_at'] or 'Not saved yet'}\nBrand ID: {data['brand_id']}\n"
    pages = {d:'# ' + d.title() + '\n\n' + head + '\n' for d in DOMAINS}
    pages['offers'] += 'Only offers explicitly marked active below may be offered as currently available. Check dates before stating a price, bonus or deadline. Coming-soon, paused, retired and unconfirmed records are not currently purchasable.\n\n'
    for r in data['records']:
        if r['status'] != 'confirmed': continue
        f = fields[r['field_id']]; domain = f['domain']
        group = f['repeat_group']
        label = f['section'] + ' / ' + f['label']
        if group: label += ' [' + group + ': ' + r['entity_id'] + ']'
        tag = r['category'].upper()
        if group == 'offers': tag += '; OFFER ' + offer_state(data, r['entity_id']).upper()
        pages[domain] += f"## {label}\n\n{tag}; {r['field_id']}; confirmed {r['confirmed_at']}\n\n{r['value']}\n\n"
    for domain in DOMAINS:
        if not any(r['status']=='confirmed' and fields[r['field_id']]['domain']==domain for r in data['records']):
            pages[domain] += 'No buyer-confirmed answers in this section yet. Ask when needed; do not use template examples.\n'
    index = '# Current Brand Brain\n\n' + head + '\nPrimary editing home: ' + data['primary_home'] + '\n\n'
    index += 'Read this version and the relevant reference files for each task. All generated reference files must show this same answer version. If copies differ, stop and reconcile the canonical brand-data.json. A conversation draft or download does not prove the external master has been updated.\n\n'
    index += '\n'.join('- ' + d + '.md' for d in DOMAINS) + '\n\n'
    active = [(e,confirmed(data,'F086',e)) for e in entities(data,'offers',True) if offer_state(data,e)=='active' and confirmed(data,'F086',e)]
    index += '## Currently active offers\n\n' + ('\n'.join('- '+name+' ['+eid+']' for eid,name in active) if active else 'None confirmed as active yet.') + '\n'
    state=workflow(data)
    progress = '# Interview progress\n\n' + head + '\nFollow the main book sections in their original order. Park volunteered later answers without advancing past the earliest unresolved section. Review each completed section with the buyer. Optional sections require an include/decline choice. Partial work is a DRAFT, never a completed book.\n\n'
    next_section=state['next_main_section']
    progress += '## Next main section\n\n'+(next_section['section'] if next_section else 'Main section reviews complete')+'\n'
    if next_section:
        progress += 'Remaining main fields: '+(', '.join(next_section['remaining']) or 'None; buyer section review is next.')+'\n'
    progress += '\nReviewed main sections: '+(', '.join(s['section'] for s in state['main_sections'] if s['reviewed']) or 'None yet')+'\n'
    progress += '\nOptional sections still needing a decision or answers: '+(', '.join(s['section'] for s in state['optional_pending']) or 'None')+'\n'
    progress += '\nFinal approval current: '+str(state['final_approved'])+'.\n\nEvery workbook field remains tracked through field-map.json and the canonical profile. Omitted compact answers mean unanswered, not skipped. Compute full coverage from those files when reviewing or exporting; this short resume note is not an import audit.\n'
    return {**{d+'.md':v for d,v in pages.items()}, 'brand-index.md':index, 'progress.md':progress}

def sync(data, outdir):
    if data.get('schema_version')==2: data=expand_profile(data)
    target=pathlib.Path(outdir); target.mkdir(parents=True,exist_ok=True)
    runtime_files=references(data)
    if data.get('runtime_edition')=='gemini':runtime_files={n:v for n,v in runtime_files.items() if n not in {d+'.md' for d in DOMAINS}}
    for name, value in runtime_files.items(): write(target/name,value)
    # Commit marker last. Version/hash checks detect any interrupted generation.
    write(target/'brand-data.json',compact_profile(data) if data.get('_storage_format')=='compact-v2' else data)

def answer(data, f, eid='default'):
    r=lookup(data,f['id'],eid)
    if not r: return 'To confirm'
    if r['status']=='confirmed': return r['value']
    if r['status']=='not_applicable': return 'Not applicable — '+r['value']
    if r['status']=='skipped': return 'Intentionally skipped'
    return 'To confirm'

def put_text(element, value, bookmark=None, linker=None):
    ps=element.findall(W+'p') if element.tag==W+'tc' else [element]
    if not ps: raise ValueError('No editable paragraph in answer slot')
    first=ps[0]; ppr=copy.deepcopy(first.find(W+'pPr')); rp=copy.deepcopy(first.find('.//'+W+'rPr'))
    for p in ps[1:]: element.remove(p)
    for child in list(first): first.remove(child)
    lines=value.split('\n') if element.tag==W+'tc' else [value]
    last=first
    for n,line in enumerate(lines):
        target=first if n==0 else ET.SubElement(element,W+'p');last=target
        if ppr is not None:target.append(copy.deepcopy(ppr))
        if bookmark and n==0: ET.SubElement(target,W+'bookmarkStart',{W+'id':str(bookmark[0]),W+'name':bookmark[1]})
        segments=re.split(r'(https?://[^\s<>]+)',line) if linker else [line]
        for segment in segments:
            parent=target
            if linker and segment.startswith(('https://','http://')):
                parent=ET.SubElement(target,W+'hyperlink',{'{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id':linker(segment)})
            r=ET.SubElement(parent,W+'r')
            if rp is not None:r.append(copy.deepcopy(rp))
            for j,part in enumerate(segment.split('\n')):
                if j:ET.SubElement(r,W+'br')
                t=ET.SubElement(r,W+'t',{XML+'space':'preserve'});t.text=part
    if bookmark: ET.SubElement(last,W+'bookmarkEnd',{W+'id':str(bookmark[0])})

def workbook(data, output, draft=True):
    if data.get('schema_version')==2: data=expand_profile(data)
    if not draft and not workflow(data)['final_approved']: raise ValueError('FINAL workbook blocked until the completion gates and final review pass')
    m, fields=validate(data); source=ROOT/'source-book.docx'
    if hashlib.sha256(source.read_bytes()).hexdigest()!=m['source_sha256']: raise ValueError('The workbook template changed; remap it before exporting')
    with zipfile.ZipFile(source) as z:
        contents={n:z.read(n) for n in z.namelist()}
    relpath='word/_rels/document.xml.rels';relroot=ET.fromstring(contents[relpath]);rel_ns='{http://schemas.openxmlformats.org/package/2006/relationships}'
    link_cache={}
    def linker(url):
        if url not in link_cache:
            rid='rIdBrandBrain'+str(len(link_cache)+1)
            ET.SubElement(relroot,rel_ns+'Relationship',{'Id':rid,'Type':'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink','Target':url,'TargetMode':'External'})
            link_cache[url]=rid
        return link_cache[url]
    links_enabled=confirmed(data,'F144').strip().lower() not in {'n','no','false','no hyperlinks'}
    namespaces={}
    for _, pair in ET.iterparse(io.BytesIO(contents['word/document.xml']),events=['start-ns']):
        prefix,uri=pair; namespaces[prefix]=uri
        if not re.fullmatch(r'ns\d+',prefix): ET.register_namespace(prefix,uri)
    tree=ET.fromstring(contents['word/document.xml']); body=tree.find(W+'body'); original=list(body); tables=body.findall(W+'tbl'); bookmark_id=50000
    def fill(table,f,eid):
        nonlocal bookmark_id
        cell=table.findall(W+'tr')[0].findall(W+'tc')[f['slot']['cell']]
        bookmark_id+=1
        put_text(cell,answer(data,f,eid),(bookmark_id,'bb_'+f['id']+'__'+eid),linker if links_enabled else None)
    # Fill repeated groups by cloning their complete source pattern, including gaps.
    repeat_ids=set()
    for group,fids in m['groups'].items():
        fs=[fields[x] for x in fids]; repeat_ids.update(fids)
        start=min(f['slot']['body_index'] for f in fs); end=max(f['slot']['body_index'] for f in fs)
        originals=original[start:end+1]; insertion=list(body).index(originals[0])
        for item in originals: body.remove(item)
        for eid in entities(data,group,True):
            block=[copy.deepcopy(e) for e in originals]
            for f in fs: fill(block[f['slot']['body_index']-start],f,eid)
            if len(entities(data,group,True))>1:
                p=ET.Element(W+'p');rr=ET.SubElement(p,W+'r');ET.SubElement(rr,W+'t').text=group.title()+' — '+eid
                body.insert(insertion,p);insertion+=1
            for item in block: body.insert(insertion,item);insertion+=1
    for f in m['fields']:
        if f['id'] in repeat_ids: continue
        slot=f['slot']
        if slot['type']=='table': fill(tables[slot['table_index']],f,'default')
        elif f['kind']=='rule':
            # Retain authored teaching rules until the buyer explicitly adopts/replaces them.
            val=confirmed(data,f['id'])
            if val:
                put_text(original[slot['body_indices'][0]],val)
                for bi in slot['body_indices'][1:]:
                    if original[bi] in list(body): body.remove(original[bi])
        else: put_text(original[slot['body_indices'][0]],answer(data,f),linker=linker if links_enabled else None)
    for bi in m['title_slots']: put_text(original[bi],('DRAFT — ' if draft else '')+(data['name']+' ' if data['name'] else '')+'AI Brand Brain')
    # Keep short answer rows together. Long samples remain flowing paragraphs and may span pages.
    for row in tree.iter(W+'tr'):
        value=''.join(x.text or '' for x in row.iter(W+'t'))
        if len(value)<800:
            pr=row.find(W+'trPr')
            if pr is None:pr=ET.Element(W+'trPr');row.insert(0,pr)
            cant=pr.find(W+'cantSplit')
            if cant is None:cant=ET.SubElement(pr,W+'cantSplit')
            cant.set(W+'val','1')
    xml=ET.tostring(tree,encoding='utf-8',xml_declaration=True)
    # Preserve prefixes referenced only by compatibility attributes, which ElementTree otherwise drops.
    for prefix,uri in namespaces.items():
        attr=('xmlns:'+prefix if prefix else 'xmlns').encode()
        if attr+b'=' not in xml.split(b'>',2)[1]:
            start=xml.find(b'<',xml.find(b'?>')+2);at=xml.find(b'>',start)
            xml=xml[:at]+b' '+attr+b'="'+uri.encode()+b'"'+xml[at:]
    contents['word/document.xml']=xml
    if link_cache:
        ET.register_namespace('',rel_ns[1:-1])
        contents[relpath]=ET.tostring(relroot,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
        for n,value in contents.items(): z.writestr(n,value)

def import_book(path, data):
    if data.get('schema_version')==2: data=expand_profile(data)
    m,fields=validate(data)
    with zipfile.ZipFile(path) as z: root=ET.fromstring(z.read('word/document.xml'))
    body=root.find(W+'body'); tables=body.findall(W+'tbl'); candidates=[]; tagged=False
    def text(e,strip=True):
        ps=e.findall(W+'p') if e.tag==W+'tc' else [e]
        value='\n'.join(''.join((n.text or '') if n.tag==W+'t' else '\n' if n.tag==W+'br' else '\t' if n.tag==W+'tab' else '' for n in p.iter()) for p in ps)
        return value.strip() if strip else value
    for table in tables:
        for cell in table.findall('.//'+W+'tc'):
            marks=[x.get(W+'name','') for x in cell.iter(W+'bookmarkStart')]
            for mark in marks:
                mt=re.fullmatch(r'bb_([FR]\d{3})__([A-Za-z0-9_-]+)',mark)
                if mt and mt[1] in fields:
                    candidates.append((mt[1],mt[2],text(cell,False)));tagged=True
    if not tagged:
        ordered=sorted((f for f in m['fields'] if f['slot']['type']=='table'),key=lambda f:f['slot']['table_index'])
        def matches(table,f):
            rows=table.findall(W+'tr')
            if len(rows)!=1:return False
            cells=rows[0].findall(W+'tc')
            return len(cells)==f['slot']['cell']+1 and (len(cells)==1 or text(cells[0]).rstrip(':').strip()==f['label'])
        # Allow complete copied repeat blocks in an otherwise unchanged manual
        # workbook. Validate every label before consuming a block; never guess
        # shifted table offsets or silently drop an extra audience/offer.
        ti=0;fi=0;blocks=[]
        while fi<len(ordered):
            f=ordered[fi];group=f['repeat_group']
            block=[x for x in ordered if group and x['repeat_group']==group] if group else [f]
            if ordered[fi:fi+len(block)]!=block:raise ValueError('Non-contiguous repeat group; use a manual section map')
            found=[]
            while ti+len(block)<=len(tables) and all(matches(tables[ti+j],x) for j,x in enumerate(block)):
                found.append(tables[ti:ti+len(block)]);ti+=len(block)
                if not group:break
            if not found:raise ValueError('Book field order or block layout differs; read and map sections manually rather than guessing table positions')
            for bi,source_block in enumerate(found):
                eid=(group.rstrip('s')+'-'+str(bi+1)) if group and len(found)>1 else 'default'
                for x,table in zip(block,source_block):
                    cells=table.findall(W+'tr')[0].findall(W+'tc')
                    blocks.append((x['id'],eid,text(cells[-1],False)))
            fi+=len(block)
        if ti!=len(tables):raise ValueError('Unmapped tables remain; read and map sections manually instead of claiming a complete import')
        # Manual copies have no stable hidden entity IDs. Match unique names to
        # existing records before applying a re-import, so reordering offers does
        # not overwrite a different offer's history.
        identities={'audience':'F020','offers':'F086','freebies':'F095','partners':'F099'}
        resolved={}
        for group,name_fid in identities.items():
            occupied=set(entities(data,group));assigned=set()
            for fid,eid,value in blocks:
                if fid!=name_fid:continue
                name=value.strip().casefold()
                if not name or name==fields[fid]['prompt'].strip().casefold():continue
                hits=[e for e in occupied if confirmed(data,name_fid,e).strip().casefold()==name]
                if len(hits)>1:raise ValueError('Multiple saved entities have this name; ask which one the manual block belongs to')
                target=hits[0] if hits else eid
                if not hits and any(r['field_id'] in m['groups'][group] and r['entity_id']==target and (r.get('value','').strip() or r['status'] not in {'unanswered'}) for r in data['records']):
                    i=1
                    while group.rstrip('s')+'-'+str(i) in occupied|assigned:i+=1
                    target=group.rstrip('s')+'-'+str(i)
                if target in assigned:raise ValueError('Repeated manual blocks have ambiguous duplicate names; map them with the buyer')
                resolved[(group,eid)]=target;assigned.add(target)
        blocks=[(fid,resolved.get((fields[fid]['repeat_group'],eid),eid),value) for fid,eid,value in blocks]
        candidates.extend(blocks)
    # Outside-table source fields use unique preceding headings, never brittle global paragraph offsets.
    headings={'Home Page':'F194','About Page':'F195','Competitor Gap Analysis':'F196','Sitemap':'F197'}
    current=None
    for element in list(body):
        if element.tag!=W+'p': continue
        ppr=element.find(W+'pPr'); style=ppr.find(W+'pStyle') if ppr is not None else None
        value=text(element)
        if style is not None and 'heading' in style.get(W+'val','').lower(): current=headings.get(value)
        elif current and value:
            candidates.append((current,'default',value));current=None
    children=list(body)
    def heading(element):
        if element.tag!=W+'p': return None
        ppr=element.find(W+'pPr');style=ppr.find(W+'pStyle') if ppr is not None else None
        mt=re.search(r'heading\s*([1-6])',style.get(W+'val',''),re.I) if style is not None else None
        return int(mt[1]) if mt else None
    with zipfile.ZipFile(ROOT/'source-book.docx') as template_zip:
        template_children=list(ET.fromstring(template_zip.read('word/document.xml')).find(W+'body'))
    for f in m['fields']:
        if f['kind']!='rule' or f['slot']['type']!='paragraph':continue
        first=f['slot']['body_indices'][0]
        expected_level=next((heading(e) for e in reversed(template_children[:first]) if heading(e)),None)
        indices=[i for i,e in enumerate(children) if heading(e)==expected_level and text(e)==f['label']]
        if len(indices)!=1:continue
        start=indices[0];level=heading(children[start]);values=[]
        for element in children[start+1:]:
            hl=heading(element)
            if hl and hl<=level:break
            value=text(element) if element.tag==W+'p' else ''
            if value:values.append(value)
        if values:candidates.append((f['id'],'default','\n'.join(values)))
    changes=[]
    for fid,eid,value in candidates:
        f=fields[fid]
        if not value or value in {'To confirm','Not applicable','Intentionally skipped'} or re.sub(r'\s+',' ',value).strip()==re.sub(r'\s+',' ',f['prompt']).strip(): continue
        # A mixed answered/prompt field must be reviewed, not silently accepted or dropped.
        changes.append({'field_id':fid,'entity_id':eid,'status':'proposed','value':value,'source':'Imported from supplied workbook: '+pathlib.Path(path).name,'category':f['category']})
    source_keys=[record_key(c['field_id'],c['entity_id']) for c in changes if c['field_id'] not in META_FIELDS]
    audit={'source':pathlib.Path(path).name,'source_answer_keys':source_keys,'source_answer_count':len(source_keys),'excluded':{},'removed_after_import':{}}
    return {'base_version':data['version'],'base_hash':digest(data),'brand_id':data['brand_id'],'changes':changes,'import_audit':audit}

def export(data, directory, want_pdf=False, final=False, target='standard'):
    if data.get('schema_version')==2: data=expand_profile(data)
    validate(data)
    if target not in {'standard','gemini-chat'}: raise ValueError('Unknown export target')
    if final and not workflow(data)['final_approved']: raise ValueError('FINAL export blocked. Resolve all main fields, approve sections in order, offer all optional sections and obtain final buyer review. Use a DRAFT checkpoint to pause.')
    gem_entry=ROOT/'gemini-entrypoint.md'
    if target=='gemini-chat' and not gem_entry.exists():
        gem_entry=ROOT/'SKILL.md'
        if not gem_entry.exists() or 'Gemini edition' not in gem_entry.read_text():
            raise ValueError('The Gemini installation entrypoint is missing; preserve the original package instead of guessing its instructions')
    out=pathlib.Path(directory);out.mkdir(parents=True,exist_ok=True)
    if (out/'ai-brand-brain').resolve()==ROOT.resolve(): raise ValueError('Choose a separate export folder so the installed source package is preserved.')
    stem=re.sub(r'[^A-Za-z0-9_-]+','-',data['name'] or 'My-Brand').strip('-')+'-Brand-Brain-v'+str(data['version'])+('-FINAL' if final else '-DRAFT')
    install_data=copy.deepcopy(data)
    install_data['runtime_edition']='gemini' if target=='gemini-chat' else 'standard'
    sync(install_data,out/'ai-brand-brain')
    for p in ROOT.iterdir():
        if p.is_file() and p.name not in set(references(data))|{'brand-data.json'} and not (target=='gemini-chat' and (p.suffix=='.py' or p.name in {'gemini-entrypoint.md','SKILL.md'})):
            shutil.copyfile(p,out/'ai-brand-brain'/p.name)
    if target=='gemini-chat':
        shutil.copyfile(gem_entry,out/'ai-brand-brain/SKILL.md')
        for p in (out/'ai-brand-brain').glob('*.py'): p.unlink()
        for domain in DOMAINS:
            if (out/'ai-brand-brain'/(domain+'.md')).exists():(out/'ai-brand-brain'/(domain+'.md')).unlink()
    docx=out/(stem+'.docx');workbook(data,docx,draft=not final)
    m,fields=mapping(); lines=['# '+('FINAL' if final else 'DRAFT')+' — '+(data['name'] or 'My Brand')+' Brand Brain','',f"Version v{data['version']} | Updated {data['updated_at'] or 'Not saved yet'}",'','Unanswered fields are marked To confirm. Template examples are excluded.','']
    for f in m['fields']:
        eids=entities(data,f['repeat_group'],True) if f['repeat_group'] else ['default']
        for eid in eids:
            label=f['section']+' / '+f['label']+(' ['+eid+']' if f['repeat_group'] else '')
            val=answer(data,f,eid)
            if f['kind']=='rule' and not confirmed(data,f['id'],eid): val='To confirm — review the authored rule in the editable book.'
            lines.extend(['## '+label,'',val,''])
    write(out/(stem+'.md'),'\n'.join(lines));write(out/(stem+'.json'),compact_profile(data) if data.get('_storage_format')=='compact-v2' else data)
    def html_text(line):
        return ''.join('<a href="'+html.escape(s,quote=True)+'">'+html.escape(s)+'</a>' if s.startswith(('http://','https://')) else html.escape(s) for s in re.split(r'(https?://[^\s<>]+)',line))
    content='\n'.join('<p>'+html_text(line)+'</p>' if not line.startswith('#') else ('<h1>' if line.startswith('# ') else '<h2>')+html.escape(line.lstrip('# '))+('</h1>' if line.startswith('# ') else '</h2>') for line in lines if line)
    write(out/(stem+'.html'),'<!doctype html><html lang="en"><meta charset="utf-8"><title>'+html.escape(data['name'] or 'My Brand')+' Brand Brain</title><style>body{font:12pt Arial;max-width:55em;margin:2em auto;line-height:1.5;padding:0 1em}h1,h2{color:#111}p{white-space:pre-wrap;overflow-wrap:anywhere}@media print{h2{break-after:avoid}body{margin:1cm}}</style>'+content+'</html>')
    archive=out/(stem+'.skill')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted((out/'ai-brand-brain').iterdir()):
            if p.is_file(): z.write(p,'ai-brand-brain/'+p.name)
    if target=='standard':
        # The buyer owns a portable master, not a personalised installed skill.
        master=out/'My Brand Brain'
        if master.exists(): raise ValueError('Choose a new export directory; existing master was not overwritten.')
        master.mkdir()
        folder_sync(data,master)
        write(master/'START HERE.md', '''# My Brand Brain
This private master is the sole live answer store. Keep it in a local folder, private Google Drive folder or private GitHub repository. Connect the exact location and save the locator and retrieval instruction in your AI's persistent account preferences. Read Reference/brand-index.md and relevant current references for routine business tasks. For lasting changes, use Method/brand_brain.py folder-save with current version/hash and a confirmed patch; verify readback. Never use this ZIP as an installed personalised skill. See Method/platform-setup.md.
''')
        method=master/'Method';method.mkdir()
        for name in ('SKILL.md','brand_brain.py','field-map.json','field-index.md','source-book.docx','book-fields.md','interview.md','data-format.md','saving-and-exports.md','platform-setup.md','use-and-update.md','section-guide.md'):
            shutil.copyfile(ROOT/name,method/name)
        with zipfile.ZipFile(out/(stem+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(master.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(out).as_posix())
        archive.unlink()
    else:
        shutil.copyfile(archive,out/(stem+'.zip'))
    pdf_path=None
    pdf_warning=None
    if want_pdf:
        office=shutil.which('soffice') or shutil.which('libreoffice')
        if not office: pdf_warning='PDF conversion unavailable. Use the exact completed DOCX in a supported PDF renderer; do not claim PDF generated.'
        if office:
            with tempfile.TemporaryDirectory(prefix='brand-brain-lo-') as profile:
                cmd=[office,'-env:UserInstallation='+pathlib.Path(profile).as_uri(),'--headless','--convert-to','pdf','--outdir',str(out.resolve()),str(docx.resolve())]
                try: subprocess.run(cmd,check=True,timeout=90,capture_output=True)
                except subprocess.SubprocessError:
                    pdf_warning='PDF conversion failed. Use a supported DOCX renderer; PDF not verified.'
            if not pdf_warning:
                pdf_path=out/(stem+'.pdf')
                if not pdf_path.exists() or not pdf_path.read_bytes().startswith(b'%PDF'):
                    pdf_warning='PDF output was not created';pdf_path=None
    rendered={(r['field_id'],r['entity_id']):r['value'] for r in import_book(docx,data)['changes']}
    mismatches=[record_key(r['field_id'],r['entity_id']) for r in data['records'] if r['status']=='confirmed' and rendered.get((r['field_id'],r['entity_id']))!=r['value']]
    if mismatches:raise ValueError('Generated Word book differs from saved answers: '+', '.join(mismatches))
    payload=[out/(stem+ext) for ext in (['.docx','.md','.html','.json','.zip']+(['.skill'] if target=='gemini-chat' else []))]+([pdf_path] if pdf_path else [])
    manifest={'target':target,'status':'FINAL' if final else 'DRAFT','workflow':workflow(data),'brand':data['name'],'brand_id':data['brand_id'],'version':data['version'],'updated_at':data['updated_at'],'data_hash':digest(data),'docx_confirmed_values_verified':sum(r['status']=='confirmed' for r in data['records']),'pdf_generated':bool(pdf_path),'pdf_warning':pdf_warning,'pdf_content_and_link_verification':'Required separately' if pdf_path else 'Not generated','files':[]}
    for p in payload:
        manifest['files'].append({'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    write(out/'export-manifest.json',manifest)
    owner=out/(stem+'-owner-download.zip')
    with zipfile.ZipFile(owner,'w',zipfile.ZIP_DEFLATED) as z:
        for p in payload+[out/'export-manifest.json']:z.write(p,p.name)
    return {'directory':str(out),'version':data['version'],'pdf':str(pdf_path) if pdf_path else None,'pdf_warning':pdf_warning,'owner_bundle':str(owner),'files':manifest['files']}

def folder_sync(data, folder):
    folder=pathlib.Path(folder)
    files=references(data)
    for name,value in files.items():
        write(folder/'Reference'/name,value)
    write(folder/'brand-data.json',compact_profile(expand_profile(data) if data.get('schema_version')==2 else data))

def starter(folder):
    folder=pathlib.Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    raw=read(ROOT/'brand-data.json')
    if raw['version'] != 0 or raw.get('answers'): raise ValueError('Starter requires the blank distribution template')
    raw['brand_id']='brand-'+uuid.uuid4().hex
    raw['primary_home']='My Brand Brain external folder'
    folder_sync(raw,folder)
    write(folder/'START HERE.md',"""# My Brand Brain
This folder is the sole live answer store. Choose local storage, private Google Drive or private GitHub. Connect this exact master to your AI and save its locator and retrieval rule in persistent account preferences. Verify in a fresh normal chat; see Method/platform-setup.md. Read Reference/brand-index.md and only the relevant domain references for everyday tasks. Check versions and brand ID. For permanent approved changes, read brand-data.json, preserve unrelated records, increment the version once, regenerate references, and verify from disk. Use Method/brand_brain.py folder-save --folder with a confirmed patch and current base version/hash. Never edit both apps concurrently. Do not use an installed skill or workbook snapshot as the master.
""")
    method=folder/'Method';method.mkdir()
    for name in ('SKILL.md','brand_brain.py','field-map.json','field-index.md','source-book.docx','book-fields.md','interview.md','data-format.md','saving-and-exports.md','platform-setup.md','use-and-update.md','section-guide.md'):
        shutil.copyfile(ROOT/name,method/name)
    return {'folder':str(folder),'version':0}

def folder_save(folder, patch, authorised):
    folder=pathlib.Path(folder)
    if not (folder/'START HERE.md').is_file() or not (folder/'Reference'/'brand-index.md').is_file(): raise ValueError('Not a supported master folder')
    if not patch.get('base_hash'): raise ValueError('Current base_hash required')
    lock=folder/'.brand-brain-write.lock'
    lock.mkdir()
    try:
        data=read(folder/'brand-data.json')
        changed=apply_patch(data,patch,authorised)
        folder_sync(changed,folder)
        reread=read(folder/'brand-data.json')
        if digest(reread)!=digest(changed): raise ValueError('Saved canonical readback mismatch')
        for name,value in references(changed).items():
            if (folder/'Reference'/name).read_text()!=value: raise ValueError('Reference readback mismatch: '+name)
        return summary(reread)
    finally:
        lock.rmdir()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',default=str(ROOT.parent/'brand-data.json' if ROOT.name=='Method' else ROOT/'brand-data.json'))
    sub=p.add_subparsers(dest='command',required=True)
    t=sub.add_parser('starter');t.add_argument('--folder',required=True)
    f=sub.add_parser('folder-save');f.add_argument('--folder',required=True);f.add_argument('--patch',required=True);f.add_argument('--confirmed-by-user',action='store_true')
    sub.add_parser('check');s=sub.add_parser('sync');s.add_argument('--out',required=True)
    a=sub.add_parser('apply');a.add_argument('--patch',required=True);a.add_argument('--out',required=True);a.add_argument('--confirmed-by-user',action='store_true');a.add_argument('--preview',action='store_true')
    e=sub.add_parser('export');e.add_argument('--out',required=True);e.add_argument('--pdf',action='store_true');e.add_argument('--final',action='store_true');e.add_argument('--target',choices=['standard','gemini-chat'],default='standard')
    i=sub.add_parser('import-book');i.add_argument('--input',required=True);i.add_argument('--out',required=True)
    args=p.parse_args()
    if args.command=='starter': print(dump(starter(args.folder)));return
    if args.command=='folder-save': print(dump(folder_save(args.folder,read(args.patch),args.confirmed_by_user)));return
    data=read(args.profile)
    if args.command=='check': result=summary(data)
    elif args.command=='sync': sync(data,args.out);result=summary(data)
    elif args.command=='apply':
        changed=apply_patch(data,read(args.patch),args.confirmed_by_user)
        if not args.preview: sync(changed,args.out)
        result={'preview':args.preview,**summary(changed)}
    elif args.command=='import-book':
        result=import_book(args.input,data);write(args.out,result);result={'candidates':len(result['changes']),'path':args.out,'status':'proposed, not confirmed'}
    else: result=export(data,args.out,args.pdf,args.final,args.target)
    print(dump(result))

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:
        print('Brand Brain: '+str(e),file=sys.stderr);sys.exit(2)
