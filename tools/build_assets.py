#!/usr/bin/env python3
"""EP2《諸侯勤王》官網素材建置：從 EP2 遊戲實際讀的精靈圖切出朝南（騎兵朝東）一列、壓截圖、主視覺、圖示、字型子集。
用法（需要 Pillow、fonttools、brotli）：python3 ep2/site/zhuhou/tools/build_assets.py [sprites|icons|images|fonts]
只讀 huangjin_assets/、外接碟截圖、圖庫 App 圖示、EP1 官網的字型來源（i18n/fonts、steam/third_party）；只寫 ep2/site/zhuhou/assets/。
fonts 要在 build_pages.py 之後跑（子集取自產生好的 html）。"""
import glob, json, sys
from pathlib import Path
from PIL import Image

W = Path(__file__).resolve().parents[1]          # ep2/site/zhuhou
ROOT = W.parents[2]                               # repo 根目錄
RG = ROOT / 'huangjin_assets/_ready_for_game'
HA = ROOT / 'huangjin_assets'
OUT = W / 'assets'
SHOTS_DIR = Path('/Volumes/資料/漢末萬人敵_圖庫/EP2/port_build/shots')
APP_ICON = Path('/Users/vincent/資料/漢末萬人敵_圖庫/EP2/app_icon_1208/FINAL_icon_1024_G.png')
ROWS = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE']   # EP2 8 向圖表的列順序

# id: (來源, 方式, 參數, 網頁上顯示的角色高度 px)
#   sheet8：8 列圖表（列序 ROWS），參數＝(格數, 方向)
#   strip ：單列，參數＝格數
#   files ：逐格 png，參數＝glob（依檔名數字排序）
#   ep1   ：EP1 精靈（huangjin_assets 相對路徑），參數＝(格寬, 格高, 列)
SPRITES = {
  # 英雄
  'sun_jian': ('ep2_sun_jian/walk_8dir_sheet.png', 'sheet8', (6, 0), 160),   # 孫堅圖表列序 S,SE,E,NE,N,NW,W,SW（manifest rows）
  'zhang_fei': ('ep2_zhang_fei/frames', 'files', 'walk_S_*.png', 178),
  'guan_yu': ('guan_yu/walk/guan_yu_walk_S_spritesheet.png', 'ep1', (128, 160, 0), 150),
  'zhao_yun': ('zhao_yun/walk/zhao_yun_walk_S_spritesheet.png', 'ep1', (128, 160, 0), 150),
  # 賊兵（遊戲 play_ep2_enemies.js 的 DEF 表）
  'refugee': ('ep2_refugee/walk_sheet.png', 'sheet8', (6, 'S'), 104),
  'blade': ('ep2_xiliang_blade/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'blade_red': ('ep2_xiliang_blade_red/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'blade_silver': ('ep2_blade_silver/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'blade_gold': ('ep2_blade_gold/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'archer': ('ep2_xiliang_archer/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'archer_silver': ('ep2_archer_silver/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'archer_gold': ('ep2_archer_gold/walk_sheet.png', 'sheet8', (6, 'S'), 112),
  'shield': ('ep2_shield/sheets/walk_S_6f.png', 'strip', 6, 116),
  'chain': ('ep2_chain/sheets/walk_S_6f.png', 'strip', 6, 112),
  'halberdier': ('ep2_halberdier/sheets/walk_S_6f.png', 'strip', 6, 150),
  'cavalry': ('ep2_xiliang_iron_cavalry/mounted_run_8dir_sheet.png', 'sheet8', (6, 'E'), 132),
  'cavalry_gold': ('ep2_cavalry_gold/mounted_run_8dir_sheet.png', 'sheet8', (6, 'E'), 132),
  'sorcerer': ('ep2_sorcerer/walk_sheet.png', 'sheet8', (6, 'S'), 118),
  'oil': ('ep2_oil_gibbon/v2/run/run_8dir_sheet.png', 'sheet8', (6, 'S'), 108),
  'fire_archer': ('ep2_fire_archer/v2/frames/walk', 'files', 'S_*.png', 112),
  # 阿貓阿狗（追隨軍）
  'pet_dog': ('ep2_ally_pets/dog', 'files', 'run_S_*.png', 64),
  'pet_bigdog': ('ep2_ally_pets/bigdog', 'files', 'run_S_*.png', 80),
  'pet_cat': ('ep2_ally_pets/cat', 'files', 'run_S_*.png', 58),
  # 西涼大將
  'li_jue': ('ep2_li_jue/idle_8dir_sheet.png', 'sheet8', (4, 'S'), 230),
  'guo_si': ('ep2_guo_si/idle_8dir_sheet.png', 'sheet8', (4, 'S'), 230),
  'fan_chou': ('ep2_fan_chou/idle_8dir_sheet.png', 'sheet8', (4, 'S'), 230),
  'hua_xiong': ('ep2_hua_xiong/P1/idle_8dir_sheet.png', 'sheet8', (4, 'S'), 230),
  'dong_zhuo': ('ep2_dong_zhuo/P1/idle_8dir_sheet.png', 'sheet8', (4, 'S'), 250),
  'diao_chan': ('ep2_diao_chan/frames', 'files', 'idle_S_*.png', 200),
}

RECENTER = {'fire_archer'}

def _num(p):
  s = Path(p).stem.rsplit('_', 1)[-1]
  return int(s) if s.isdigit() else 0

def load_frames(src, how, arg):
  if how == 'files':
    ps = sorted(glob.glob(str(RG / src / arg)), key=_num)
    return [Image.open(p).convert('RGBA') for p in ps]
  if how == 'ep1':
    im = Image.open(HA / src).convert('RGBA'); cw, ch, row = arg
    return [im.crop((i * cw, row * ch, (i + 1) * cw, (row + 1) * ch)) for i in range(im.width // cw)]
  im = Image.open(RG / src).convert('RGBA')
  if how == 'strip':
    n = arg; cw = im.width // n
    return [im.crop((i * cw, 0, (i + 1) * cw, im.height)) for i in range(n)]
  n, d = arg; ch = im.height // 8; cw = im.width // n; r = d if isinstance(d, int) else ROWS.index(d)
  return [im.crop((i * cw, r * ch, (i + 1) * cw, (r + 1) * ch)) for i in range(n)]

def sprites(only=None):
  """每隻切一列、裁到共同外框、縮到指定顯示高度的 2 倍（高解析螢幕清楚），存 webp 橫條。"""
  d = OUT / 'sprites'; d.mkdir(parents=True, exist_ok=True)
  mp = d / 'sprites.json'
  meta = json.loads(mp.read_text()) if mp.exists() else {}
  for sid, (src, how, arg, disp_h) in SPRITES.items():
    frames = [f for f in load_frames(src, how, arg) if f.getbbox()]
    if sid in RECENTER:   # 逐格檔沒有共同錨點：每格依外框底部置中重排，避免播放時左右跳
      bbs = [f.getbbox() for f in frames]
      cw = max(b[2] - b[0] for b in bbs) + 4; chh = max(b[3] - b[1] for b in bbs) + 4
      nf = []
      for f, b in zip(frames, bbs):
        c = Image.new('RGBA', (cw, chh)); g = f.crop(b)
        c.paste(g, ((cw - g.width) // 2, chh - 2 - g.height)); nf.append(c)
      frames = nf
    bb = None
    for f in frames:
      b = f.getbbox()
      bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    x0, y0, x1, y1 = bb
    fw0, fh0 = x1 - x0, y1 - y0
    k = disp_h * 2 / fh0
    fw, fh = max(1, round(fw0 * k)), disp_h * 2
    strip = Image.new('RGBA', (fw * len(frames), fh))
    for i, f in enumerate(frames):
      c = f.crop((x0, y0, x1, y1)).resize((fw, fh), Image.LANCZOS if k < 1 else Image.NEAREST)
      strip.paste(c, (i * fw, 0))
    strip.save(d / f'{sid}.webp', quality=92, method=6, alpha_quality=100)
    meta[sid] = {'w': round(fw / 2), 'h': disp_h, 'n': len(frames)}
    print(sid, meta[sid], (d / f'{sid}.webp').stat().st_size // 1024, 'KB')
  mp.write_text(json.dumps(meta, indent=1))

ICONS = {  # 遊戲 HUD 實際讀的圖示（play_ep2.js SJ_ICON、ep2_icons/jimou、EP1 ICON_PATH）
  'wuhu': RG / 'ep2_sun_jian/skill_icons/wuhu_128.png',
  'jinchan': RG / 'ep2_sun_jian/skill_icons/jinchan_128.png',
  'huxiao': RG / 'ep2_sun_jian/skill_icons/huxiao_b_128.png',
  'shoumin': RG / 'ep2_sun_jian/skill_icons/shijian_128.png',
  'fengxuan': RG / 'ep2_sun_jian/skill_icons/fengxuan_128.png',
  'huya': RG / 'ep2_sun_jian/skill_icons/huya_128.png',
  'bazhen': RG / 'ep2_icons/jimou/bazhen_128.png',
  'beishui': RG / 'ep2_icons/jimou/beishui_128.png',
  'chenhuo': RG / 'ep2_icons/jimou/chenhuo_128.png',
  'mantian': RG / 'ep2_icons/jimou/mantian_128.png',
  'camp_infantry': HA / 'camps_buildings/icons/infantry/camp_infantry_128px.png',
  'camp_cavalry': HA / 'camps_buildings/icons/cavalry/camp_cavalry_128px.png',
  'camp_archer': HA / 'camps_buildings/icons/archer/camp_archer_128px.png',
}

def icons():
  d = OUT / 'icons'; d.mkdir(parents=True, exist_ok=True)
  for k, p in ICONS.items():
    im = Image.open(p).convert('RGBA')
    if im.width > 96: im = im.resize((96, 96), Image.LANCZOS)
    im.save(d / f'{k}.webp', quality=90, method=6, alpha_quality=100)

# 截圖（iPhone 2556×1179 離屏截圖；挑沒有測試字樣的）→ assets/img/shot_<id>(.webp|_s.webp)
SHOTS = [
  ('w6final/ui_boss_t6_iphone_2556x1179.png', 'battle'),
  ('full/allies/edict/f013.png', 'edict'),
  ('full/map_phone/hulao/f018.png', 'hulao'),
  ('b15_boss/02_boss4_below.png', 'dongzhuo'),
  ('w6final/ui_cards_sel2_iphone_2556x1179.png', 'cards'),
  ('full/temple/jiao_triple/f030.png', 'temple'),
]

def images():
  d = OUT / 'img'; d.mkdir(parents=True, exist_ok=True)
  for src, dst in SHOTS:
    im = Image.open(SHOTS_DIR / src).convert('RGB')
    for wd, suf in ((1600, ''), (720, '_s')):
      r = im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS)
      r.save(d / f'shot_{dst}{suf}.webp', quality=80, method=6)
  ka = Image.open(RG / 'ep2_title/key_art.png').convert('RGB')
  ka.save(d / 'key_art.webp', quality=82, method=6)
  ka.resize((960, 540), Image.LANCZOS).save(d / 'key_art_s.webp', quality=80, method=6)
  og = ka.resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
  og.save(d / 'og.jpg', quality=85)
  ic = Image.open(APP_ICON).convert('RGB')
  ic.resize((320, 320), Image.LANCZOS).save(d / 'app_icon.webp', quality=88, method=6)
  ic.resize((180, 180), Image.LANCZOS).save(d / 'apple-touch-icon.png')
  ic.resize((32, 32), Image.LANCZOS).save(d / 'favicon-32.png')

def fonts():
  """標題字型子集：網站所有文字（產生好的 html、i18n.js、site.js）用到的字。"""
  from fontTools import subset
  d = OUT / 'fonts'; d.mkdir(parents=True, exist_ok=True)
  # 標題字型只用在標題類文字（--display）：字串表全部＋說明書與支援／隱私頁的標題行；內文用系統字型，不必收進子集
  import re
  C = W / 'content'
  strings = json.loads((C / 'strings.json').read_text('utf-8'))
  units = json.loads((C / 'units.json').read_text('utf-8'))
  def heads(lang):
    t = ''
    md = C / 'manual' / f'manual.{lang}.md'
    if md.exists(): t += ''.join(l for l in md.read_text('utf-8').splitlines(True) if l.startswith('#'))
    for pg in (C / 'pages').glob(f'*.{lang}.html'):
      t += ''.join(re.findall(r'<h[1-3][^>]*>(.*?)</h[1-3]>', pg.read_text('utf-8')))
    return t
  def strs(lang):
    out = []
    def walk(o):
      if isinstance(o, dict):
        if lang in o and isinstance(o[lang], str): out.append(o[lang])
        for v in o.values(): walk(v)
      elif isinstance(o, list):
        for v in o: walk(v)
    walk(strings); walk(units); return ''.join(out)
  base = set('0123456789壹貳參肆旨烽盟↑×？！：－―｜「」『』《》（）、。・') | set('漢末萬人敵諸侯勤王汉末万人敌诸侯勤王繁简EN日')
  ja_text = strs('ja') + heads('ja')
  all_text = ''.join(strs(l) + heads(l) for l in ('zh-Hant', 'zh-Hans', 'en', 'ja'))
  chars = ''.join(sorted(set(all_text) | base))
  ja_chars = ''.join(sorted(set(ja_text) | base))
  # 完整字型（OFL）放在環境變數 HM_FONT_SRC 指的資料夾（github.com/lxgw/LxgwWenkaiTC 的 LXGWWenKaiTC-Medium.ttf、
  # github.com/fontworks-fonts/Klee 的 KleeOne-SemiBold.ttf）；沒有就退回 repo 裡的子集（會缺字，缺的字由系統楷體代替）
  import os
  fd = Path(os.environ.get('HM_FONT_SRC', '/nonexistent'))
  def pick(full, sub): return fd / full if (fd / full).exists() else ROOT / sub
  jobs = [
    (pick('LXGWWenKaiTC-Medium.ttf', 'steam/fonts/LXGWWenKaiTC-Medium.subset.ttf'), 'wenkai-tc-medium.woff2'),
    (pick('KleeOne-SemiBold.ttf', 'i18n/fonts/KleeOne-SemiBold.subset.ttf'), 'klee-one-semibold.woff2'),   # 只收日文標題用字
    (ROOT / 'i18n/fonts/Cinzel-Bold.subset.ttf', 'cinzel-bold.woff2'),
  ]
  from fontTools.ttLib import TTFont
  for src, name in jobs:
    cs = ja_chars if 'klee' in name else chars
    cm = TTFont(str(src)).getBestCmap()
    miss = [c for c in cs if ord(c) > 0x2000 and ord(c) not in cm]
    if 'cinzel' not in name: print(name, '來源', src.name, '缺字', len(miss), ''.join(miss[:40]))
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']
    f = subset.load_font(str(src), opt); s = subset.Subsetter(opt); s.populate(text=cs); s.subset(f)
    subset.save_font(f, str(d / name), opt)
    print(name, (d / name).stat().st_size // 1024, 'KB')

if __name__ == '__main__':
  steps = sys.argv[1:] or ['sprites', 'icons', 'images']
  for s in steps: globals()[s]()
