#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает секцию #finance для index.html D-STUDIO.

Карточек пятнадцать и они отличаются только данными — руками такой блок
не пишут: одна забытая маркировка erid в такой пачке не находится глазами.
Скрипт лежит рядом с tools/gen_art.py, которым сделаны иллюстрации сайта.
"""
import html
import re
import pathlib

ROOT = pathlib.Path('/Users/openclaw/dstudio-landing')

CARDS = [
    # (партнёр, продукт, логотип|None, tone, [(dt, dd), ...], url)
    ('cards', 'Т-Банк', 'Карта Black', 'tbank', None, [
        ('Кэшбэк', 'до 30%'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/MVIeBsSA?erid=Kra23xCCG'),

    ('cards', 'УБРиР', 'Карта «My Life»', 'ubrr', None, [
        ('Кэшбэк', 'до 10% в категориях'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/TzoM0Y40?erid=2SDnjdsbvtS'),

    ('cards', 'ОТП Банк', 'ОТП Карта', 'otp', None, [
        ('Кэшбэк', 'до 15% в категориях'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/eMrcIZzh?erid=2SDnjeiRuUn'),

    ('cards', 'АК Барс Банк', 'Дебетовая карта', 'akbars', None, [
        ('Кэшбэк', 'до 10% в категориях'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/vDKV89Cq?erid=2SDnjdG7KhL'),

    # Логотипа нет: домен банка не отдаёт иконку. Плашка с инициалами,
    # #12833B к белой букве — 4.84:1, к фону карточки #1c1c1c — 3.5:1.
    ('cards', 'Россельхозбанк', 'Дебетовая карта', None, ('#12833B', '#ffffff'), [
        ('Кэшбэк', 'до 10% в категориях'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/DtinAPn5?erid=2SDnjf3YxGr'),

    ('cards', 'Фора-Банк', 'Карта «Всё включено»', 'forabank', None, [
        ('Кэшбэк', 'до 10% в категориях'), ('Обслуживание', '0 ₽'),
        ('Выпуск', 'доставка курьером')],
     'https://trk.ppdu.ru/click/6pq4sZsn?erid=2SDnjeLQiFt'),

    ('loans', 'Простой вопрос', 'Займ на карту', 'prostoyvopros', None, [
        ('Сумма', 'до 100 000 ₽'), ('Срок', 'до 364 дней'), ('Решение', 'за 10 минут')],
     'https://trk.ppdu.ru/click/KoteJJLE?erid=2SDnjckDMpf'),

    ('loans', 'Деньги на дом', 'Займ на карту', 'denginadom', None, [
        ('Сумма', 'до 30 000 ₽'), ('Срок', 'до 24 недель'), ('Решение', 'в день обращения')],
     'https://trk.ppdu.ru/click/qKQNgkOT?erid=2SDnjcx6GXD'),

    ('loans', 'Max Credit', 'Займ на карту', 'maxcredit', None, [
        ('Сумма', 'до 30 000 ₽'), ('Срок', 'до 30 дней'), ('Решение', 'за 15 минут')],
     'https://trk.ppdu.ru/click/XtUcqp4q?erid=2SDnjcT1SY3'),

    ('loans', 'Быстроденьги', 'Займ на карту', 'bistrodengi', None, [
        ('Сумма', 'до 100 000 ₽'), ('Срок', 'до 168 дней'), ('Решение', 'за 10 минут')],
     'https://trk.ppdu.ru/click/4P1Krql8?erid=2SDnjcrSm9t'),

    ('loans', 'MoneyMan', 'Займ на карту', 'moneyman', None, [
        ('Сумма', 'до 100 000 ₽'), ('Срок', 'до 126 дней'), ('Решение', 'за 5 минут')],
     'https://trk.ppdu.ru/click/TdGq1LH3?erid=2SDnjdTrs6M'),

    ('loans', 'СМС Финанс', 'Займ на карту', 'smsfinance', None, [
        ('Сумма', 'до 30 000 ₽'), ('Срок', 'до 30 дней'), ('Решение', 'за 10 минут')],
     'https://trk.ppdu.ru/click/osUYz3c0?erid=2SDnjesdHkq'),

    ('loans', 'Небус', 'Займ на карту', 'nebus', None, [
        ('Сумма', 'до 100 000 ₽'), ('Срок', 'до 25 недель'), ('Решение', 'за 10 минут')],
     'https://trk.ppdu.ru/click/YpPODbmm?erid=2SDnjdb34Cr'),

    ('loans', 'Финмолл', 'Займ на карту', 'finmoll', None, [
        ('Сумма', 'до 100 000 ₽'), ('Срок', 'до 52 недель'), ('Решение', 'за 15 минут')],
     'https://trk.ppdu.ru/click/FkN3NUAj?erid=2SDnjd4YnrC'),

    ('loans', 'ЛигаМФО', 'Займ на карту и наличными', 'ligamfo', None, [
        ('Сумма', 'до 60 000 ₽'), ('Срок', 'до 9 месяцев'), ('Решение', 'за 15 минут')],
     'https://trk.ppdu.ru/click/Jdjmamfz?erid=2SDnjcLiT52'),
]

CTA = {'cards': 'Заказать карту', 'loans': 'Получить деньги'}

ARROW = ('<svg class="btn__arrow" viewBox="0 0 16 16" aria-hidden="true" focusable="false" '
         'width="16" height="16">'
         '<path d="M6 3h7v7M13 3 6.5 9.5" fill="none" stroke="currentColor" stroke-width="1.6" '
         'stroke-linecap="round" stroke-linejoin="round"/>'
         '<path d="M11 11.5V13H3V5h1.5" fill="none" stroke="currentColor" stroke-width="1.6" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def erid_of(url):
    m = re.search(r'[?&]erid=([A-Za-z0-9_-]+)', url)
    if not m:
        raise SystemExit('НЕТ erid в ссылке: ' + url)
    return m.group(1)


def initials(name):
    words = [w for w in re.split(r'[\s.\-—]+', name) if w]
    return (words[0][0] + words[1][0]).upper() if len(words) > 1 else words[0][0].upper()


def card_html(i, item):
    group, partner, product, logo, tone, specs, url = item
    e = html.escape
    erid = erid_of(url)

    # Абзац «Реклама…» стоит ПЕРЕД кнопкой и остаётся обычным видимым текстом:
    # он должен прозвучать до того, как человек решит нажать. Ни aria-describedby
    # на кнопку (иначе строка читается дважды на каждой из пятнадцати карточек),
    # ни lang="en" на токене (это не текст на языке, а код: русский движок и так
    # читает латиницу по буквам, а переключение голоса ради девяти символов
    # только мешает).

    if logo:
        # aria-hidden на обёртке не нужен: alt="" уже убирает картинку из дерева
        # доступности, а лишний aria-hidden скрыл бы и то, что положат внутрь потом
        tile = ('<span class="offer__logo">'
                '<img src="img/logos/%s.png" alt="" width="52" height="52" loading="lazy" decoding="async">'
                '</span>' % logo)
    else:
        # здесь aria-hidden обязателен: внутри текст (инициалы), а название банка
        # и так стоит рядом заголовком
        tile = ('<span class="offer__logo offer__logo--mono" aria-hidden="true" '
                'style="--tone: %s; --tone-ink: %s">%s</span>'
                % (tone[0], tone[1], e(initials(partner))))

    rows = '\n'.join(
        '            <div><dt>%s</dt><dd>%s</dd></div>' % (e(dt), e(dd)) for dt, dd in specs)

    return f"""          <li class="offer">
            <div class="offer__top">
              {tile}
              <h4 class="offer__name">
                <span class="offer__partner">{e(partner)}</span>
                <span class="offer__kind">{e(product)}</span>
              </h4>
            </div>
            <dl class="offer__specs">
{rows}
            </dl>
            <p class="offer__ad">Реклама. Идентификатор erid: {e(erid)}</p>
            <a class="btn btn--solid offer__link" href="{e(url)}"
               target="_blank" rel="sponsored nofollow noopener">
              {CTA[group]}<span class="vh"> — {e(partner)}, {e(product)} (открывается в новой вкладке)</span>{ARROW}
            </a>
          </li>"""


def group_html(group, title, note, start):
    items = [(i, c) for i, c in enumerate(CARDS, 1) if c[0] == group]
    cards = '\n\n'.join(card_html(i, c) for i, c in items)
    return f"""        <div class="offers-group">
          <h3 class="offers-group__title">{title}</h3>
          <p class="offers-group__note">{note}</p>
          <ul class="offers" role="list">
{cards}
          </ul>
        </div>"""


SECTION = """    <!-- ------------------------------------------------------- FINANCE -->
    <!-- Реклама партнёров. Карточки собраны скриптом tools/gen_finance.py:
         правьте данные в нём и перегенерируйте, иначе легко потерять
         обязательную маркировку erid на одной карточке из пятнадцати. -->
    <section id="finance" class="section" tabindex="-1">
      <div class="wrap">
        <p class="eyebrow">Реклама партнёров · комиссии для вас нет</p>
        <h2 class="section__title">Карты и займы</h2>
        <p class="section__lead">
          Пятнадцать предложений банков и микрофинансовых организаций: слева сумма
          и срок, справа — за сколько принимают решение. Кнопка ведёт на официальный
          сайт партнёра, там же и точные условия: тарифы меняются чаще, чем страницы.
        </p>

        <!-- Пятнадцать карточек = пятнадцать обязательных Tab на пути к форме
             заявки. Ссылка показывается только под фокусом с клавиатуры. -->
        <a class="skip-inline" href="#stages">Пропустить каталог предложений</a>

{groups}

        <p class="finance__disclaimer">
          <strong>Этот сайт не выдаёт займы и не оформляет карты.</strong>
          Это реклама партнёров: решение принимает банк или микрофинансовая организация,
          договор вы заключаете с ними напрямую. Суммы, сроки и ставки указаны как
          максимальные рекламные значения — точные условия покажет кредитор до подписания.
          Финансовые услуги — 18+. Комиссию за переход с вас никто не берёт.
        </p>
      </div>
    </section>

"""


def main():
    groups = '\n\n'.join([
        group_html('cards', 'Дебетовые карты с кэшбэком',
                   'Возвращают процент с обычных покупок. Обслуживание бесплатное '
                   'при выполнении условий банка — их банк показывает при оформлении.', 1),
        group_html('loans', 'Займы МФО',
                   'Когда деньги нужны сегодня. Ставка и переплата зависят от срока: '
                   'чем короче, тем дешевле. Предел по закону — 0,8% в день.', 7),
    ])
    section = SECTION.replace('{groups}', groups)

    path = ROOT / 'index.html'
    src = path.read_text(encoding='utf-8')

    # Секция каталога вставляется перед блоком «Как это работает».
    # Якорь — комментарий этой секции: он переживает перегенерацию, в отличие
    # от разметки внутри.
    anchor = '    <!-- -------------------------------------------------------- STAGES -->'
    if anchor not in src:
        raise SystemExit('не найден якорь QUOTE — вставлять некуда')

    # повторный запуск не должен плодить секции
    src = re.sub(r'    <!-- -+ FINANCE -->.*?</section>\n\n', '', src, flags=re.S)
    src = src.replace(anchor, section + anchor, 1)

    # пункт меню — один раз
    if '#finance">' not in src.split('<main', 1)[0]:
        src = src.replace('          <li><a href="#stages">Этапы работы</a></li>\n',
                          '          <li><a href="#finance">Оплата</a></li>\n'
                          '          <li><a href="#stages">Этапы работы</a></li>\n', 1)

    path.write_text(src, encoding='utf-8')

    eridy = [erid_of(c[6]) for c in CARDS]
    print('карточек:', len(CARDS), '| маркировок erid:', len(eridy),
          '| уникальных:', len(set(eridy)))


if __name__ == '__main__':
    main()
