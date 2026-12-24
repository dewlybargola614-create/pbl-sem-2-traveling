"""Builds names.js: Chinese character -> passport (Wade-Giles) spelling.

Usage: python3 tools/make_names.py <folder with McBopomofo BPMFBase.txt, heterophony1.list, LICENSE.txt>
Readings: https://github.com/openvanilla/McBopomofo (Source/Data), MIT License.
Spelling: BOCA's passport table, https://www.boca.gov.tw/cp-2-4226-c0eff-1.html (no apostrophes or umlauts).
"""
import json, pathlib, re, sys

INITIAL = [('zh', 'CH'), ('ch', 'CH'), ('sh', 'SH'), ('b', 'P'), ('p', 'P'), ('m', 'M'), ('f', 'F'), ('d', 'T'), ('t', 'T'),
           ('n', 'N'), ('l', 'L'), ('g', 'K'), ('k', 'K'), ('h', 'H'), ('j', 'CH'), ('q', 'CH'), ('x', 'HS'), ('r', 'J'),
           ('z', 'TS'), ('c', 'TS'), ('s', 'S')]
WHOLE = {'zhi': 'CHIH', 'chi': 'CHIH', 'shi': 'SHIH', 'ri': 'JIH', 'zi': 'TZU', 'ci': 'TZU', 'si': 'SSU', 'e': 'O', 'er': 'ERH',
         'ge': 'KO', 'ke': 'KO', 'he': 'HO', 'yan': 'YEN', 'ye': 'YEH', 'you': 'YU', 'yue': 'YUEH', 'yong': 'YUNG'}


def wade(p):
    if p in WHOLE:
        return WHOLE[p]
    if p[0] in 'yw' or p[0] in 'aeo':
        return p.upper()
    a, b = next((i, w) for i, w in INITIAL if p.startswith(i))
    f = p[len(a):].replace('v', 'u')
    if f == 'uo' and a not in ('g', 'k', 'h', 'sh'):
        f = 'o'
    elif f == 'ui' and a in ('g', 'k'):
        f = 'uei'
    f = {'ian': 'ien', 'ie': 'ieh', 'ue': 'ueh', 'ong': 'ung', 'iong': 'iung'}.get(f, f)
    return b + f.upper()


# Characters read differently in names: usual reading first, then other choices the student can tap.
GIVEN = '''和he 行xing/hang 玟wen/min 綸lun/guan 雋jun/juan 莘xin/shen 重zhong/chong 沈shen/chen 曾zeng/ceng 茜qian/xi 晟sheng/cheng
筠yun/jun 樂le/yue 伽jia/qie 釐li 皖wan 浣wan/huan 莞wan/guan 嬛huan/xuan 偕xie/jie 解jie/xie 單dan/shan 石shi 長chang/zhang 傳chuan/zhuan
朝chao/zhao 召zhao/shao 傑jie 艾ai/yi 盛sheng/cheng 莎sha/suo 茲zi/ci 宛wan/yuan 尉wei/yu 朴pu/piao 車che/ju 覺jue/jiao 翟di/zhai 繆miao/mou
祭ji 會hui/kuai 省sheng/xing 乘cheng/sheng 絜jie/xie 頡jie/xie 洗xi/xian 祢mi/ni 恪ke/que 馨xin/xing 葉ye 藏cang/zang 鑿zao 禪chan/shan
參can/shen 泊bo 裨bi/pi 羽yu 賁ben/bi 圳zhen/zun 崴wei/wai 說shuo/yue 蓋gai/ge 沁qin/xin 員yuan/yun 校xiao/jiao 降jiang/xiang
縣xian/xuan 弄nong/long 了liao/le 著zhu/zhe 的di/de 地di/de 得de 都du/dou 大da 家jia 價jia'''
SURNAME = '''曾zeng 單shan/dan 葉ye 沈shen 仇qiu/chou 解xie/jie 查zha/cha 蓋ge/gai 朴pu/piao 尉wei/yu 區ou/qu 冼xian 洗xian/xi 召shao/zhao 樂yue/le
繆miao/mou 翟zhai/di 車che 折she/zhe 秘bi/mi 祕bi/mi 員yun/yuan 藏zang/cang 祭zhai/ji 覃qin/tan/xun 長zhang/chang 牟mou/mu 隗wei/kui 句gou/ju
令ling 任ren 華hua 紀ji 應ying 盛sheng 葛ge 賁ben/bi 都du 重chong/zhong 晟cheng/sheng 褚chu 逄pang 訾zi 乜nie/mie 庹tuo 麴qu 万wan/mo 黑he/hei 能nai/neng'''
# Two-character family names. True compounds are one word; double family names keep a space.
TWO = {'歐陽': 'ou yang', '司馬': 'si ma', '司徒': 'si tu', '司空': 'si kong', '上官': 'shang guan', '諸葛': 'zhu ge', '夏侯': 'xia hou',
       '皇甫': 'huang fu', '東方': 'dong fang', '尉遲': 'yu chi', '公孫': 'gong sun', '慕容': 'mu rong', '令狐': 'ling hu', '宇文': 'yu wen',
       '長孫': 'zhang sun', '軒轅': 'xuan yuan', '鍾離': 'zhong li', '鮮于': 'xian yu', '南宮': 'nan gong', '西門': 'xi men', '端木': 'duan mu',
       '万俟': 'mo qi', '申屠': 'shen tu', '獨孤': 'du gu', '呼延': 'hu yan'}
DOUBLE = '張簡 范姜 張廖 張李 張許 張陳 陳林 陳黃 江謝 姜林 徐辜 蔡黃 翁林 王曹 劉張 周黃 葉劉 吳鄭 郭李'.split()


def curated(t):
    d = {}
    for w in t.split():
        out = []
        for p in w[1:].split('/'):
            if wade(p) not in out:
                out.append(wade(p))
        d[w[0]] = out
    return d


def main(src):
    src = pathlib.Path(src)
    usual = {}
    for l in (src / 'heterophony1.list').read_text('utf8').splitlines():
        a = l.split()
        if len(a) > 1 and l[0] != '#':
            usual[a[0]] = a[1]
    first = {}
    for l in (src / 'BPMFBase.txt').read_text('utf8').splitlines():
        a = l.split()
        if len(a) != 5 or not re.match('[\u3400-\u9fff\U00020000-\U0003ffff]$', a[0]):
            continue
        if a[0] not in first or a[1] == usual.get(a[0]):
            first[a[0]] = wade(re.sub(r'\d', '', a[2]))
    given, sur = curated(GIVEN), curated(SURNAME)
    for d in (sur, given):  # given last, so its usual reading wins
        for c, v in d.items():
            first[c] = v[0]
    groups = {}
    for c, w in first.items():
        groups.setdefault(w, []).append(c)
    data = {'c': {w: ''.join(v) for w, v in sorted(groups.items())},
            'g': {c: v for c, v in given.items() if len(v) > 1}, 's': sur,
            't': {**{k: ''.join(wade(p) for p in v.split()) for k, v in TWO.items()}, **{k: 0 for k in DOUBLE}}}
    lic = (src / 'LICENSE.txt').read_text('utf8').strip()
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    pathlib.Path(__file__).parent.parent.joinpath('names.js').write_text(
        f'/* Made by tools/make_names.py. Character readings from McBopomofo:\n\n{lic}\n*/\nconst NAMES={js};\n', 'utf8')
    print(len(first), 'characters')


if __name__ == '__main__':
    main(sys.argv[1])
