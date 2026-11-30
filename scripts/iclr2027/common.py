"""Shared definitions for the ICLR 2027 high-score submission pages.
Source: Paper Copilot (github.com/papercopilot/paperlists), pinned snapshots below. Spec:
docs/superpowers/specs/2026-11-30-iclr2027-high-score-design.md."""
import hashlib
import json
import pathlib

LFS = 'https://media.githubusercontent.com/media/papercopilot/paperlists'
SNAPSHOTS = {
    2027: dict(url=f'{LFS}/6a411a913f80d4ddca813ce35e479949357b2f73/iclr/iclr2027.json',
               sha256='e42978e1f830d5afa457265c1984cd9a6ca50f107d511bf69e42c4da818c6955',
               path=pathlib.Path('data/raw/papercopilot/iclr2027.json')),
    2026: dict(url=f'{LFS}/c1972ecffe42c402c3b840052d65a9d2159df6ae/iclr/iclr2026.json',
               sha256='3f5dd3a3b6279b8807cc2390974f2073fbb42cce7c52c8aa4a937c661a602165',
               path=pathlib.Path('data/raw/papercopilot_iclr2026/iclr2026.json')),
}
WORK = pathlib.Path('data/raw/iclr2027_work')
OUT = pathlib.Path('data/iclr2027')
SOURCE_KO = '출처: Paper Copilot(papercopilot/paperlists) 2026-11-30 스냅샷'
CAVEAT_KO = 'ICLR 2027 심사 중 제출 논문이며 채택 여부와 다를 수 있다'

# primary_area (chosen by the authors on the submission form) -> short Korean name
AREA_KO = {
    'foundation or frontier models, including LLMs': '파운데이션·프런티어 모델 (LLM)',
    'applications to computer vision, audio, language, and other modalities': '응용: 비전·오디오·언어 등',
    'generative models': '생성 모델',
    'datasets and benchmarks': '데이터셋·벤치마크',
    'applications to robotics, autonomy, planning': '응용: 로보틱스·자율·계획',
    'alignment, fairness, safety, privacy, and societal considerations': '정렬·공정성·안전·프라이버시',
    'reinforcement learning': '강화학습',
    'unsupervised, self-supervised, semi-supervised, and supervised representation learning': '표현 학습',
    'optimization': '최적화',
    'applications to physical sciences (physics, chemistry, biology, etc.)': '응용: 물리·화학·생물',
    'learning theory': '학습 이론',
    'interpretability and explainable AI': '해석 가능성',
    'probabilistic methods (Bayesian methods, variational inference, sampling, UQ, etc.)': '확률적 방법',
    'other topics in machine learning (i.e., none of the above)': '기타 ML',
    'learning on graphs and other geometries & topologies': '그래프·기하 학습',
    'transfer learning, meta learning, and lifelong learning': '전이·메타·평생 학습',
    'learning on time series and dynamical systems': '시계열·동역학계',
    'infrastructure, software libraries, hardware, systems, etc.': '인프라·시스템',
    'applications to neuroscience & cognitive science': '응용: 신경·인지과학',
    'neurosymbolic & hybrid AI systems (physics-informed, logic & formal reasoning, etc.)': '뉴로심볼릭·하이브리드',
    'causal reasoning': '인과 추론',
}


def ratings(row):
    s = row.get('rating')
    if not s:
        return []
    return [float(x) for x in s.split(';') if x.strip() not in ('', '-')]


def is_reviewed_2027(row):
    return row.get('status') == 'Active' and len(ratings(row)) >= 3


def is_target(row):
    return is_reviewed_2027(row) and min(ratings(row)) >= 3


def is_top(row):
    r = ratings(row)
    return is_target(row) and sum(r) / len(r) >= 3.5


def is_reviewed_2026(row):
    return row.get('status') in ('Reject', 'Poster', 'Oral')


def text(row):
    return row['title'] + ' . ' + row['abstract']


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_raw(year):
    """The pinned snapshot only: a missing file or a different SHA-256 stops the build."""
    p = SNAPSHOTS[year]['path']
    if not p.exists():
        raise SystemExit(f'{p} is missing: run python3 -I scripts/iclr2027/fetch.py first')
    if sha256(p) != SNAPSHOTS[year]['sha256']:
        raise SystemExit(f'{p} is not the pinned {year} snapshot (SHA-256 differs): run python3 -I scripts/iclr2027/fetch.py')
    return json.load(open(p))


def script_json(obj):
    """JSON safe to embed inside <script>: no '<', so no </script> or <!-- can end or alter the element."""
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def openreview_url(pid):
    return f'https://openreview.net/forum?id={pid}'
