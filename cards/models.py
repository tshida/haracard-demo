from django.db import models
from django.contrib.auth.models import User
from simple_history.models import HistoricalRecords


LANGUAGE_CHOICES = [
    ('en', 'English'),
    ('de', 'Deutsch'),
    ('ja', '日本語'),
    ('sa', 'Sanskrit'),
    ('mixed', 'Mixed'),
]

CARD_TYPE_CHOICES = [
    ('typed', 'Typed（タイプ）'),
    ('handwritten', 'Handwritten（手書き）'),
]

LINK_TYPE_CHOICES = [
    ('related', '関連 / Related'),
    ('cites', '引用元 / Cites'),
    ('cited_by', '被引用 / Cited by'),
    ('contrasts', '対比 / Contrasts'),
    ('see_also', '参照 / See also'),
]


class Scholar(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200)
    years = models.CharField(max_length=50, blank=True)
    affiliation = models.CharField(max_length=300, blank=True)
    note = models.TextField(blank=True)

    class Meta:
        ordering = ['slug']

    def __str__(self):
        return f'{self.name}（{self.name_en}）'


class Keyword(models.Model):
    name = models.CharField(max_length=200, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Card(models.Model):
    card_id = models.CharField(
        max_length=20, unique=True,
        help_text='例: hm_00001 / tj_00001'
    )
    scholar = models.ForeignKey(
        Scholar, on_delete=models.PROTECT, related_name='cards'
    )
    headword = models.CharField(max_length=500)
    headword_hk = models.CharField(
        max_length=500, blank=True,
        verbose_name='見出し語（HK転写）'
    )
    headword_note = models.TextField(blank=True)
    transcription = models.TextField(verbose_name='カード転写テキスト')
    language = models.CharField(
        max_length=20, choices=LANGUAGE_CHOICES, default='en'
    )
    card_type = models.CharField(
        max_length=20, choices=CARD_TYPE_CHOICES, default='typed'
    )
    handwritten_by = models.CharField(max_length=200, blank=True)
    image_front = models.ImageField(
        upload_to='cards/', blank=True, verbose_name='カード表面'
    )
    image_back = models.ImageField(
        upload_to='cards/', blank=True, verbose_name='カード裏面'
    )
    source_pdf = models.CharField(max_length=500, blank=True)
    source_pdf_page = models.PositiveIntegerField(null=True, blank=True)
    keywords = models.ManyToManyField(Keyword, blank=True, related_name='cards')
    notes = models.TextField(blank=True, verbose_name='編集メモ')
    is_public = models.BooleanField(default=False, verbose_name='一般公開')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='created_cards'
    )

    # django-simple-history: 全フィールドの変更をユーザー付きで自動記録
    history = HistoricalRecords()

    class Meta:
        ordering = ['card_id']

    def __str__(self):
        return f'[{self.card_id}] {self.headword}'

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('cards:detail', args=[self.card_id])


class PrimaryRef(models.Model):
    card = models.ForeignKey(
        Card, on_delete=models.CASCADE, related_name='primary_refs'
    )
    work = models.CharField(max_length=500)
    vol = models.CharField(max_length=50, blank=True)
    chap = models.CharField(max_length=50, blank=True)
    verse = models.CharField(max_length=100, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        parts = [self.work]
        if self.vol:
            parts.append(self.vol)
        if self.chap:
            parts.append(self.chap)
        if self.verse:
            parts.append(self.verse)
        return ' '.join(parts)


class SecondaryRef(models.Model):
    card = models.ForeignKey(
        Card, on_delete=models.CASCADE, related_name='secondary_refs'
    )
    author = models.CharField(max_length=500, blank=True)
    year = models.CharField(max_length=20, blank=True)
    title = models.TextField(blank=True)
    journal = models.CharField(max_length=200, blank=True)
    vol = models.CharField(max_length=50, blank=True)
    pages = models.CharField(max_length=100, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        parts = filter(None, [self.author, self.year, self.journal or self.title])
        return ' '.join(parts)


class CardLink(models.Model):
    """原實・辻など学者をまたぐカード間の相互リンク"""
    from_card = models.ForeignKey(
        Card, on_delete=models.CASCADE, related_name='links_from'
    )
    to_card = models.ForeignKey(
        Card, on_delete=models.CASCADE, related_name='links_to'
    )
    link_type = models.CharField(
        max_length=20, choices=LINK_TYPE_CHOICES, default='related'
    )
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('from_card', 'to_card', 'link_type')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.from_card.card_id} → {self.to_card.card_id} ({self.link_type})'
