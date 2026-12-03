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
s=start(1500,1500,'Integration boundaries — not database tables')
box(s,35,150,450,'Fulcrum changes',['Safe change metadata','No secret values'])
box(s,560,150,390,'Audit provider',['Pluggable boundary','Contract under review'])
box(s,1030,150,435,'Separate audit package',['Selected audit driver','Owns storage / retention'])
edge(s,'M485 220 H550',490,195,'')
edge(s,'M950 220 H1020',955,195,'')
box(s,35,530,560,'Fulcrum events',['Loading / saving / resolution','Selected variant notifications'])
box(s,870,530,590,'Laravel events',['Existing framework integration','Actual delivery guarantees'])
edge(s,'M595 600 H860',620,575,'dispatch')
box(s,35,900,560,'Import / export jobs',['Explicit scope and input','PHP feature-parity workflows'])
box(s,870,900,590,'Laravel queues',['Existing workers / retries','No Fulcrum operation ledger'])
edge(s,'M595 970 H860',620,945,'enqueue')
s.append('<text x="36" y="1310" class="row">No built-in audit, outbox, operation, scope-target or chunk-checkpoint tables.</text>')
s.append('<text x="36" y="1360" class="row">Reliable outbox / resumable workflows are deferred enhancements, not PHP feature parity.</text>')
s.append('</svg>')
(p/'operations-erd.svg').write_text('\n'.join(s))
print('Created two SVG diagrams with explicit dark text, light cards, and white backgrounds.')
