/* =========================================================================
   D-STUDIO — поведение лендинга.
   Без зависимостей. Всё управление состоянием — через одни и те же функции,
   чтобы клавиатура и скринридер не расходились с картинкой.
   ========================================================================= */
(function () {
  'use strict';

  var root    = document.documentElement;
  var header  = document.getElementById('site-header');
  var burger  = document.getElementById('burger');
  var siteNav = document.getElementById('site-nav');
  /* #sr-alert намеренно не используется: assertive-область нужна только для
     по-настоящему прерывающих событий, а не для ответа на действие пользователя. */

  var reduced = function () {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  };
  var isMobile = function () {
    return window.matchMedia('(max-width: 1023px)').matches;
  };

  /* ------------------------------------- прорисовка эскиза в шапке ---- */

  /* Контуры интерьера «рисуются» при загрузке. Длину штриха берём у каждого
     контура его собственную (getTotalLength), иначе короткие линии
     дорисовывались бы раньше длинных и эффект рассыпался бы.

     Порядок важен: пока скрипт не отработал, эскиз просто НАРИСОВАН. Прячем
     контуры и сразу запускаем анимацию — так при выключенном JS, ошибке или
     запрете на движение остаётся статичная картинка, а не пустой экран.
     Общий блок @media (prefers-reduced-motion: reduce) в стилях обнуляет
     длительность анимаций, но не вернул бы stroke-dashoffset — поэтому здесь
     мы просто ничего не трогаем.

     Вся отрисовка укладывается примерно в 3,2 секунды и не повторяется:
     контрол «остановить» по 2.2.2 требуется только начиная с пяти секунд. */
  (function drawHeroArt() {
    var art = document.querySelector('.hero__art');
    if (!art || reduced()) return;

    /* Пришли по якорю — страница сразу уезжает вниз, а мы бы в это время
       перерисовывали полноэкранный слой из полусотни контуров. Прокрутка к
       цели важнее эффекта, которого всё равно не увидят. */
    if (location.hash && location.hash.length > 1) return;

    /* Слой может быть скрыт настройками (forced-colors, меньше прозрачности):
       у скрытого элемента getTotalLength() на части движков вернёт 0, и мы
       записали бы контурам нулевой штрих. */
    if (!art.getClientRects().length) return;

    var STEP = 40;    // сдвиг старта соседних контуров, мс
    var DRAW = 900;   // сколько рисуется один контур, мс

    var shapes = art.querySelectorAll(
      'path[stroke], rect[stroke], line[stroke], polyline[stroke], polygon[stroke], ellipse[stroke], circle[stroke]');

    Array.prototype.forEach.call(shapes, function (el, i) {
      var len;
      try {
        len = el.getTotalLength();
      } catch (e) {
        return;         // фигура без геометрии — оставляем нарисованной
      }
      if (!len || !isFinite(len)) return;

      el.style.setProperty('--len', len);
      el.style.strokeDasharray = len;
      el.style.strokeDashoffset = len;
      el.style.animation = 'hero-draw ' + DRAW + 'ms ease-out ' + (i * STEP) + 'ms forwards';
    });
  })();

  /* ---------------------------------------------- живые области ------- */

  var regionTimers = new WeakMap();

  /* Живую область обязательно чистим перед записью: одинаковый текст подряд
     иначе не объявляется. Таймер запоминаем, чтобы два сообщения в одном
     тике не перебили друг друга. */
  function writeToRegion(el, message) {
    if (!el) return;
    clearTimeout(regionTimers.get(el));
    el.textContent = '';
    regionTimers.set(el, setTimeout(function () {
      var dlg = el.closest ? el.closest('dialog') : null;
      if (dlg && !dlg.open) return;      // диалог закрыли — объявлять уже некуда
      el.textContent = message;
    }, 80));
  }

  /* Демо-режим (GitHub Pages без PHP): флаг ставит инлайновый скрипт в <head>. */
  var DEMO = root.dataset.demo === 'true';
  var DEMO_RESULT = 'Ничего не отправлено: это демо-версия сайта. ' +
                    'Заявку примем по телефону +7 495 000-00-00.';

  /* Ссылку на пояснение вешаем только в демо-режиме: элемент, на который
     указывает aria-describedby, попадает в описание даже когда скрыт. */
  function describeBy(el, id) {
    if (!el) return;
    var cur = (el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
    if (cur.indexOf(id) === -1) {
      cur.unshift(id);
      el.setAttribute('aria-describedby', cur.join(' '));
    }
  }

  /* ---------------------------------------------- блокировка скролла -- */

  var lockCount = 0;
  function lockScroll() {
    if (lockCount === 0) root.classList.add('is-scroll-locked');
    lockCount++;
  }
  function unlockScroll() {
    lockCount = Math.max(0, lockCount - 1);
    if (lockCount === 0) root.classList.remove('is-scroll-locked');
  }

  /* ---------------------------------------------- высота шапки -------- */

  function syncHeaderH() {
    root.style.setProperty('--header-h',
      Math.round(header.getBoundingClientRect().height) + 'px');
  }
  syncHeaderH();
  if (window.ResizeObserver) new ResizeObserver(syncHeaderH).observe(header);
  else window.addEventListener('resize', syncHeaderH);

  /* Фокус не должен уезжать под липкую шапку (SC 2.4.11).
     CSS scroll-padding помогает только когда прокрутка реально происходит. */
  document.addEventListener('focusin', function (e) {
    var el = e.target;
    if (!(el instanceof HTMLElement) || el === document.body) return;
    if (el.closest('dialog') || el.closest('#site-nav')) return;

    var cs = getComputedStyle(root);
    var gap = parseFloat(cs.getPropertyValue('--focus-gap')) || 16;
    var headerH = parseFloat(cs.getPropertyValue('--header-h')) || 0;
    var overlap = (headerH + gap) - el.getBoundingClientRect().top;
    if (overlap > 0) {
      window.scrollBy({ top: -overlap, behavior: reduced() ? 'auto' : 'smooth' });
    }
  });

  /* ---------------------------------------------- мобильное меню ------ */

  /* Инертим всё, кроме шапки: в ней живут и бургер, и само меню. */
  function setOutsideInert(state) {
    var main = document.getElementById('main');
    var footer = document.querySelector('.footer');
    [main, footer].forEach(function (n) { if (n) n.inert = state; });
  }

  function openMobileMenu() {
    siteNav.hidden = false;
    burger.setAttribute('aria-expanded', 'true');
    setOutsideInert(true);
    lockScroll();
    var first = siteNav.querySelector('a, button');
    (first || siteNav).focus({ preventScroll: true });
  }

  function closeMobileMenu(opts) {
    var returnFocus = !opts || opts.returnFocus !== false;
    if (burger.getAttribute('aria-expanded') !== 'true') return;
    var focusWasInside = siteNav.contains(document.activeElement);
    setOutsideInert(false);                 // снимаем inert ДО переноса фокуса
    burger.setAttribute('aria-expanded', 'false');
    if (isMobile()) siteNav.hidden = true;
    unlockScroll();
    if (returnFocus && focusWasInside) burger.focus({ preventScroll: true });
  }

  function syncNavForViewport() {
    if (isMobile()) {
      if (burger.getAttribute('aria-expanded') !== 'true') siteNav.hidden = true;
    } else {
      closeMobileMenu({ returnFocus: false });
      siteNav.hidden = false;
    }
  }
  syncNavForViewport();

  burger.addEventListener('click', function () {
    if (burger.getAttribute('aria-expanded') === 'true') closeMobileMenu();
    else openMobileMenu();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && burger.getAttribute('aria-expanded') === 'true') closeMobileMenu();
  });

  var mqDesktop = window.matchMedia('(min-width: 1024px)');
  var mqHandler = function () { syncNavForViewport(); };
  if (mqDesktop.addEventListener) mqDesktop.addEventListener('change', mqHandler);
  else mqDesktop.addListener(mqHandler);

  /* ---------------------------------------------- якорная навигация --- */

  function goToHash(hash, opts) {
    var id = decodeURIComponent(hash.slice(1));
    var target = document.getElementById(id);
    if (!target) return false;
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
    target.scrollIntoView({ block: 'start', behavior: (opts && opts.instant) || reduced() ? 'auto' : 'smooth' });
    return true;
  }

  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[href^="#"]:not([href="#"]):not(.skip-link)');
    if (!link || link.pathname !== location.pathname) return;
    var target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (!target) return;

    e.preventDefault();
    closeMobileMenu({ returnFocus: false });
    history.pushState(null, '', link.hash);
    goToHash(link.hash);
  });

  window.addEventListener('popstate', function () {
    if (location.hash) goToHash(location.hash, { instant: true });
  });
  if (location.hash) {
    window.addEventListener('load', function () { goToHash(location.hash, { instant: true }); });
  }

  /* ---------------------------------------------- подсветка раздела --- */

  var navLinks = Array.prototype.slice.call(siteNav.querySelectorAll('a[href^="#"]'));
  var sections = navLinks.map(function (a) {
    return document.getElementById(a.hash.slice(1));
  }).filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    var visible = new Set();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) visible.add(en.target); else visible.delete(en.target);
      });
      var current = sections.filter(function (s) { return visible.has(s); })[0];
      navLinks.forEach(function (a) {
        if (current && a.hash === '#' + current.id) a.setAttribute('aria-current', 'true');
        else a.removeAttribute('aria-current');
      });
    }, { rootMargin: '-30% 0px -55% 0px' });
    sections.forEach(function (s) { io.observe(s); });
  }

  /* ---------------------------------------------- FAQ ----------------- */

  Array.prototype.forEach.call(document.querySelectorAll('.faq__btn'), function (btn) {
    var panel = document.getElementById(btn.getAttribute('aria-controls'));
    if (!panel) return;
    btn.addEventListener('click', function () {
      var expanded = btn.getAttribute('aria-expanded') === 'true';
      if (expanded) {
        if (panel.contains(document.activeElement)) btn.focus();
        panel.hidden = true;
        btn.setAttribute('aria-expanded', 'false');
      } else {
        panel.hidden = false;
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  /* ---------------------------------------------- диалоги ------------- */

  var triggerMap = new WeakMap();
  var awaitingClose = new WeakSet();   // диалог открыт и ждёт разбора закрытия

  function openDialog(dialog, opts) {
    opts = opts || {};
    if (dialog.open) return;
    triggerMap.set(dialog, opts.trigger || document.activeElement);
    awaitingClose.add(dialog);
    lockScroll();
    dialog.showModal();
    (opts.focusTarget || dialog).focus({ preventScroll: true });
  }

  function wireDialog(dialog, opts) {
    opts = opts || {};

    /* Единая точка разбора закрытия: Esc, кнопка, клик мимо, dialog.close().
       Вызывается ровно один раз на каждое открытие. */
    function handleClosed() {
      if (!awaitingClose.has(dialog)) return;
      awaitingClose.delete(dialog);
      unlockScroll();
      var target = (opts.onClose && opts.onClose()) || triggerMap.get(dialog);
      triggerMap.delete(dialog);
      if (!target || !target.isConnected) {
        var h1 = document.querySelector('main h1');
        if (h1) { h1.setAttribute('tabindex', '-1'); h1.focus({ preventScroll: true }); }
        return;
      }
      target.focus({ preventScroll: true });
    }

    dialog.addEventListener('close', handleClosed);
    /* Подстраховка: в отдельных движках событие close у <dialog> не приходит.
       Атрибут open снимается всегда — по нему и ловим факт закрытия. */
    if (window.MutationObserver) {
      new MutationObserver(function () {
        if (!dialog.open) handleClosed();
      }).observe(dialog, { attributes: true, attributeFilter: ['open'] });
    }

    Array.prototype.forEach.call(dialog.querySelectorAll('.js-dialog-close'), function (b) {
      b.addEventListener('click', function () { dialog.close(); });
    });
  }

  function isPointOutside(dialog, e) {
    var r = dialog.getBoundingClientRect();
    if (!r.width || !r.height) return false;
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  }

  function enableLightDismiss(dialog) {
    var pressInside = false;
    dialog.addEventListener('pointerdown', function (e) { pressInside = !isPointOutside(dialog, e); });
    dialog.addEventListener('click', function (e) {
      if (e.detail === 0) return;          // клик, синтезированный с клавиатуры
      if (pressInside) return;
      if (e.target !== dialog) return;
      if (!isPointOutside(dialog, e)) return;
      dialog.close('dismiss');
    });
  }

  /* ---------------------------------------------- форма-заявка -------- */

  var orderDialog  = document.getElementById('order-dialog');
  var orderForm    = document.getElementById('order-form');
  var orderHeading = document.getElementById('order-title');
  var orderTariffSpan = document.getElementById('order-title-tariff');
  var orderTariffField = document.getElementById('order-tariff');
  var orderSuccess = document.getElementById('order-success');
  var orderLive    = document.getElementById('order-live');

  wireDialog(orderDialog);

  /* Каждое открытие начинается с чистого состояния: иначе на свежей форме
     остаются красная сводка и aria-invalid от прошлой попытки. Введённые
     значения при этом сохраняются намеренно. */
  function resetOrderDialog() {
    orderForm.hidden = false;
    orderSuccess.hidden = true;
    document.getElementById('order-result').hidden = true;
    document.getElementById('order-errors').hidden = true;
    Array.prototype.forEach.call(orderForm.querySelectorAll('[aria-invalid]'), function (f) {
      f.removeAttribute('aria-invalid');
    });
    Array.prototype.forEach.call(orderForm.querySelectorAll('.field__error'), function (n) {
      n.textContent = '';
    });
    orderLive.textContent = '';
  }

  Array.prototype.forEach.call(document.querySelectorAll('.js-order'), function (btn) {
    btn.addEventListener('click', function () {
      var tariff = btn.dataset.tariff || 'дизайн-проект';
      orderTariffSpan.textContent = tariff;
      orderTariffField.value = tariff;
      resetOrderDialog();
      openDialog(orderDialog, { trigger: btn, focusTarget: orderHeading });
    });
  });

  /* ---------------------------------------------- валидация форм ------ */

  var LABELS = {
    name: 'Имя',
    phone: 'Телефон',
    consent: 'Согласие на обработку персональных данных'
  };

  function errorNodeFor(field) {
    var described = (field.getAttribute('aria-describedby') || '').split(/\s+/);
    for (var i = 0; i < described.length; i++) {
      var n = document.getElementById(described[i]);
      if (n && n.classList.contains('field__error')) return n;
    }
    return null;
  }

  function messageFor(field) {
    var label = LABELS[field.name] || 'Поле';
    if (field.type === 'checkbox') return 'Ошибка: подтвердите согласие на обработку персональных данных.';
    if (field.validity.valueMissing) return 'Ошибка: заполните поле «' + label + '».';
    if (field.name === 'phone') return 'Ошибка: укажите телефон в формате +7 999 123-45-67.';
    return 'Ошибка: проверьте поле «' + label + '».';
  }

  function phoneOk(value) {
    return (value.replace(/\D/g, '').length >= 10);
  }

  function validateField(field) {
    var ok = field.checkValidity();
    if (ok && field.name === 'phone') ok = phoneOk(field.value);
    var node = errorNodeFor(field);
    if (ok) {
      field.removeAttribute('aria-invalid');
      if (node) node.textContent = '';
    } else {
      field.setAttribute('aria-invalid', 'true');
      if (node) node.textContent = messageFor(field);
    }
    return ok;
  }

  function setupForm(form, options) {
    var summary = options.summary;
    var status = options.status;
    var live = options.live;
    var submitBtn = options.submit;
    var fields = Array.prototype.filter.call(form.elements, function (el) {
      return el.willValidate && el.type !== 'submit' && el.type !== 'hidden';
    });
    var submitted = false;
    var busy = false;

    fields.forEach(function (field) {
      field.addEventListener('blur', function () { if (submitted) validateField(field); });
      field.addEventListener('input', function () {
        if (field.getAttribute('aria-invalid') === 'true') validateField(field);
      });
      field.addEventListener('change', function () {
        if (submitted && field.type === 'checkbox') validateField(field);
      });
    });

    function showSummary(invalid) {
      var list = summary.querySelector('.error-summary__list');
      list.textContent = '';
      invalid.forEach(function (field) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = '#' + field.id;
        a.textContent = (LABELS[field.name] || 'Поле') + ' — ' +
          messageFor(field).replace(/^Ошибка:\s*/, '');
        a.addEventListener('click', function (ev) {
          ev.preventDefault();
          field.focus();
        });
        li.appendChild(a);
        list.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      submitted = true;

      var invalid = fields.filter(function (f) { return !validateField(f); });
      if (invalid.length) {
        showSummary(invalid);
        return;
      }
      summary.hidden = true;

      /* Демо: поля проверили, но отправлять некуда. Ветку держим до busy и
         aria-disabled — блокировать кнопку не от чего, асинхронности нет. */
      if (DEMO) {
        options.onDemo();
        return;
      }

      busy = true;
      submitBtn.setAttribute('aria-disabled', 'true');
      if (status) { status.textContent = 'Отправляем…'; status.removeAttribute('data-state'); }
      writeToRegion(live, 'Отправляем…');

      var data = new FormData(form);
      fetch(form.action, { method: 'POST', body: data })
        .then(function (res) {
          if (!res.ok) throw new Error(String(res.status));
          return res.text();
        })
        .then(function () {
          form.reset();
          fields.forEach(function (f) {
            f.removeAttribute('aria-invalid');
            var n = errorNodeFor(f); if (n) n.textContent = '';
          });
          submitted = false;
          options.onSuccess();
        })
        .catch(function () {
          var msg = 'Не удалось отправить заявку. Проверьте соединение или позвоните: +7 495 000-00-00.';
          if (status) { status.textContent = msg; status.setAttribute('data-state', 'error'); }
          writeToRegion(live, msg);
        })
        .then(function () {
          busy = false;
          submitBtn.removeAttribute('aria-disabled');
        });
    });
  }

  var contactForm = document.getElementById('contact-form');
  var contactStatus = document.getElementById('contact-status');
  var srStatus = document.getElementById('sr-status');

  var PHONE_LINK = '<a href="tel:+74950000000">' +
    '<span class="vh">Позвонить по телефону </span>+7 495 000-00-00</a>';

  setupForm(contactForm, {
    summary: document.getElementById('contact-errors'),
    status: contactStatus,
    live: srStatus,
    submit: document.getElementById('contact-submit'),
    onSuccess: function () {
      contactStatus.textContent = 'Заявка отправлена. Перезвоним в течение рабочего дня.';
      contactStatus.setAttribute('data-state', 'ok');
      writeToRegion(srStatus, 'Заявка отправлена. Перезвоним в течение рабочего дня.');
    },
    onDemo: function () {
      contactStatus.innerHTML = 'Ничего не отправлено: это демо-версия сайта. ' +
        'Заявку примем по телефону ' + PHONE_LINK + '.';
      contactStatus.setAttribute('data-state', 'notice');
      writeToRegion(srStatus, DEMO_RESULT);
    }
  });

  var orderResult = document.getElementById('order-result');
  var orderResultTitle = document.getElementById('order-result-title');

  setupForm(orderForm, {
    summary: document.getElementById('order-errors'),
    status: null,
    live: orderLive,
    submit: document.getElementById('order-submit'),
    onSuccess: function () {
      orderForm.hidden = true;
      orderSuccess.hidden = false;
      orderSuccess.focus({ preventScroll: true });
    },
    /* В демо форму не прячем и не чистим: человек только что ввёл телефон,
       и следующий шаг — продиктовать его же по звонку. */
    onDemo: function () {
      orderResult.hidden = false;
      orderResultTitle.focus({ preventScroll: true });
    }
  });

  if (DEMO) {
    describeBy(document.getElementById('contact-name'), 'contact-demo-note');
    describeBy(document.getElementById('contact-submit'), 'contact-demo-note');
    describeBy(document.getElementById('contact-submit'), 'contact-demo-alt');
    describeBy(document.getElementById('order-name'), 'order-demo-note');
    describeBy(document.getElementById('order-submit'), 'order-demo-note');
    describeBy(document.getElementById('order-submit'), 'order-demo-alt');
  }

  /* ---------------------------------------------- лайтбокс ------------ */

  var lightbox = document.getElementById('lightbox');
  var lbImage  = document.getElementById('lb-image');
  var lbFigure = document.getElementById('lb-figure');
  var lbCaption = document.getElementById('lb-caption');
  var lbCounter = document.getElementById('lb-counter');
  var lbLive   = document.getElementById('lb-live');
  var triggers = Array.prototype.slice.call(document.querySelectorAll('.gallery__trigger'));
  var works = triggers.map(function (t) {
    var img = t.querySelector('img');
    var cap = t.closest('figure').querySelector('figcaption');
    return { src: img.getAttribute('src'), alt: img.alt, caption: cap.textContent.trim() };
  });
  var lbIndex = 0;
  var announceTimer = null;

  function renderLb(announce) {
    var w = works[lbIndex];
    lbImage.setAttribute('src', w.src);
    lbImage.alt = w.alt;
    lbCaption.textContent = w.caption;
    lbCounter.textContent = '(' + (lbIndex + 1) + ' из ' + works.length + ')';
    if (announce) {
      clearTimeout(announceTimer);
      announceTimer = setTimeout(function () {
        writeToRegion(lbLive, w.caption + '. Работа ' + (lbIndex + 1) + ' из ' + works.length + '.');
      }, 400);
    }
  }

  function go(step) {
    lbIndex = (lbIndex + step + works.length) % works.length;
    renderLb(true);
  }

  triggers.forEach(function (t, i) {
    t.addEventListener('click', function () {
      lbIndex = i;
      renderLb(false);
      openDialog(lightbox, { trigger: t, focusTarget: lbFigure });
    });
  });

  document.getElementById('lb-prev').addEventListener('click', function () { go(-1); });
  document.getElementById('lb-next').addEventListener('click', function () { go(1); });

  lightbox.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.target.matches('input, textarea, select, [contenteditable]')) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    else if (e.key === 'Home') { e.preventDefault(); lbIndex = 0; renderLb(true); }
    else if (e.key === 'End') { e.preventDefault(); lbIndex = works.length - 1; renderLb(true); }
  });

  /* Возвращаем фокус на ту работу, которую человек смотрел последней,
     а не на ту, с которой он начал: контекст на экране изменился. */
  wireDialog(lightbox, {
    onClose: function () {
      var t = triggers[lbIndex];
      t.scrollIntoView({ block: 'center', behavior: reduced() ? 'auto' : 'smooth' });
      return t;
    }
  });

  if ('closedBy' in HTMLDialogElement.prototype) lightbox.closedBy = 'any';
  else enableLightDismiss(lightbox);
  /* У формы-заявки light dismiss намеренно выключен: случайный клик мимо
     не должен стирать введённые данные. */
})();
