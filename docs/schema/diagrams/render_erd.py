from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
def start(w,h,title):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#ffffff"/><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="#172b4d"/></marker></defs><style>text{{font-family:Arial,Helvetica,sans-serif;fill:#111827}}.title{{font-size:32px;font-weight:bold}}.name{{font-size:25px;font-weight:bold;fill:#ffffff}}.row{{font-size:22px}}.label{{font-size:20px;font-weight:bold}}</style>',f'<text x="36" y="45" class="title">{escape(title)}</text>']
def box(s,x,y,w,name,rows):
 h=58+len(rows)*34+12
 s.extend([f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#f1f5f9" stroke="#172b4d" stroke-width="2"/>',f'<path d="M{x+9} {y} H{x+w-9} Q{x+w} {y} {x+w} {y+9} V{y+54} H{x} V{y+9} Q{x} {y} {x+9} {y} Z" fill="#172b4d"/>',f'<text x="{x+18}" y="{y+36}" class="name">{escape(name)}</text>'])
 for i,r in enumerate(rows):s.append(f'<text x="{x+18}" y="{y+86+i*34}" class="row">{escape(r)}</text>')
 return h
def edge(s,d,x,y,label):
 s.extend([f'<path d="{d}" fill="none" stroke="#172b4d" stroke-width="3" marker-end="url(#arrow)"/>',f'<text x="{x}" y="{y}" class="label">{escape(label)}</text>'])
s=start(1510,1510,'Proposed configuration ownership')
box(s,410,85,580,'SCOPES',['PK id','kind: global | tenant','tenant_key: empty only for global'])
box(s,410,355,580,'SETTINGS',['PK id','FK scope_id → scopes.id','key, type_id, nullable','default_payload ← setting default','tie_policy, protection flags','revision ← covers the whole definition'])
box(s,410,750,580,'RULES',['PK id','FK setting_id → settings.id','logical_id, priority, creation_sequence','starts_at_us, ends_at_us','outcome_kind: direct | rollout','direct_payload ← direct rule value','rollout algorithm, precision, salt'])
box(s,35,1210,620,'CONDITIONS',['PK id; FK rule_id → rules.id','handler_id, attribute, operator','evaluation_sequence','operand_payload ← comparison input'])
box(s,745,1210,620,'VARIANTS',['PK id; FK rule_id → rules.id','logical_id, allocation_sequence','weight','value_payload ← variant result'])
edge(s,'M700 257 V345',720,309,'1 → 0..many settings')
edge(s,'M700 629 V740',720,688,'1 → 0..many rules')
edge(s,'M570 1058 V1135 H345 V1200',65,1120,'1 rule → 0..many conditions')
edge(s,'M830 1058 V1135 H1055 V1200',870,1120,'1 rollout rule → 0..many variants')
s.append('<text x="36" y="1485" class="row">Tenant ownership follows the FK chain. No separate values table. Proposed schema; selected columns shown.</text></svg>')
(p/'configuration-erd.svg').write_text('\n'.join(s))
s=start(1500,1500,'Proposed operational relationships')
box(s,40,90,570,'SCOPES',['PK id','kind, tenant_key'])
box(s,870,90,590,'OPERATIONS',['PK id','kind, status, actor_reference','input reference, options, progress'])
box(s,870,480,590,'OPERATION_SCOPES',['PK/FK operation_id → operations.id','PK/FK scope_id → scopes.id'])
box(s,870,810,590,'OPERATION_CHUNKS',['PK/FK operation_id → operations.id','PK chunk_sequence','checksum, committed receipt'])
edge(s,'M610 160 H740 V425 H1030 V470',755,410,'1 scope → many targets')
edge(s,'M1165 262 V470',1185,370,'1 → 0..many targets')
edge(s,'M1460 170 H1480 V770 H1165 V800',905,751,'1 operation → 0..many chunks')
s.append('<rect x="28" y="1120" width="1444" height="335" rx="12" fill="#ffffff" stroke="#64748b" stroke-width="2" stroke-dasharray="9 7"/>')
s.append('<text x="48" y="1155" class="label">Independent history / delivery: correlation fields below are NOT foreign keys</text>')
box(s,50,1180,650,'AUDIT_RECORDS',['PK id; operation_id (correlation)','scope/key snapshots, revision metadata','actor, action, reason'])
box(s,800,1180,650,'OUTBOX',['PK id; operation_id (correlation)','event_type, versioned payload','delivery status, attempts, lease'])
s.append('<text x="36" y="1482" class="row">All remaining operational tables are proposals under review.</text></svg>')
(p/'operations-erd.svg').write_text('\n'.join(s))
print('Created two SVG diagrams with explicit dark text, light cards, and white backgrounds.')
