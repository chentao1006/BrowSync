// On-demand screenshots. Keep the current screen visible until the target decodes.
    const slideLoads = new Map();
    const wrapIndex = index => (index + slides.length) % slides.length;
    function loadSlide(index) {
      index = wrapIndex(index);
      const image = slides[index].querySelector('img');
      if (slideLoads.has(index)) return slideLoads.get(index);
      if (!image.getAttribute('src')) {
        image.srcset = image.dataset.srcset;
        image.src = image.dataset.src;
      }
      const ready = image.decode().catch(error => {
        if (image.complete && image.naturalWidth) return;
        // Retain the current screenshot on network failure; allow a retry.
        slideLoads.delete(index);
        if (image.dataset.src) {
          image.removeAttribute('srcset');
          image.removeAttribute('src');
        }
        throw error;
      });
      slideLoads.set(index, ready);
      return ready;
    }

    // The screenshot showcase is intentionally below the features. Defer even
    // the first image until the actual fixed device screen enters the viewport.
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(entries => {
        if (!entries.some(entry => entry.isIntersecting)) return;
        loadSlide(currentSlide).then(() => observer.disconnect()).catch(() => {});
      }, {threshold:0,rootMargin:'0px'});
      observer.observe(carousel);
    } else {
      loadSlide(0).catch(() => {});
    }

    async function goToSlide(index) {
      if (isTransitioning || index === currentSlide) return;
      isTransitioning = true;
      try {
        await loadSlide(index);
        const adjacent = Math.abs(index - currentSlide) === 1;
        currentSlide = index;
        carousel.scrollTo({
          left: slides[0].offsetWidth * currentSlide,
          behavior: adjacent && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'instant'
        });
        updateDots();
        setTimeout(() => isTransitioning = false, adjacent ? 450 : 0);
      } catch {
        isTransitioning = false;
      }
    }

    function nextSlide() { goToSlide(wrapIndex(currentSlide + 1)); }
    function prevSlide() { goToSlide(wrapIndex(currentSlide - 1)); }
    prevBtn.addEventListener('click', prevSlide);
    nextBtn.addEventListener('click', nextSlide);

    // Horizontal swipes are intent-driven: fetch as the finger starts moving,
    // then switch only after decoding. Vertical page scrolling remains native.
    let gesture = null;
    let suppressClick = false;
    carousel.addEventListener('dragstart', event => event.preventDefault());
    carousel.addEventListener('pointerdown', event => {
      if (!event.isPrimary || isTransitioning) return;
      gesture = {id:event.pointerId,x:event.clientX,y:event.clientY,dir:0};
      suppressClick = false;
    });
    carousel.addEventListener('pointermove', event => {
      if (!gesture || gesture.id !== event.pointerId) return;
      const dx = event.clientX - gesture.x, dy = event.clientY - gesture.y;
      if (Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy)) {
        const dir = dx < 0 ? 1 : -1;
        if (gesture.dir !== dir) {
          gesture.dir = dir;
          loadSlide(wrapIndex(currentSlide + dir)).catch(() => {});
        }
      }
    });
    carousel.addEventListener('pointerup', event => {
      if (!gesture || gesture.id !== event.pointerId) return;
      const dx = event.clientX - gesture.x, dy = event.clientY - gesture.y;
      gesture = null;
      if (Math.abs(dx) >= 32 && Math.abs(dx) > Math.abs(dy)) {
        suppressClick = true;
        goToSlide(wrapIndex(currentSlide + (dx < 0 ? 1 : -1)));
        setTimeout(() => suppressClick = false, 500);
      }
    });
    carousel.addEventListener('pointercancel', () => gesture = null);
    carousel.addEventListener('click', event => {
      if (suppressClick) {
        event.preventDefault();
        event.stopImmediatePropagation();
        suppressClick = false;
      }
    }, true);
    let wheelAt = 0;
    carousel.addEventListener('wheel', event => {
      if (Math.abs(event.deltaX) <= Math.abs(event.deltaY) || Math.abs(event.deltaX) < 10) return;
      event.preventDefault();
      if (Date.now() - wheelAt < 500) return;
      wheelAt = Date.now();
      goToSlide(wrapIndex(currentSlide + (event.deltaX > 0 ? 1 : -1)));
    }, {passive:false});
    carousel.addEventListener('keydown', event => {
      if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
        event.preventDefault();
        goToSlide(wrapIndex(currentSlide + (event.key === 'ArrowRight' ? 1 : -1)));
      }
    });
    window.addEventListener('resize', () => {
      carousel.scrollTo({left:slides[0].offsetWidth * currentSlide,behavior:'instant'});
    });
