const burger = document.querySelector('.burger');
const mobileNav = document.querySelector('.mobile-nav');
const mobileNavClose = document.querySelector('.mobile-nav__close');
const header = document.querySelector('.header');
const heroVideo = document.querySelector('.hero__video');

let lastFocusedElement = null;

function openMobileNav() {
  if (!mobileNav || !burger) return;
  lastFocusedElement = document.activeElement;
  mobileNav.classList.add('is-open');
  burger.classList.add('is-open');
  burger.setAttribute('aria-expanded', 'true');
  mobileNav.removeAttribute('inert');
  mobileNav.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';
  const firstLink = mobileNav.querySelector('a, button');
  if (firstLink) firstLink.focus();
}

function closeMobileNav() {
  if (!mobileNav || !burger) return;
  if (!mobileNav.classList.contains('is-open')) return;
  mobileNav.classList.remove('is-open');
  burger.classList.remove('is-open');
  burger.setAttribute('aria-expanded', 'false');
  mobileNav.setAttribute('inert', '');
  mobileNav.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
  if (lastFocusedElement && typeof lastFocusedElement.focus === 'function') {
    lastFocusedElement.focus();
  }
}

document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener('click', (e) => {
    const id = link.getAttribute('href');
    if (id === '#' || id.length < 2) return;
    const target = document.querySelector(id);
    if (!target) return;
    e.preventDefault();

    closeMobileNav();

    const headerOffset = header ? header.offsetHeight : 80;
    const top = target.getBoundingClientRect().top + window.pageYOffset - headerOffset;
    window.scrollTo({ top, behavior: 'smooth' });
  });
});

if (burger) {
  burger.addEventListener('click', () => {
    if (mobileNav.classList.contains('is-open')) closeMobileNav();
    else openMobileNav();
  });
}

if (mobileNavClose) mobileNavClose.addEventListener('click', closeMobileNav);

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeMobileNav();
  if (e.key === 'Tab' && mobileNav && mobileNav.classList.contains('is-open')) {
    const focusable = mobileNav.querySelectorAll('a, button');
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
});

const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const isDesktop = window.matchMedia('(min-width: 821px) and (hover: hover)').matches;
const isMobile = window.matchMedia('(max-width: 820px)').matches;

/* ===== 1. Reveal-анимация при скролле ===== */
(function initReveal() {
  const els = document.querySelectorAll(
    '.section-head, .portfolio__item, .service, .stat, .gift__inner, .cta__inner, .media__filter, .media-card'
  );
  if (!els.length) return;

  if (prefersReducedMotion) {
    els.forEach(el => el.classList.add('is-visible'));
    return;
  }

  els.forEach(el => el.classList.add('reveal'));

  const io = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

  els.forEach(el => io.observe(el));
})();

/* ===== 2. Hero video ===== */
if (heroVideo) {
  heroVideo.muted = true;
  heroVideo.setAttribute('playsinline', '');

  const tryPlay = () => {
    const p = heroVideo.play();
    if (p && typeof p.catch === 'function') p.catch(() => {});
  };

  const conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  const saveData = conn && conn.saveData;
  const shouldPlay = !prefersReducedMotion && !isMobile && !saveData;

  if (shouldPlay) {
    if (heroVideo.readyState >= 2) tryPlay();
    heroVideo.addEventListener('loadeddata', tryPlay, { once: true });
    heroVideo.addEventListener('canplay', tryPlay, { once: true });

    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) tryPlay();
    });
  } else {
    heroVideo.removeAttribute('autoplay');
    heroVideo.pause();
  }
}

/* ===== 3. Hero parallax (3D-глубина) ===== */
if (isDesktop && heroVideo && !prefersReducedMotion) {
  let ticking = false;
  const onScrollParallax = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const scrolled = window.pageYOffset;
      if (scrolled < window.innerHeight) {
        heroVideo.style.transform = `translateY(${scrolled * 0.15}px) scale(1.05)`;
      }
      ticking = false;
    });
  };
  window.addEventListener('scroll', onScrollParallax, { passive: true });
}

/* ===== 4. Header on scroll ===== */
let headerTicking = false;
const onScrollHeader = () => {
  if (!header) return;
  if (headerTicking) return;
  headerTicking = true;
  requestAnimationFrame(() => {
    if (window.pageYOffset > 40) {
      header.classList.add('is-scrolled');
    } else {
      header.classList.remove('is-scrolled');
    }
    headerTicking = false;
  });
};
window.addEventListener('scroll', onScrollHeader, { passive: true });
onScrollHeader();

/* ===== 5. Resize ===== */
let resizeTimer;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => {
    if (window.innerWidth > 1100) closeMobileNav();
  }, 150);
});

/* ===== 6. 3D TILT-эффект на карточках ===== */
(function initTilt() {
  if (prefersReducedMotion) return;
  if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;

  const tiltEls = document.querySelectorAll('[data-tilt]');
  const MAX = 8; // градусов

  tiltEls.forEach(el => {
    let raf = null;

    const onMove = (e) => {
      const rect = el.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;

      const rotX = (-y * MAX).toFixed(2);
      const rotY = (x * MAX).toFixed(2);

      if (raf) cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        el.style.transform = `perspective(900px) rotateX(${rotX}deg) rotateY(${rotY}deg) scale(1.02)`;
      });
    };

    const onLeave = () => {
      if (raf) cancelAnimationFrame(raf);
      el.style.transform = 'perspective(900px) rotateX(0deg) rotateY(0deg) scale(1)';
    };

    el.addEventListener('mousemove', onMove);
    el.addEventListener('mouseleave', onLeave);
  });
})();

/* ===== 7. МЕДИА-ГАЛЕРЕЯ ===== */
(function initMediaGallery() {
  const grid = document.getElementById('mediaGrid');
  const moreBtn = document.getElementById('mediaMore');
  const moreLabel = moreBtn ? moreBtn.querySelector('.media__more-label') : null;
  const filterBtns = document.querySelectorAll('.media__filter-btn');

  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll('.media-card'));
  const INITIAL_VISIBLE = 4; // 2 видео + 2 фото
  let expanded = false;
  let currentFilter = 'all';

  /* ——— 7.1 Автовоспроизведение видео в сетке ——— */
  // Пытаемся запустить видео, когда они появляются в вьюпорте.
  // На мобильных/при saveData автоплей может быть заблокирован — тогда
  // просто останется первый кадр (muted autoplay обычно работает).
  const videoEls = Array.from(grid.querySelectorAll('video'));

  function tryPlayVideo(video) {
    video.muted = true;
    video.setAttribute('playsinline', '');
    const p = video.play();
    if (p && typeof p.catch === 'function') p.catch(() => {});
  }

  if ('IntersectionObserver' in window && !prefersReducedMotion) {
    const vidIo = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        const v = entry.target;
        if (entry.isIntersecting) {
          tryPlayVideo(v);
        } else {
          // Пауза вне вьюпорта — экономия CPU/батареи
          try { v.pause(); } catch (e) {}
        }
      });
    }, { threshold: 0.25 });

    videoEls.forEach(v => vidIo.observe(v));
  } else {
    // Fallback — просто запускаем все
    videoEls.forEach(tryPlayVideo);
  }

  /* ——— 7.2 Логика "Показать ещё" + фильтр ——— */
  function getFilteredCards() {
    return cards.filter(card => currentFilter === 'all' || card.dataset.type === currentFilter);
  }

  function applyVisibility() {
    // Сначала убираем все hidden
    cards.forEach(card => card.classList.remove('is-hidden'));

    const filtered = getFilteredCards();

    if (!expanded) {
      filtered.forEach((card, index) => {
        if (index >= INITIAL_VISIBLE) {
          card.classList.add('is-hidden');
        }
      });
    }

    // Показываем/скрываем кнопку "Показать ещё"
    if (moreBtn) {
      const totalFiltered = filtered.length;
      const needMoreBtn = totalFiltered > INITIAL_VISIBLE;
      moreBtn.parentElement.style.display = needMoreBtn ? '' : 'none';
      if (needMoreBtn) {
        moreBtn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
        if (moreLabel) moreLabel.textContent = expanded ? 'Свернуть' : 'Показать ещё';
      }
    }
  }

  // Инициализация
  applyVisibility();

  // Кнопка "Показать ещё"
  if (moreBtn) {
    moreBtn.addEventListener('click', () => {
      expanded = !expanded;
      applyVisibility();

      // Анимация появления новых карточек
      if (expanded) {
        const filtered = getFilteredCards();
        filtered.slice(INITIAL_VISIBLE).forEach((card, i) => {
          card.classList.remove('is-revealing');
          // reflow
          void card.offsetWidth;
          card.style.animationDelay = (i * 40) + 'ms';
          card.classList.add('is-revealing');
        });
      } else {
        // При сворачивании — прокрутка к секции, чтобы не потерять контекст
        const mediaSection = document.getElementById('media');
        if (mediaSection) {
          const headerOffset = header ? header.offsetHeight : 80;
          const top = mediaSection.getBoundingClientRect().top + window.pageYOffset - headerOffset;
          window.scrollTo({ top, behavior: 'smooth' });
        }
      }
    });
  }

  // Фильтр
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      currentFilter = btn.dataset.filter;
      // При смене фильтра сбрасываем раскрытие
      expanded = false;
      applyVisibility();
    });
  });
})();


/* =========================================
   ПОДГРУЗКА АДРЕСА И ПРАЙСА ИЗ БД
   ========================================= */
document.addEventListener('DOMContentLoaded', async () => {
    try {
        // 1. Подгружаем адрес
        const settingsRes = await fetch('/api/settings');
        if (settingsRes.ok) {
            const settings = await settingsRes.json();
            if (settings.address) {
                // Ищем все элементы, где нужен адрес, и меняем текст
                document.querySelectorAll('.dynamic-address').forEach(el => {
                    el.textContent = settings.address;
                });
            }
        }

        // 2. Подгружаем прайс (если ты добавишь секцию на сайте)
        const servicesRes = await fetch('/api/services');
        if (servicesRes.ok) {
            const services = await servicesRes.json();
            const priceContainer = document.getElementById('dynamic-price-list');
            
            if (priceContainer && services.length > 0) {
                priceContainer.innerHTML = services.map(srv => `
                    <div class="price-item">
                        <div class="price-item__title">${srv.title}</div>
                        <div class="price-item__price">${srv.price}</div>
                        <div class="price-item__desc">${srv.description || ''}</div>
                    </div>
                `).join('');
            }
        }
    } catch (err) {
        console.error('Ошибка загрузки данных:', err);
    }
});



async function runParser() {
  const query = document.getElementById('parseQuery').value;
  const region = document.getElementById('parseRegion').value;
  const pages = parseInt(document.getElementById('parsePages').value);
  const status = document.getElementById('parseStatus');
  if (!query) return showToast('Введите запрос', true);
  status.textContent = 'Парсинг... это может занять 10-30 секунд';
  try {
    const res = await fetch(`${API}/admin/parse`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${getToken()}` },
      body: JSON.stringify({ query, region, max_pages: pages })
    });
    const data = await res.json();
    status.textContent = `Найдено: ${data.found}, сохранено: ${data.saved}`;
    loadParsed();
  } catch { status.textContent = 'Ошибка парсинга'; }
}

async function loadParsed() {
  const list = document.getElementById('parsedList');
  list.innerHTML = '<div class="empty">Загрузка...</div>';
  const res = await fetch(`${API}/admin/parsed`, { headers: { Authorization: `Bearer ${getToken()}` } });
  const items = await res.json();
  if (!items.length) return list.innerHTML = '<div class="empty">Нет данных</div>';
  list.innerHTML = items.map(item => `
    <div class="card">
      <div style="font-weight:600;margin-bottom:4px;">${item.title}</div>
      <div style="font-size:14px;color:var(--muted)">Цена: ${item.price || '—'}</div>
      <div style="font-size:14px;color:var(--muted)">${item.location || ''}</div>
      <a href="${item.url}" target="_blank" style="font-size:12px;color:var(--accent);">Открыть</a>
    </div>
  `).join('');
}

async function clearParsed() {
  if (!confirm('Удалить все спарсенные данные?')) return;
  await fetch(`${API}/admin/parsed`, { method: 'DELETE', headers: { Authorization: `Bearer ${getToken()}` } });
  loadParsed();
}