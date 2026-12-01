import json
import os
import re
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "flower_shop.settings")
django.setup()

from django.test import Client
from flowers.models import Flower

ROOT = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_DIR = os.path.join(ROOT, "products")
os.makedirs(PRODUCTS_DIR, exist_ok=True)

client = Client(HTTP_HOST="127.0.0.1")

# Export product catalog as JSON for client-side search & cart on GitHub Pages
all_products = []
for f in Flower.objects.all():
    all_products.append({
        "id": f.id,
        "name": f.name,
        "category": f.category,
        "category_display": f.get_category_display(),
        "price": float(f.price),
        "price_str": f"{f.price:.2f}",
        "image": f"media/{f.image.name}",
        "description": f.description,
        "is_bestseller": f.is_bestseller,
    })

with open(os.path.join(ROOT, "products-data.js"), "w", encoding="utf-8") as fp:
    fp.write("window.ZURI_PRODUCTS = " + json.dumps(all_products, indent=2) + ";\n")

# Write client-side static cart, search, contact & checkout helper for GitHub Pages
STATIC_JS = r"""(function() {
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
"""

with open(os.path.join(ROOT, "static-store.js"), "w", encoding="utf-8") as fp:
    fp.write(STATIC_JS)


def rewrite_html(html, prefix="./", is_detail=False):
    # Static & media asset URLs
    html = html.replace('href="/static/', f'href="{prefix}core/static/')
    html = html.replace('src="/static/', f'src="{prefix}core/static/')
    html = html.replace('src="/media/', f'src="{prefix}media/')

    # Replace add-to-cart links with interactive data attributes
    go_cart_attr = ' data-go-cart="1"' if is_detail else ''
    html = re.sub(
        r'href="/orders/add-to-cart/(\d+)/"',
        lambda m: f'href="{prefix}cart.html" data-add-to-cart="{m.group(1)}"{go_cart_attr}',
        html,
    )

    # Product detail links
    html = re.sub(r'href="/flowers/(\d+)/"', rf'href="{prefix}products/\1.html"', html)

    # Main navigation & internal links
    replacements = [
        ('action="/flowers/search/"', f'action="{prefix}search.html"'),
        ('href="/flowers/shop/"', f'href="{prefix}shop.html"'),
        ('href="/flowers/pots/"', f'href="{prefix}pots.html"'),
        ('href="/flowers/bouquets/"', f'href="{prefix}bouquets.html"'),
        ('href="/flowers/plants/"', f'href="{prefix}plants.html"'),
        ('href="/flowers/bestsellers/"', f'href="{prefix}shop.html"'),
        ('href="/flowers/seasonal/"', f'href="{prefix}shop.html"'),
        ('href="/flowers/new/"', f'href="{prefix}shop.html"'),
        ('href="/orders/cart/"', f'href="{prefix}cart.html"'),
        ('href="/orders/checkout/"', f'href="{prefix}checkout.html"'),
        ('href="/about/"', f'href="{prefix}about.html"'),
        ('href="/about/#values"', f'href="{prefix}about.html#values"'),
        ('href="/contact/"', f'href="{prefix}contact.html"'),
        ('href="/contact/#message"', f'href="{prefix}contact.html#message"'),
        ('action="/contact_form/"', f'action="{prefix}contact.html" data-static-contact="1"'),
        ('href="/"', f'href="{prefix}index.html"'),
        ('href="/#collection"', f'href="{prefix}index.html#collection"'),
    ]
    for old, new in replacements:
        html = html.replace(old, new)

    # Inject products-data.js + static-store.js before </body>
    inject = (
        f'<script>window.ZURI_ROOT_PREFIX = "{prefix}";</script>\n'
        f'<script src="{prefix}products-data.js"></script>\n'
        f'<script src="{prefix}static-store.js"></script>\n'
        f'</body>'
    )
    html = html.replace("</body>", inject)
    return html


# 1. Core & Catalog pages
page_map = [
    ("/", "index.html"),
    ("/flowers/shop/", "shop.html"),
    ("/flowers/pots/", "pots.html"),
    ("/flowers/bouquets/", "bouquets.html"),
    ("/flowers/plants/", "plants.html"),
    ("/about/", "about.html"),
    ("/contact/", "contact.html"),
]

for route, filename in page_map:
    resp = client.get(route)
    assert resp.status_code == 200, f"Failed {route}: {resp.status_code}"
    html = rewrite_html(resp.content.decode("utf-8"), prefix="./")
    with open(os.path.join(ROOT, filename), "w", encoding="utf-8") as fp:
        fp.write(html)

# 2. All 36 Product Detail pages under products/<id>.html
for f in Flower.objects.all():
    resp = client.get(f"/flowers/{f.id}/")
    assert resp.status_code == 200, f"Failed product {f.id}"
    html = rewrite_html(resp.content.decode("utf-8"), prefix="../", is_detail=True)
    with open(os.path.join(PRODUCTS_DIR, f"{f.id}.html"), "w", encoding="utf-8") as fp:
        fp.write(html)

# 3. Interactive static Cart page
cart_html = rewrite_html(client.get("/orders/cart/").content.decode("utf-8"), prefix="./")
cart_html = re.sub(
    r'<section class="page-section">.*?</section>',
    '<section class="page-section"><div class="site-container" id="staticCartMount"></div></section>',
    cart_html,
    flags=re.DOTALL,
)
with open(os.path.join(ROOT, "cart.html"), "w", encoding="utf-8") as fp:
    fp.write(cart_html)

# 4. Interactive static Search page
search_html = rewrite_html(client.get("/flowers/search/?q=").content.decode("utf-8"), prefix="./")
search_html = search_html.replace("<h1>Search Results</h1>", '<h1 id="staticSearchHeading">Search Zuri Greens</h1>')
search_html = re.sub(r"<p>No matching stems found.*?</p>", '<p id="staticSearchSub">Browse matching products across our catalog.</p>', search_html)
search_html = search_html.replace('name="q" value=""', 'id="staticSearchInput" name="q" value=""')
search_html = re.sub(
    r'<section class="page-section">.*?</section>',
    '<section class="page-section"><div class="site-container" id="staticSearchMount"></div></section>',
    search_html,
    flags=re.DOTALL,
)
with open(os.path.join(ROOT, "search.html"), "w", encoding="utf-8") as fp:
    fp.write(search_html)

# 5. Interactive static Checkout, Customize, Payment & Confirm pages
from django.template.loader import render_to_string
from orders.forms import CustomizationForm

checkout_raw = render_to_string("orders/checkout.html", {"cart_count": 0})
checkout_html = rewrite_html(checkout_raw, prefix="./").replace('<form method="POST" class="styled-form">', '<form method="POST" class="styled-form" data-static-checkout="1">')
with open(os.path.join(ROOT, "checkout.html"), "w", encoding="utf-8") as fp:
    fp.write(checkout_html)

customize_raw = render_to_string("orders/customize_order.html", {"form": CustomizationForm(), "cart_count": 0})
customize_html = rewrite_html(customize_raw, prefix="./").replace('<form method="post" class="styled-form">', '<form method="post" class="styled-form" data-static-customize="1">')
with open(os.path.join(ROOT, "customize.html"), "w", encoding="utf-8") as fp:
    fp.write(customize_html)

payment_raw = client.get("/orders/payment/").content.decode("utf-8")
payment_html = rewrite_html(payment_raw, prefix="./").replace('<form method="POST" class="styled-form">', '<form method="POST" class="styled-form" data-static-payment="1">')
with open(os.path.join(ROOT, "payment.html"), "w", encoding="utf-8") as fp:
    fp.write(payment_html)

confirm_raw = client.get("/orders/order_confirm/").content.decode("utf-8")
confirm_html = rewrite_html(confirm_raw, prefix="./")
with open(os.path.join(ROOT, "confirm.html"), "w", encoding="utf-8") as fp:
    fp.write(confirm_html)

# 6. .nojekyll so GitHub Pages serves everything fast & cleanly
with open(os.path.join(ROOT, ".nojekyll"), "w", encoding="utf-8") as fp:
    fp.write("")

print("Successfully built static GitHub Pages site:")
print("  Root pages: index.html, shop.html, pots.html, bouquets.html, plants.html, search.html, about.html, contact.html, cart.html, checkout.html, customize.html, payment.html, confirm.html")
print("  Product detail pages:", len(os.listdir(PRODUCTS_DIR)))
