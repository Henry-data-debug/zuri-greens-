(function() {
  const CART_KEY = 'zuri_greens_cart_v1';
  const ORDER_KEY = 'zuri_greens_order_v1';
  const ROOT_PREFIX = window.ZURI_ROOT_PREFIX || './';

  function getCart() {
    try { return JSON.parse(localStorage.getItem(CART_KEY) || '[]'); }
    catch (e) { return []; }
  }

  function saveCart(cart) {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
    updateCartBadge();
  }

  function updateCartBadge() {
    const cart = getCart();
    const count = cart.reduce((sum, item) => sum + (item.qty || 1), 0);
    const pill = document.querySelector('.cart-pill');
    if (!pill) return;
    let badge = pill.querySelector('.cart-badge');
    if (count > 0) {
      if (!badge) {
        badge = document.createElement('span');
        badge.className = 'cart-badge';
        pill.appendChild(badge);
      }
      badge.textContent = String(count);
    } else if (badge) {
      badge.remove();
    }
  }

  function showToast(msg) {
    let toast = document.getElementById('zuriToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'zuriToast';
      toast.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:9999;background:#143624;color:#fff;padding:13px 20px;border-radius:999px;font-size:0.9rem;font-weight:600;box-shadow:0 12px 30px rgba(13,36,24,0.3);border:1px solid rgba(230,199,134,0.45);transition:opacity 0.25s,transform 0.25s;opacity:0;transform:translateY(12px);';
      document.body.appendChild(toast);
    }
    toast.textContent = msg;
    requestAnimationFrame(() => {
      toast.style.opacity = '1';
      toast.style.transform = 'translateY(0)';
    });
    clearTimeout(toast._t);
    toast._t = setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(12px)';
    }, 2600);
  }

  window.zuriAddToCart = function(productId, redirectToCart) {
    const products = window.ZURI_PRODUCTS || [];
    const prod = products.find(p => Number(p.id) === Number(productId));
    if (!prod) return;
    const cart = getCart();
    const existing = cart.find(i => Number(i.id) === Number(productId));
    if (existing) {
      existing.qty += 1;
    } else {
      cart.push({ id: prod.id, qty: 1 });
    }
    saveCart(cart);
    if (redirectToCart) {
      window.location.href = ROOT_PREFIX + 'cart.html';
    } else {
      showToast('Added "' + prod.name + '" to cart');
    }
  };

  function bindAddLinks() {
    document.querySelectorAll('a[data-add-to-cart]').forEach(function(link) {
      link.addEventListener('click', function(e) {
        e.preventDefault();
        const id = link.getAttribute('data-add-to-cart');
        const goCart = link.getAttribute('data-go-cart') === '1';
        window.zuriAddToCart(id, goCart);
      });
    });
  }

  function renderCartPage() {
    const mount = document.getElementById('staticCartMount');
    if (!mount) return;
    const products = window.ZURI_PRODUCTS || [];
    const cart = getCart();

    if (!cart.length) {
      mount.innerHTML = '<div class="empty-state"><div class="empty-icon">🌿</div><h2>Your Bouquet Cart is Empty</h2><p>Start building your arrangement from our fibreglass pots, fresh bouquets, and hanging plants.</p><a href="./shop.html" class="btn btn-primary">Explore Shop</a></div>';
      return;
    }

    let rowsHtml = '';
    let total = 0;
    cart.forEach(function(entry) {
      const prod = products.find(p => Number(p.id) === Number(entry.id));
      if (!prod) return;
      const subtotal = prod.price * entry.qty;
      total += subtotal;
      rowsHtml += `
        <tr>
          <td>
            <div class="cart-item-info">
              <img src="./${prod.image}" alt="${prod.name}" class="cart-thumb">
              <a href="./products/${prod.id}.html" class="cart-item-name">${prod.name}</a>
            </div>
          </td>
          <td>KSh ${prod.price.toFixed(2)}</td>
          <td><input type="number" min="1" value="${entry.qty}" data-qty-id="${prod.id}" class="qty-input"></td>
          <td><strong>KSh ${subtotal.toFixed(2)}</strong></td>
          <td><button type="button" class="remove-btn" data-remove-id="${prod.id}" style="border:none;cursor:pointer;" title="Remove">&times;</button></td>
        </tr>`;
    });

    mount.innerHTML = `
      <div class="cart-layout">
        <div class="panel-card">
          <table class="cart-table">
            <thead><tr><th>Product</th><th>Price</th><th>Quantity</th><th>Subtotal</th><th></th></tr></thead>
            <tbody>${rowsHtml}</tbody>
          </table>
          <div class="cart-table-actions">
            <a href="./shop.html" class="btn btn-soft btn-sm">&larr; Continue Shopping</a>
            <button type="button" id="updateStaticCartBtn" class="btn btn-outline-green btn-sm">Update Quantities</button>
          </div>
        </div>
        <aside class="panel-card summary-card">
          <h3>Order Summary</h3>
          <div class="summary-row"><span>Subtotal</span><span>KSh ${total.toFixed(2)}</span></div>
          <div class="summary-row"><span>Custom Ribbon &amp; Gift Card</span><span style="color:var(--green-600);font-weight:600;">Complimentary</span></div>
          <div class="summary-total"><span>Total</span><span>KSh ${total.toFixed(2)}</span></div>
          <a href="./checkout.html" class="btn btn-primary">Proceed to Checkout &rarr;</a>
        </aside>
      </div>`;

    mount.querySelectorAll('[data-remove-id]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        const id = Number(btn.getAttribute('data-remove-id'));
        saveCart(getCart().filter(i => Number(i.id) !== id));
        renderCartPage();
      });
    });

    const updateBtn = document.getElementById('updateStaticCartBtn');
    if (updateBtn) {
      updateBtn.addEventListener('click', function() {
        const next = [];
        mount.querySelectorAll('[data-qty-id]').forEach(function(inp) {
          const id = Number(inp.getAttribute('data-qty-id'));
          const qty = Math.max(1, parseInt(inp.value, 10) || 1);
          next.push({ id: id, qty: qty });
        });
        saveCart(next);
        renderCartPage();
        showToast('Cart updated');
      });
    }
  }

  function renderSearchPage() {
    const mount = document.getElementById('staticSearchMount');
    if (!mount) return;
    const params = new URLSearchParams(window.location.search);
    const q = (params.get('q') || '').trim();
    const input = document.getElementById('staticSearchInput');
    const heading = document.getElementById('staticSearchHeading');
    const sub = document.getElementById('staticSearchSub');
    if (input) input.value = q;
    if (heading) heading.textContent = q ? 'Search Results for "' + q + '"' : 'Search Zuri Greens';

    const products = window.ZURI_PRODUCTS || [];
    const results = q ? products.filter(p => (p.name + ' ' + p.category_display + ' ' + p.description).toLowerCase().includes(q.toLowerCase())) : products;
    if (sub) sub.textContent = results.length ? 'Showing matching products from our catalog.' : 'No matching items found. Try another keyword below.';

    if (!results.length) {
      mount.innerHTML = '<div class="empty-state"><div class="empty-icon">🔍</div><h2>No Products Matched "' + q + '"</h2><p>Try searching for Fibreglass, Rose, Tulip, Fern, Geranium, or Planter.</p><a href="./shop.html" class="btn btn-primary">Explore Full Shop</a></div>';
      return;
    }

    mount.innerHTML = '<div class="product-grid">' + results.map(function(p) {
      return `
        <article class="product-card">
          <a href="./products/${p.id}.html" class="product-media">
            <img src="./${p.image}" alt="${p.name}" loading="lazy">
            <div class="product-badges"><span class="badge badge-seasonal">${p.category_display}</span></div>
          </a>
          <div class="product-body">
            <h3 class="product-title"><a href="./products/${p.id}.html">${p.name}</a></h3>
            <div class="product-footer">
              <span class="product-price">KSh ${p.price_str}</span>
              <a href="./cart.html" data-add-to-cart="${p.id}" class="add-cart-icon-btn" title="Add to Cart" aria-label="Add ${p.name} to Cart">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle>
                  <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path>
                  <line x1="14" y1="9" x2="14" y2="15"></line><line x1="11" y1="12" x2="17" y2="12"></line>
                </svg>
              </a>
            </div>
          </div>
        </article>`;
    }).join('') + '</div>';
    bindAddLinks();
  }

  function bindStaticForms() {
    const contactForm = document.querySelector('form[data-static-contact]');
    if (contactForm) {
      contactForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const name = (contactForm.querySelector('#name') || {}).value || '';
        let alertBox = document.getElementById('staticContactAlert');
        if (!alertBox) {
          alertBox = document.createElement('div');
          alertBox.id = 'staticContactAlert';
          alertBox.className = 'alert-success';
          contactForm.parentNode.insertBefore(alertBox, contactForm);
        }
        alertBox.textContent = '🌿 Thank you' + (name ? ', ' + name : '') + '! Your message has been received by Zuri Greens. You can also reach us directly on 0720 827 034.';
        contactForm.reset();
      });
    }

    const checkoutForm = document.querySelector('form[data-static-checkout]');
    if (checkoutForm) {
      checkoutForm.addEventListener('submit', function(e) {
        e.preventDefault();
        localStorage.setItem(ORDER_KEY, JSON.stringify({
          email: (checkoutForm.querySelector('#email') || {}).value || '',
          phone: (checkoutForm.querySelector('#phone') || {}).value || '',
          address: (checkoutForm.querySelector('#address') || {}).value || ''
        }));
        window.location.href = './customize.html';
      });
    }

    const customizeForm = document.querySelector('form[data-static-customize]');
    if (customizeForm) {
      customizeForm.addEventListener('submit', function(e) {
        e.preventDefault();
        window.location.href = './payment.html';
      });
    }

    const paymentForm = document.querySelector('form[data-static-payment]');
    if (paymentForm) {
      paymentForm.addEventListener('submit', function(e) {
        e.preventDefault();
        saveCart([]);
        window.location.href = './confirm.html';
      });
    }
  }

  document.addEventListener('DOMContentLoaded', function() {
    updateCartBadge();
    bindAddLinks();
    renderCartPage();
    renderSearchPage();
    bindStaticForms();
  });
})();
