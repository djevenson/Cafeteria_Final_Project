const $ = s => document.querySelector(s), app = $('#app');
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const money = v => esc(v) + (CONFIG.DEVISE ? ' ' + esc(CONFIG.DEVISE) : '');
const date = v => esc(new Date(v).toLocaleString('fr-FR'));
let token = sessionStorage.getItem('token'), me = null, timer;
const P = { u:'/users/users', c:'/categories/categories', p:'/products/products', k:'/carts/cart', o:'/orders/orders', t:'/transactions/transactions', f:'/company-finance/company-finance' };
const ST = { PENDING:'En attente', CONFIRMED:'Confirmée', PREPARING:'En préparation', READY:'Prête', COMPLETED:'Terminée', CANCELLED:'Annulée' };

function say(text, err) { const m = $('#msg'); m.textContent = text; m.className = err ? 'err' : ''; m.style.display = 'block'; clearTimeout(timer); timer = setTimeout(() => m.style.display = 'none', 5000); }
function logout() { token = me = null; sessionStorage.removeItem('token'); }
async function api(path, method = 'GET', body) {
  const headers = {}, form = body instanceof FormData;
  if (token) headers.Authorization = 'Bearer ' + token;
  if (body && !form) headers['Content-Type'] = 'application/json';
  let r;
  try { r = await fetch(CONFIG.URL + path, { method, headers, body: form ? body : body && JSON.stringify(body) }); }
  catch { throw Error('Serveur inaccessible.'); }
  const data = r.status === 204 ? null : await r.json().catch(() => null);
  if (r.ok) return data;
  if (r.status === 401 && token) { logout(); location.hash = '#/login'; }
  const d = data?.detail;
  throw Error(Array.isArray(d) ? d.map(e => `${e.loc.at(-1)} : ${e.msg}`).join(' | ') : d || (r.status === 403 ? 'Accès interdit.' : 'Erreur ' + r.status));
}
// Exécute une action sans double clic, puis recharge la page
async function run(el, fn, ok = 'Enregistré.') {
  el.disabled = true;
  try { await fn(); say(ok); await render(); } catch (e) { say(e.message, true); el.disabled = false; }
}
const on = (sel, fn, ok) => app.querySelectorAll(sel).forEach(b => b.onclick = () => run(b, () => fn(b.dataset.id, b), ok));
const submit = (sel, fn, ok) => app.querySelectorAll(sel).forEach(f => f.onsubmit = e => { e.preventDefault(); run(f.querySelector('button'), () => fn(Object.fromEntries(new FormData(f)), f), ok); });
const sure = () => { if (!confirm('Confirmer cette action ?')) throw Error('Action annulée.'); };
const btn = (cls, id, text) => `<button class="${cls}" data-id="${esc(id)}">${text}</button>`;
const input = (name, label, type = 'text', value = '', extra = 'required') => `<label>${label}<input name="${name}" type="${type}" value="${esc(value)}" ${extra}></label>`;
const amount = () => input('amount', 'Montant', 'text', '', 'required inputmode="decimal" pattern="\\d+(\\.\\d{1,2})?"');
const table = (head, rows) => rows.length ? `<div class="scroll"><table><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</table></div>` : '<p>Aucun élément.</p>';
const img = p => { const u = p.image_url; if (!u) return ''; const src = /^(https?:|data:)/.test(u) ? u : CONFIG.URL + '/' + u.replace(/\\/g, '/').replace(/^\//, ''); return `<img src="${esc(src)}" alt="${esc(p.product_name)}">`; };
const pager = (skip, total) => `<div class="row">${skip > 0 ? `<a href="#/${route()[0]}/${route()[1] || 0}/${Math.max(0, skip - 20)}">Précédent</a>` : ''}${skip + 20 < total ? `<a href="#/${route()[0]}/${route()[1] || 0}/${skip + 20}">Suivant</a>` : ''}</div>`;
const route = () => location.hash.slice(2).split('/');

const pages = {
  async '' () {
    const [ps, cs] = await Promise.all([api(P.p + '/'), api(P.c + '/')]);
    return [`<h1>Menu</h1><div class="row"><input id="q" placeholder="Rechercher" aria-label="Rechercher"><select id="cat" aria-label="Catégorie"><option value="">Toutes les catégories</option>${cs.map(c => `<option value="${c.category_id}">${esc(c.category_name)}</option>`).join('')}</select></div><div class="grid" id="list"></div>`, () => {
      const draw = () => {
        const q = $('#q').value.toLowerCase(), cat = $('#cat').value;
        $('#list').innerHTML = ps.filter(p => p.product_name.toLowerCase().includes(q) && (!cat || p.category_id == cat)).map(p => `<div class="card">${img(p)}<h3>${esc(p.product_name)}</h3><p>${esc(p.description)}</p><p><b>${money(p.price)}</b></p>${!p.is_available || p.quantity < 1 ? '<p>Indisponible</p>' : me?.account_type === 'ADMIN' ? `<p>Stock : ${p.quantity}</p>` : `<div class="row"><input type="number" min="1" max="${p.quantity}" value="1" style="width:70px" aria-label="Quantité">${btn('add', p.product_id, 'Ajouter')}</div>`}</div>`).join('') || '<p>Aucun produit.</p>';
        on('.add', async (id, b) => { if (!me) { location.hash = '#/login'; throw Error('Connectez-vous pour commander.'); } await api(P.k + '/items', 'POST', { product_id: +id, quantity: +b.previousElementSibling.value }); }, 'Ajouté au panier.');
      };
      $('#q').oninput = $('#cat').onchange = draw; draw();
    }];
  },
  async login () {
    return [`<h1>Connexion</h1><form class="box" id="in">${input('username', 'Nom d’utilisateur')}${input('password', 'Mot de passe', 'password')}<button>Se connecter</button></form><h2>Créer un compte</h2><form class="box" id="up">${input('first_name', 'Prénom')}${input('last_name', 'Nom')}${input('username', 'Nom d’utilisateur', 'text', '', 'required minlength="3" maxlength="50"')}${input('password', 'Mot de passe (8 caractères minimum)', 'password', '', 'required minlength="8" maxlength="72"')}<button>Créer le compte</button></form>`, () => {
      submit('#in', async d => { token = (await api('/auth/login', 'POST', d)).access_token; sessionStorage.setItem('token', token); me = await api('/auth/me'); location.hash = '#/'; }, 'Connecté.');
      submit('#up', d => api('/auth/register', 'POST', d), 'Compte créé. Vous pouvez vous connecter.');
    }];
  },
  async panier () {
    const c = await api(P.k + '/active'), base = `${P.k}/${c.cart_id}/items`, bad = c.unavailable_items || [], items = c.items || [];
    return [`<h1>Panier</h1>${bad.map(i => `<p>Article indisponible (produit ${i.product_id}) : ${esc(i.reason)} ${btn('del', i.cart_item_id, 'Retirer')}</p>`).join('')}${table(['Produit', 'Prix', 'Quantité', 'Sous-total', ''], items.map(i => [esc(i.product_name), money(i.unit_price), `<input type="number" min="1" value="${i.quantity}" style="width:70px" aria-label="Quantité">${btn('qty', i.cart_item_id, 'Modifier')}`, money(i.subtotal), btn('del', i.cart_item_id, 'Retirer')]))}<h2>Total : ${money(c.total)}</h2><p>Solde : ${money(me.balance)}</p><div class="row"><button id="order" ${!items.length || bad.length ? 'disabled' : ''}>Passer la commande</button><button id="empty">Vider le panier</button></div>`, () => {
      on('.del', id => api(`${base}/${id}`, 'DELETE'));
      on('.qty', (id, b) => api(`${base}/${id}`, 'PUT', { quantity: +b.previousElementSibling.value }));
      on('#empty', () => { sure(); return api(base, 'DELETE'); });
      on('#order', async () => { sure(); await api(P.o + '/', 'POST', { cart_id: c.cart_id }); location.hash = '#/commandes'; }, 'Commande passée.');
    }];
  },
  async commandes () {
    const skip = +route()[2] || 0, d = await api(`${P.o}/?skip=${skip}&limit=20`), admin = me.account_type === 'ADMIN';
    const next = { PENDING:'CONFIRMED', CONFIRMED:'PREPARING', PREPARING:'READY', READY:'COMPLETED' };
    return [`<h1>Commandes</h1>${table(['N°', 'Date', 'Articles', 'Total', 'Statut', ''], d.orders.map(o => [o.order_id + (admin ? ` (client ${o.user_id})` : ''), date(o.created_at), o.items.map(i => `${i.quantity} × ${esc(i.product_name)}`).join('<br>'), money(o.total), ST[o.status], (admin && next[o.status] ? `<button class="st" data-id="${o.order_id}" data-s="${next[o.status]}">Passer à : ${ST[next[o.status]]}</button> ` : '') + (o.status === 'PENDING' || (admin && o.status === 'CONFIRMED') ? btn('cancel', o.order_id, 'Annuler') : '')]))}${pager(skip, d.total_orders)}`, () => {
      on('.st', (id, b) => api(`${P.o}/${id}/status`, 'PATCH', { status: b.dataset.s }));
      on('.cancel', id => { sure(); return api(`${P.o}/${id}/cancel`, 'PATCH'); }, 'Commande annulée.');
    }];
  },
  async transactions () {
    const uid = +route()[1] || 0, skip = +route()[2] || 0, admin = me.account_type === 'ADMIN';
    const path = !admin ? '/my-transactions' : uid ? '/user/' + uid : '/';
    const d = await api(`${P.t}${path}?skip=${skip}&limit=20`);
    return [`<h1>Transactions${uid ? ' du client ' + uid : ''}</h1>${admin ? '' : `<h2>Solde : ${money(me.balance)}</h2>`}${table(['Date', 'Client', 'Type', 'Montant', 'Avant', 'Après', 'Statut', 'Référence'], d.transactions.map(t => [date(t.created_at), t.user_id, esc(t.transaction_type), money(t.amount), money(t.balance_before), money(t.balance_after), esc(t.status), esc(t.reference)]))}${pager(skip, d.total_transactions)}`];
  },
  async profil () {
    return [`<h1>${esc(me.first_name)} ${esc(me.last_name)}</h1><p>Utilisateur : ${esc(me.username)}<br>Rôle : ${esc(me.account_type)}<br>Solde : ${money(me.balance)}</p><button id="out">Se déconnecter</button>`, () => { $('#out').onclick = () => { logout(); location.hash = '#/login'; }; }];
  },
  async clients () {
    const d = await api(P.u + '/');
    return [`<h1>Clients (${d.total_users})</h1>${table(['ID', 'Nom', 'Utilisateur', 'État', 'Recharge', ''], d.users.map(u => [u.user_id, esc(u.first_name + ' ' + u.last_name), esc(u.username), u.is_active ? 'Actif' : 'Désactivé', `<form class="row pay" data-id="${u.user_id}">${amount()}<button>Recharger</button></form>`, `<button class="act" data-id="${u.user_id}" data-a="${u.is_active ? 'deactivate' : 'activate'}">${u.is_active ? 'Désactiver' : 'Activer'}</button> <a href="#/transactions/${u.user_id}">Historique</a>`]))}`, () => {
      on('.act', (id, b) => { sure(); return api(`${P.u}/${id}/${b.dataset.a}`, 'PATCH'); });
      submit('.pay', (v, f) => { sure(); return api(P.t + '/recharge', 'POST', { user_id: +f.dataset.id, amount: v.amount }); }, 'Portefeuille rechargé.');
    }];
  },
  async categories () {
    const cs = await api(P.c + '/'), e = cs.find(c => c.category_id == route()[1]);
    return [`<h1>Catégories</h1><form class="box" id="f">${input('category_name', 'Nom', 'text', e?.category_name)}${input('description', 'Description', 'text', e?.description, '')}<button>${e ? 'Modifier' : 'Créer'}</button></form>${table(['Nom', 'Description', ''], cs.map(c => [esc(c.category_name), esc(c.description), `<a href="#/categories/${c.category_id}">Modifier</a> ${btn('del', c.category_id, 'Supprimer')}`]))}`, () => {
      submit('#f', async d => { await api(P.c + '/' + (e ? e.category_id : ''), e ? 'PUT' : 'POST', d); location.hash = '#/categories'; });
      on('.del', id => { sure(); return api(`${P.c}/${id}`, 'DELETE'); }, 'Supprimé.');
    }];
  },
  async produits () {
    const [ps, cs] = await Promise.all([api(P.p + '/'), api(P.c + '/')]), e = ps.find(p => p.product_id == route()[1]);
    return [`<h1>Produits</h1><form class="box" id="f">${input('product_name', 'Nom', 'text', e?.product_name)}<label>Catégorie<select name="category_id" required>${cs.map(c => `<option value="${c.category_id}" ${e?.category_id === c.category_id ? 'selected' : ''}>${esc(c.category_name)}</option>`).join('')}</select></label>${input('description', 'Description', 'text', e?.description, '')}${input('price', 'Prix', 'number', e?.price, 'required min="0" step="0.01"')}${input('quantity', 'Stock', 'number', e?.quantity ?? 0, 'required min="0"')}<label>Disponible<select name="is_available"><option value="true">Oui</option><option value="false" ${e && !e.is_available ? 'selected' : ''}>Non</option></select></label>${input('file', e ? 'Nouvelle image (facultative)' : 'Image', 'file', '', e ? 'accept="image/*"' : 'accept="image/*" required')}<button>${e ? 'Modifier' : 'Créer'}</button></form>${table(['Nom', 'Prix', 'Stock', ''], ps.map(p => [esc(p.product_name), money(p.price), p.quantity, `<a href="#/produits/${p.product_id}">Modifier</a> ${btn('del', p.product_id, 'Supprimer')}`]))}`, () => {
      submit('#f', async (d, f) => {
        if (!e) await api(P.p + '/', 'POST', new FormData(f));
        else {
          const { file, ...rest } = d;
          await api(`${P.p}/${e.product_id}`, 'PUT', { ...rest, category_id: +d.category_id, quantity: +d.quantity, is_available: d.is_available === 'true', image_url: e.image_url });
          if (file.size) { const fd = new FormData(); fd.append('file', file); await api(`${P.p}/${e.product_id}/image`, 'POST', fd); }
        }
        location.hash = '#/produits';
      });
      on('.del', id => { sure(); return api(`${P.p}/${id}`, 'DELETE'); }, 'Supprimé.');
    }];
  },
  async finances () {
    const skip = +route()[2] || 0;
    const [b, d] = await Promise.all([api(P.f + '/balance'), api(`${P.f}/transactions?skip=${skip}&limit=20`)]);
    return [`<h1>Solde entreprise : ${money(b.balance)}</h1><form class="box" id="f">${amount()}${input('description', 'Motif', 'text', '', 'required maxlength="255"')}<button>Retirer</button></form>${table(['Date', 'Type', 'Montant', 'Avant', 'Après', 'Motif', 'Référence'], d.transactions.map(t => [date(t.created_at), esc(t.transaction_type), money(t.amount), money(t.balance_before), money(t.balance_after), esc(t.description), esc(t.reference)]))}${pager(skip, d.total_transactions)}`, () => submit('#f', v => { sure(); return api(P.f + '/cash-out', 'POST', v); }, 'Retrait enregistré.')];
  }
};

let seq = 0;
async function render() {
  const n = ++seq, name = route()[0] || '';
  try {
    me = token ? await api('/auth/me') : null;
  } catch (e) { say(e.message, true); }
  const admin = me?.account_type === 'ADMIN';
  const links = !me ? [['', 'Menu'], ['login', 'Connexion']] : admin ? [['', 'Menu'], ['commandes', 'Commandes'], ['clients', 'Clients'], ['categories', 'Catégories'], ['produits', 'Produits'], ['transactions', 'Transactions'], ['finances', 'Finances'], ['profil', 'Profil']] : [['', 'Menu'], ['panier', 'Panier'], ['commandes', 'Mes commandes'], ['transactions', 'Portefeuille'], ['profil', 'Profil']];
  $('#nav').innerHTML = links.map(([h, t]) => `<a href="#/${h}" class="${h === name ? 'on' : ''}">${t}</a>`).join('');
  const allowed = links.some(l => l[0] === name);
  try {
    const [html, bind] = await pages[allowed ? name : me ? '' : name ? 'login' : '']();
    if (n !== seq) return;
    app.innerHTML = html; bind?.();
  } catch (e) { if (n === seq) app.innerHTML = `<p>${esc(e.message)}</p>`; }
}
addEventListener('hashchange', render); render();
