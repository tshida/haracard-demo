from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Scholar, Card, PrimaryRef, SecondaryRef, CardLink, Keyword


@admin.register(Scholar)
class ScholarAdmin(admin.ModelAdmin):
    list_display = ['slug', 'name', 'name_en', 'years']
    prepopulated_fields = {'slug': ('name_en',)}


class PrimaryRefInline(admin.TabularInline):
    model = PrimaryRef
    extra = 1


class SecondaryRefInline(admin.TabularInline):
    model = SecondaryRef
    extra = 1


class CardLinkFromInline(admin.TabularInline):
    model = CardLink
    fk_name = 'from_card'
    extra = 0
    verbose_name = 'リンク先カード'
    verbose_name_plural = 'カード間リンク'
    readonly_fields = ['created_by', 'created_at']


@admin.register(Card)
class CardAdmin(SimpleHistoryAdmin):
    list_display = ['card_id', 'scholar', 'headword', 'language', 'card_type', 'is_public', 'updated_at']
    list_filter = ['scholar', 'language', 'card_type', 'is_public']
    search_fields = ['card_id', 'headword', 'headword_hk', 'transcription']
    readonly_fields = ['created_at', 'updated_at', 'created_by']
    filter_horizontal = ['keywords']
    inlines = [PrimaryRefInline, SecondaryRefInline, CardLinkFromInline]
    history_list_display = ['headword', 'transcription', 'language', 'is_public']

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(CardLink)
class CardLinkAdmin(admin.ModelAdmin):
    list_display = ['from_card', 'to_card', 'link_type', 'created_by', 'created_at']
    list_filter = ['link_type']
    readonly_fields = ['created_by', 'created_at']

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
