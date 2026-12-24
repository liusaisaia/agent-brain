import argparse,datetime,hashlib,json,os,re,stat,sys,tempfile
from pathlib import Path
H=Path.home().resolve()
BASE='.agents/shared-behavior.md'
SELF='.agents/sync-shared-behavior.py'
BK='.agent-behavior-backups'
CORE='''# Agent 共用行为（唯一维护正本）

- 面向用户默认用简体中文；代码、命令、产品名、路径和原始错误保持原样。先给结论、证据和下一步。
- 开工确认目标与作用域。简单、低风险、验收明确的工作在当前会话处理并定向自检；复杂或未明确验收的工作先定可验证目标。只改必要范围，保护已有改动。
- 独立评审在用户明确要求、项目门禁要求，或公共能力、权限、跨仓等高风险改动时启用。执行者自检不是独立审核。固定验收口径；证据缺失、失败或环境阻塞时如实报告，不降标准求通过。交接带目标、实际工作树、基线、变更和证据。
- 本地工程代码问答走 ask-code；仅获授权的本地工作区可只读兜底。DeepSeek Harness 专用会话才走 ask-code-harness，保持仅远程，不本地兜底。普通聊天、仅调整回答长短不触发查库。
- 涉及既有项目、用户决策或接续任务时，按 OrbitOS-vault 的 Agent-记忆指南只读 1–3 个相关文件；无关不读，不全库扫描。经授权按指南追加有日期的记录，不覆盖历史、不写入凭证或越权资料；现有定时整理仍由 ZCode 负责。
- 按仓库实际分支和项目规则工作；未经明确授权不暂存、不提交、不推送、不合并、不回退，不擅改公共配置或覆盖在途工作。保留凭证红线、工具权限、项目命令守卫和发布验收门禁。
- 本规则统一行为，不统一具体模型、工具名或调用手法。按需调用宿主原生能力；没有受支持的能力就明确缺口，不猜命令、不跨权限替代。
'''
ROLE_IDS=('moss','bot','bot-2','bot-3','jms','jms-2','jms-3')
MINI=('coder','general','mavis','verifier')
AD={
 '.zcode/AGENTS.md': 'ZCode：仅在已命中派工条件时按下文的角色映射派发。普通低风险小改主会话直接自检；明确独立审、风险分级评审流程和已授权的角色边界继续有效。根规则直接展开，不依赖 @import。',
 '.zcode/claude-config/CLAUDE.md': 'ZCode Claude 兼容入口：下文 OMC 工作流仅为已选用的协作模式；宿主不支持的派发工具不调用。分支目标以当前仓库批准的规则为准。',
 '.claude/CLAUDE.md': 'Claude Code：上方 OMC 角色和流程用于命中协作条件的任务，不等于常驻自动派发；直接完成的低风险小改不宣称独立审核。精确代码定位仍按 ask-code 和可用的 CodeGraph 路由。',
 '.codex/AGENTS.md': 'Codex：以宿主发现的 AGENTS.md 为项目入口；按需使用已装技能。不要把另一工具的规则目录或权限当作 Codex 已加载的规则。',
 '.pi/agent/CLAUDE.md': 'Pi：飞书、视觉和 JMS 路由只在对应场景触发；保留已装的云端基座守卫和后台启动回执保护。普通项目会话优先直做。',
}
MM_GLOBAL='.minimax/AGENTS.md'
LEGACY_MM=tuple(f'.minimax/agents/{role}/agent.md' for role in MINI)
AD[MM_GLOBAL]='MiniMax Code：这是桌面版所有会话的全局入口；默认不依赖项目目录或旧版角色覆盖层。角色权限和审核职责保持宿主原样。'
for role in ROLE_IDS: AD[f'.orca/bots/{role}/SOUL.md']='ORCA：当前会话优先，不默认启动多 Bot；既定角色、调用权限、工作流、G3 和独立验收证据要求不变。受派角色不递归派工。'
B='<!-- SHARED-BEHAVIOR:START'
E='<!-- SHARED-BEHAVIOR:END -->'
PAT=re.compile(r'(?ms)^<!-- SHARED-BEHAVIOR:START sha256=([0-9a-f]{64}) -->\n(.*?)^<!-- SHARED-BEHAVIOR:END -->\n?')
SENSITIVE_PATTERN=re.compile(r"(?im)(?:^|[ \t])(?:api[_-]?key|access[_-]?token|password|secret)[ \t]*[:=][ \t]*[\"']?[A-Za-z0-9_/+=.~-]{8,}|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----|(?:sk-(?:proj-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{25,})")
def sha(data): return hashlib.sha256(data).hexdigest()
def safe(rel):
 p=H/rel
 if not p.is_relative_to(H) or '..' in Path(rel).parts: raise ValueError(rel)
 for a in [p,*[a for a in p.parents if a!=H and H in a.parents]]:
  if a.is_symlink(): raise ValueError('linked path: '+rel)
 if p.exists() and (not p.is_file() or p.stat().st_nlink!=1 or p.stat().st_size>250000): raise ValueError('not a bounded regular file: '+rel)
 return p
def read(rel,optional=False):
 p=safe(rel)
 if optional and not p.exists(): return None
 b=p.read_bytes()
 if SENSITIVE_PATTERN.search(b.decode()): raise ValueError('possible sensitive assignment in '+rel)
 return b
def once(s,pattern,repl):
 out,n=re.subn(pattern,lambda m:repl(m),s,flags=re.M)
 if n!=1: raise ValueError('expected one match: '+pattern[:95]+' got '+str(n))
 return out
def transforms(rel,s):
 if rel=='.zcode/AGENTS.md':
  s=once(s,r'^7\. 下放门槛.*$',lambda m:'7. 下放门槛：明确要求独立审核、项目门禁要求、命中第 11 条高风险，或确需并行隔离、专业能力、上下文隔离时才派。文件数、步骤数本身不是派发条件；其余低风险小改在当前会话定向自检。')
  s=once(s,r'^(11\. review 三段式·分级路由：).*?(→ L0 清单 \+ 主会话自审.*)$',lambda m:m[1]+'进 repo、交付他人、定稿或 diff 较大，本身不升档。低风险且未要求独立审、无相应门禁 → L0 清单和定向自检，不自动派 reviewer；明确要求独立审或项目门禁要求独立审 → 按要求派相应 reviewer。风险不清先核实影响。门禁要求重量级，或改动确属高风险（如关键架构、权限、公共接口、跨仓兼容、长期权威文档的验收判据或敏感数据处理）'+m[2])
 if rel=='.pi/agent/CLAUDE.md':
  s=once(s,r'^- 思考过程（thinking / reasoning 输出）.*\n',lambda m:'')
 if rel=='.zcode/claude-config/CLAUDE.md':
  s=once(s,r'^## Branch Strategy\n[\s\S]*?(?=^## Commit Convention)',lambda m:'## Branch Strategy\n- 创建工作树、PR 或变更分支前，先核对当前仓库的实际基线和目标；按项目规范及明确授权执行，不固定为 dev 或 main。未经授权不创建或推送。\n\n')
 if rel.startswith('.minimax/agents/'):
  s=once(s,r'^## Obsidian 共享长期记忆\n[\s\S]*?^</important>\n?',lambda m:'')
 return s
def render(core,adapter):
 if not core.startswith('# Agent 共用行为') or B in core or E in core: raise ValueError('invalid canonical body')
 body='## 共用行为（由工具规则正本生成）\n'+core.split('\n',1)[1].strip()+'\n\n'+adapter+'\n'
 marker=B+' sha256='+sha(body.encode())+' -->\n'
 return marker+body+E+'\n'
def entry(rel,s,core,initial):
 m=PAT.search(s)
 if m:
  if initial or len(PAT.findall(s))!=1 or sha(m[2].encode())!=m[1]: raise ValueError('modified or duplicate managed block: '+rel)
  return s[:m.start()]+render(core,AD[rel])+s[m.end():]
 if B in s or E in s or not initial: raise ValueError('missing or partial managed block: '+rel)
 s=transforms(rel,s)
 return s.rstrip()+'\n\n'+render(core,AD[rel])
def search_skill(s):
 s=once(s,r'^description: .+$',lambda m:'description: 仅用于明确运行在 DeepSeek Harness 的远程 ask_code 代码问答。其他宿主走 ask-code；简短、展开或只给证据是表达偏好，不触发检索。')
 return once(s,r'^用户的问题涉及.*$',lambda m:'仅当当前确认是 DeepSeek Harness，且需要用其远程 ask_code 查询代码时使用；普通工程宿主改走 ask-code。仅改变答案详略、闲聊或常识问题不触发仓库查询。宿主不明时不猜测。')
def atomic(p,data,mode,*,guard=None):
 fd, name=tempfile.mkstemp(prefix='.shared-behavior-',dir=p.parent)
 try:
  with os.fdopen(fd,'wb') as f:
   os.fchmod(f.fileno(),mode);f.write(data);f.flush();os.fsync(f.fileno())
  if guard is not None:guard()
  os.replace(name,p)
 finally:
  if os.path.exists(name): os.unlink(name)
def prepare(initial):
 old={rel:read(rel,initial and rel==MM_GLOBAL) for rel in AD}
 b=read(BASE,True)
 if initial and b is not None: raise ValueError('already initialized')
 core=CORE if initial else (b or b'').decode()
 plan={rel:(old[rel],entry(rel,(old[rel] or b'').decode(),core,initial).encode()) for rel in AD}
 if initial:
  rel='.agents/skills/ask-code-harness/SKILL.md';s=read(rel);plan[rel]=(s,search_skill(s.decode()).encode())
  source=Path(sys.argv[2]).read_bytes() if len(sys.argv)>2 else None
  if not source: raise ValueError('validated script source required')
  if read(SELF,True) is not None: raise ValueError('sync script already exists')
  plan={BASE:(None,core.encode()),SELF:(None,source),**plan}
 return plan
def commit(plan):
 plan={k:v for k,v in plan.items() if v[0]!=v[1]}
 if not plan:print('no diff');return
 for rel,(before,after) in plan.items():
  if read(rel,True)!=before: raise ValueError('baseline changed '+rel)
  if SENSITIVE_PATTERN.search(after.decode()): raise ValueError('possible sensitive content: '+rel)
 backup=H/BK
 if backup.is_symlink() or (backup.exists() and (not backup.is_dir() or stat.S_IMODE(backup.stat().st_mode)&0o077)): raise ValueError('backup root not private')
 backup.mkdir(mode=0o700,exist_ok=True)
 stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 d=backup/stamp; d.mkdir(mode=0o700)
 manifest={}
 for rel,(before,after) in plan.items():
  p=safe(rel); mode=stat.S_IMODE(p.stat().st_mode) if before is not None else 0o600
  item={'before':sha(before) if before is not None else None,'after':sha(after),'mode':mode}
  manifest[rel]=item
  if before is not None:
   f=d/'before'/rel;f.parent.mkdir(parents=True,exist_ok=True);atomic(f,before,0o600)
 atomic(d/'manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),0o600)
 written=[]
 try:
  for rel,(before,after) in plan.items():
   if read(rel,True)!=before: raise ValueError('concurrent edit '+rel)
   atomic(safe(rel),after,manifest[rel]['mode']); written.append(rel)
   if read(rel)!=after: raise ValueError('readback mismatch '+rel)
 except Exception:
  for rel in reversed(written):
   before,after=plan[rel];p=safe(rel)
   if p.read_bytes()!=after: continue
   if before is None: p.unlink()
   else: atomic(p,before,manifest[rel]['mode'])
  raise
 print('BACKUP',str(d.relative_to(H)),'FILES',len(plan))
def rollback(stamp):
 if not re.fullmatch(r'\d{8}-\d{6}-\d{6}',stamp): raise ValueError('invalid backup stamp')
 d=H/BK/stamp; manifest=json.loads(safe(str((d/'manifest.json').relative_to(H))).read_text())
 allowed=set(AD)|set(LEGACY_MM)|{BASE,SELF,'.agents/skills/ask-code-harness/SKILL.md'}
 if any(rel not in allowed for rel in manifest):raise ValueError('unexpected manifest target (nothing restored)')
 order=list(reversed(manifest)); originals={}; restored=[]; attempting=None
 def check_after(rel):
  p=safe(rel);data=read(rel,True);it=manifest[rel]
  if data is None or sha(data)!=it['after'] or stat.S_IMODE(p.stat().st_mode)!=it['mode']:
   raise ValueError('changed after sync (content, existence or mode): '+rel)
 try:
  # Validate every target and backup before restoring any target.
  for rel,it in manifest.items():
   check_after(rel)
   before=read(str((d/'before'/rel).relative_to(H))) if it['before'] is not None else None
   if before is not None and sha(before)!=it['before']:raise ValueError('backup mismatch: '+rel)
   originals[rel]=before
  for rel in order:
   p=safe(rel);before=originals[rel];mode=manifest[rel]['mode']
   def guard():
    nonlocal attempting
    check_after(rel);attempting=rel
   if before is None:
    guard();p.unlink()
   else:
    atomic(p,before,mode,guard=guard)
   if read(rel,True)!=before or (before is not None and stat.S_IMODE(p.stat().st_mode)!=mode):
    raise ValueError('rollback readback mismatch: '+rel)
   restored.append(rel);attempting=None
 except Exception as exc:
  untouched=[rel for rel in order if rel not in restored and rel!=attempting]
  raise ValueError(f'rollback stopped: {exc}\nRESTORED (verified): {restored}\n'
                   f'NOT ATTEMPTED: {untouched}\nATTEMPTED (not verified): {[attempting] if attempting else []}\n'
                   'No automatic resume. If partially restored, compare these paths with the manifest before manual recovery.') from exc
 print('RESTORED',len(restored))
if __name__=='__main__':
 action=sys.argv[1]
 if action=='--rollback':rollback(sys.argv[2]);sys.exit()
 initial=action in ('--preview-install','--install')
 if action not in ('--preview-install','--install','--check','--sync'):raise ValueError('expected --check, --sync or --rollback STAMP')
 plan=prepare(initial)
 for k,(before,after) in plan.items():
  print(('ADD' if before is None else 'SAME' if before==after else 'UPDATE'),k,sha(before)[:12] if before is not None else '-',sha(after)[:12])
 if action in ('--install','--sync'):commit(plan)
 if action=='--check' and any(a!=b for a,b in plan.values()):sys.exit(1)
