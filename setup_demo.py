"""
初回デプロイ時に Scholar・Card・ユーザーを作成するスクリプト。
既にデータが存在する場合は何もしない。
"""
import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'haracard.settings')
django.setup()

from django.contrib.auth.models import User
from cards.models import Scholar, Card, PrimaryRef, Keyword

# --- Scholar ---
hara, _ = Scholar.objects.get_or_create(
    slug='hara',
    defaults={'name': '原實', 'name_en': 'Hara Minoru', 'description': 'インド学者。ヴェーダ・サンスクリット文献研究。'}
)

# --- Cards ---
cards_data = [
    dict(
        card_id='hm_00006',
        headword='aśvatara',
        headword_hk='azvatara',
        transcription=(
            '- aśvatara\n'
            'teṣ[ām] pradh[āna]noti astotam [---] sukci takesarkoḥ\n'
            'atajvato M[u]ktop[ā]dm[aḥ?] [K]om bals[e]vs top[a]d[aḥ] [c]ūbhyu\n'
            '1.3 112\n'
            '[転写注：IAST 連結文字・略語が多く AI-OCR での判読困難。]'
        ),
        language='sa', card_type='handwritten',
        image_front='cards/hm_00006_f.jpg',
        source_pdf='原カード01_a.pdf', source_pdf_page=8,
        notes='全面手書き（青インク）。見出し語は「-」で始まる下位項目形式。略語・連声形が多く転写困難。参照 1.3.112。',
        keywords=['aśvatara'],
        primary_refs=[{'work': '[未同定]', 'chap': '1', 'verse': '3.112'}],
    ),
    dict(
        card_id='hm_00007',
        headword='Aṅgiras',
        headword_hk='aGgiras',
        transcription=(
            'Aṅgiras\n'
            'surāyas te devabhya iti stotur tatrāṅgirā bhasit[e?]\n'
            '" dartyebhya " aśāsu vūkyom adadhe\n'
            '1.99.52\n'
            'āt × Asura-\n'
            'ā / A → a.\n'
            '[転写注：行末の略語展開・長母音記号が判読困難。Asura との対比図式あり。]'
        ),
        language='sa', card_type='handwritten',
        image_front='cards/hm_00007_f.jpg',
        source_pdf='原カード02_aGgiras.pdf', source_pdf_page=1,
        notes='全面手書き（青インク）。Asura との対比関係を示す図式メモあり。参照 1.99.52。',
        keywords=['Aṅgiras', 'Asura', 'deva', 'stotra'],
        primary_refs=[{'work': '[Ṛgveda?]', 'chap': '1', 'verse': '99.52'}],
    ),
    dict(
        card_id='hm_00008',
        headword='aṃśa',
        headword_hk='aMza',
        transcription=(
            'Aṃś[u]vatā 12\n'
            'āatakum aṃśuvatarene Katsnoid jane visn[o]r vrestitam\n'
            'raṃgṛtmam atuba Katu vismad sohe bh[ā]mip[aṭ]h[aḥ]\n'
            '2.45 32\n'
            '[転写注：行頭の複合語が特に判読困難。Viṣṇu 関連語彙が混在か。]'
        ),
        language='sa', card_type='handwritten',
        image_front='cards/hm_00008_f.jpg',
        source_pdf='原カード03_aMza.pdf', source_pdf_page=12,
        notes='全面手書き（青インク）。aṃśuvatī/aṃśumant の語形変化を含む可能性。参照 2.45.32。',
        keywords=['aṃśa', 'aṃśumat', 'Viṣṇu'],
        primary_refs=[{'work': '[未同定]', 'chap': '2', 'verse': '45.32'}],
    ),
    dict(
        card_id='hm_00009',
        headword='ahaṃkāra',
        headword_hk='ahaMkAra',
        transcription=(
            'ahaṃkāra\n'
            'nilmuṅkan mer[a]b[u]dlśa[l]ou mn[ai]smet[o]ul[s]m[a]ith[r]ton\n'
            'ndṛṣūlṭ hdt am[y]un ya[i]ce [c]sk[o]rtur oyso\n'
            '3.105.8\n'
            '[転写注：Sāṃkhya 哲学用語が連なるが字形が崩れており AI-OCR での判別が特に困難。]'
        ),
        language='sa', card_type='handwritten',
        image_front='cards/hm_00009_f.jpg',
        source_pdf='原カード05_ahaMkAra.pdf', source_pdf_page=4,
        notes='全面手書き（青インク）。Sāṃkhya の ahaṃkāra 論。縦長の連結文字が多く判読困難。参照 3.105.8。',
        keywords=['ahaṃkāra', 'Sāṃkhya', 'ego', 'tattva'],
        primary_refs=[{'work': '[未同定]', 'chap': '3', 'verse': '105.8'}],
    ),
    dict(
        card_id='hm_00010',
        headword='Aśvin',
        headword_hk='azvin',
        transcription=(
            'Aśvin\n'
            'aśvibhyom derab[idy]obhyom soha yadhyati sveyap[e]\n'
            '3.53 16\n'
            '[転写注：双神への呼格定型句と思われるが、語尾変化が崩れ字形で判読困難。]'
        ),
        language='sa', card_type='handwritten',
        image_front='cards/hm_00010_f.jpg',
        source_pdf='原カード07_azvin.pdf', source_pdf_page=2,
        notes='全面手書き（青インク）。Aśvin 双神への定型呼格句。字形の崩れが顕著。参照 3.53.16。',
        keywords=['Aśvin', 'twin gods', 'deva', 'Vedic'],
        primary_refs=[{'work': '[Ṛgveda?]', 'chap': '3', 'verse': '53.16'}],
    ),
]

for d in cards_data:
    keywords = d.pop('keywords')
    primary_refs = d.pop('primary_refs')
    card, created = Card.objects.get_or_create(
        card_id=d['card_id'],
        defaults={**d, 'scholar': hara}
    )
    if not created:
        for k, v in d.items():
            setattr(card, k, v)
        card.scholar = hara
        card.save()
    for kw_name in keywords:
        kw, _ = Keyword.objects.get_or_create(name=kw_name)
        card.keywords.add(kw)
    for r in primary_refs:
        PrimaryRef.objects.get_or_create(
            card=card, work=r['work'],
            defaults=dict(chap=r.get('chap', ''), verse=r.get('verse', ''))
        )
    print(f"  {card.card_id}: {card.headword} ({'created' if created else 'updated'})")

# --- Users ---
admin_pass = os.environ.get('ADMIN_PASSWORD', 'admin1234')
guest_pass = os.environ.get('GUEST_PASSWORD', 'guest1234')

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', '', admin_pass)
    print('  admin user created')

if not User.objects.filter(username='guest').exists():
    guest = User.objects.create_user('guest', '', guest_pass)
    print('  guest user created')

print(f'Total cards: {Card.objects.count()}')
