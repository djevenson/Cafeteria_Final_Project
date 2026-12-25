// Le compte connecté est conservé pendant l'utilisation de la page.
let token = "";
let user = null;
// Petit raccourci pour retrouver un élément HTML par son identifiant.
const element = id => document.getElementById(id);
// Les montants reçus de l’API sont déjà exprimés en gourdes.
const money = value => Number(value).toLocaleString("fr-HT", {minimumFractionDigits: 0, maximumFractionDigits: 2}) + " Gdes";
// Affiche un message dans la zone prévue pour les retours.
const notify = text => { element("message").textContent = text; };

// Envoie une demande à FastAPI et renvoie la réponse JSON.
async function api(method, path, data) {
  const headers = {"Content-Type": "application/json"};
  if (token) headers.Authorization = "Bearer " + token;
  const response = await fetch(path, {method, headers, body: data === undefined ? undefined : JSON.stringify(data)});
  const result = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(typeof result?.detail === "string" ? result.detail : "Données invalides.");
  return result;
}

// Exécute une action de l'interface et affiche les erreurs rencontrées.
function action(callback) {
  return async event => {
    if (event) event.preventDefault();
    notify("");
    try { await callback(event); }
    catch (error) { notify(error.message); }
  };
}

// Ajoute une ligne de texte et, si nécessaire, un bouton à une liste.
function addLine(parent, text, label, callback) {
  const row = document.createElement("div");
  row.className = "list-row";
  const content = document.createElement("span");
  content.textContent = text;
  row.append(content);
  if (label) {
    const button = document.createElement("button");
    button.className = "secondary";
    button.textContent = label;
    button.onclick = action(callback);
    row.append(button);
  }
  parent.append(row);
}

// Charge le catalogue et construit les cartes de produits.
async function loadMenu() {
  const products = await api("GET", "/products/");
  const container = element("products");
  container.replaceChildren();
  // Construit une carte pour chaque produit disponible.
  for (const product of products) {
    if (!product.is_available) continue;
    const card = document.createElement("article");
    card.className = "product-card";
    if (product.image_url) {
      const image = document.createElement("img");
      image.src = product.image_url;
      image.alt = product.product_name;
      card.append(image);
    }
    const title = document.createElement("h3");
    title.textContent = product.product_name;
    const description = document.createElement("p");
    description.textContent = product.description || "Produit du menu";
    const price = document.createElement("strong");
    price.className = "price";
    price.textContent = money(product.price);
    const stock = document.createElement("small");
    stock.textContent = "Stock : " + product.quantity;
    card.append(title, description, price, stock);
    if (user && product.quantity > 0) {
      const button = document.createElement("button");
      button.textContent = "Ajouter au panier";
      button.onclick = action(async () => {
        const cart = await api("GET", "/cart");
        const item = cart.items.find(i => i.product_id === product.product_id);
        await api("PUT", "/cart/items/" + product.product_id, {quantity: (item?.quantity || 0) + 1});
        await loadAccount();
        notify("Produit ajouté au panier.");
      });
      card.append(button);
    }
    container.append(card);
  }
  if (!container.children.length) container.textContent = "Aucun produit disponible.";
}

// Actualise le panier, les commandes et les informations du compte.
async function loadAccount() {
  const signed = Boolean(user);
  element("header-account").hidden = !signed;
  if (signed) {
    element("header-name").textContent = user.first_name;
    element("header-balance").textContent = "Solde : " + money(user.balance);
  }
  document.querySelector(".layout").classList.toggle("has-cart", signed);
  element("guest").hidden = signed;
  element("signed-in").hidden = !signed;
  element("cart-panel").hidden = !signed;
  element("orders-guest").hidden = signed;
  element("orders-content").hidden = !signed;
  element("admin-panel").hidden = user?.account_type !== "ADMIN";
  element("reports-panel").hidden = user?.account_type !== "ADMIN";
  if (!signed) return;
  element("welcome").textContent = user.first_name;
  element("account-balance").textContent = "Solde : " + money(user.balance);
  const cart = await api("GET", "/cart");
  element("checkout").disabled = !cart.items.length;
  element("cart").replaceChildren();
  // Affiche chaque ligne du panier avec son montant.
  for (const item of cart.items) {
    addLine(element("cart"), item.name + " × " + item.quantity + " · " + money(item.subtotal), "Retirer", async () => {
      await api("PUT", "/cart/items/" + item.product_id, {quantity: 0});
      await loadAccount();
    });
  }
  element("cart-total").textContent = "Total : " + money(cart.total);
  const orders = await api("GET", "/orders");
  element("order-list").replaceChildren();
  // Affiche les commandes et le prochain état possible.
  for (const order of orders) {
    const next = {PENDING: "CONFIRMED", CONFIRMED: "PREPARING", PREPARING: "READY", READY: "COMPLETED"}[order.status];
    const canUpdate = user.account_type === "ADMIN" && next;
    addLine(element("order-list"), "#" + order.order_id + " · " + order.status + " · " + money(order.total),
      canUpdate ? "Passer à " + next : null, async () => {
        await api("PUT", "/orders/" + order.order_id + "/status", {status: next});
        await loadAccount();
      });
  }
  if (!orders.length) element("order-list").textContent = "Aucune commande.";
  const movements = await api("GET", "/transactions");
  element("transactions").replaceChildren();
  // Présente les mouvements de solde du compte.
  for (const movement of movements) addLine(element("transactions"), movement.type + " · " + money(movement.amount));
  if (user.account_type === "ADMIN") {
    const categories = await api("GET", "/categories/");
    element("category-select").replaceChildren();
    for (const category of categories) {
      const option = document.createElement("option");
      option.value = category.category_id;
      option.textContent = category.category_name;
      element("category-select").append(option);
    }
  }
}

// Recharge le menu et les données du compte affiché.
async function refresh() {
  await loadMenu();
  await loadAccount();
}

// Traite l'envoi du formulaire de connexion.
element("login-form").onsubmit = action(async () => {
  const form = new FormData(element("login-form"));
  const login = await api("POST", "/auth/login", Object.fromEntries(form.entries()));
  token = login.access_token;
  user = await api("GET", "/auth/me");
  element("login-form").reset();
  await refresh();
});
// Crée un compte à partir du formulaire d'inscription.
element("register-form").onsubmit = action(async () => {
  const form = new FormData(element("register-form"));
  await api("POST", "/auth/register", Object.fromEntries(form.entries()));
  element("register-form").reset();
  notify("Compte créé. Vous pouvez vous connecter.");
});
// Ferme la session affichée et remet la page en mode visiteur.
element("logout").onclick = action(async () => {
  token = ""; user = null;
  await refresh();
});
// Recharge les informations quand le bouton Actualiser est utilisé.
element("refresh-menu").onclick = action(refresh);
// Demande au serveur de valider le panier.
element("checkout").onclick = async () => {
  const button = element("checkout");
  const status = element("checkout-status");
  button.disabled = true;
  status.textContent = "Validation en cours…";
  let order;
  try {
    order = await api("POST", "/checkout");
  } catch (error) {
    status.textContent = error.message === "Solde insuffisant"
      ? "Solde insuffisant. Demandez à un administrateur de créditer votre compte."
      : error.message;
    button.disabled = false;
    return;
  }
  status.textContent = "Commande #" + order.order_id + " enregistrée.";
  try {
    user = await api("GET", "/auth/me");
    await refresh();
    location.hash = "orders";
    notify("Commande #" + order.order_id + " enregistrée.");
  } catch (error) {
    status.textContent += " Actualisez la page pour voir le suivi.";
  }
};
// Envoie la nouvelle catégorie au serveur.
element("category-form").onsubmit = action(async () => {
  const form = new FormData(element("category-form"));
  await api("POST", "/categories/", {category_name: form.get("category_name")});
  element("category-form").reset();
  await loadAccount();
  notify("Catégorie ajoutée.");
});
// Envoie les informations du nouveau produit.
element("product-form").onsubmit = action(async () => {
  const form = new FormData(element("product-form"));
  await api("POST", "/products/", {category_id: Number(form.get("category_id")),
    product_name: form.get("product_name"), price: form.get("price"), quantity: Number(form.get("quantity"))});
  element("product-form").reset();
  await loadMenu();
  notify("Produit ajouté.");
});
// Demande l'ajout d'un crédit au compte indiqué.
element("credit-form").onsubmit = action(async () => {
  const form = new FormData(element("credit-form"));
  await api("POST", "/balances/" + form.get("user_id") + "/credit", {amount: form.get("amount")});
  element("credit-form").reset();
  user = await api("GET", "/auth/me");
  await loadAccount();
  notify("Solde crédité.");
});
// Charge puis affiche les synthèses de gestion.
element("reports").onclick = action(async () => {
  const report = await api("GET", "/reports");
  const output = element("report-output");
  output.replaceChildren();
  const heading = document.createElement("h3");
  heading.textContent = "Commandes par jour";
  output.append(heading);
  for (const row of report.daily) addLine(output, row.day + " · " + row.orders + " commandes · " + money(row.total));
  const popular = document.createElement("h3");
  popular.textContent = "Produits populaires";
  output.append(popular);
  for (const row of report.popular) addLine(output, row.name + " · " + row.quantity);
});
// Affiche une seule vue et conserve le compte connecté entre les clics.
function showView() {
  const requested = location.hash.slice(1);
  const current = ["menu", "account", "orders"].includes(requested) ? requested : "menu";
  for (const id of ["menu", "account", "orders"]) {
    element(id).hidden = id !== current;
    const link = document.querySelector(`nav a[href="#${id}"]`);
    if (id === current) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", showView);
showView();
// Charge le menu dès l'ouverture de la page.
action(refresh)();

