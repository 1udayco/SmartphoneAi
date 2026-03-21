// server/index.js
require('dotenv').config();
const express  = require('express');
const cors     = require('cors');
const path     = require('path');
const fs       = require('fs');

const app  = express();
const PORT = process.env.PORT || 5001;

/* ─────────────────────────────────────────
   Middleware
───────────────────────────────────────── */
app.use(cors({
  origin: [
    'http://localhost:3000',
    process.env.CLIENT_URL || 'http://localhost:3000',
    /\.vercel\.app$/,
  ],
  credentials: true,
}));
app.use(express.json());

/* ─────────────────────────────────────────
   Load JSON datasets (served as API)
───────────────────────────────────────── */
const dataDir   = path.join(__dirname, '..', 'client', 'src', 'data');

const loadJSON = (file) => {
  try {
    return JSON.parse(fs.readFileSync(path.join(dataDir, file), 'utf8'));
  } catch { return []; }
};

let phones      = loadJSON('phones.json');
let laptops     = loadJSON('laptops.json');
let usedPhones  = loadJSON('used_phones.json');
let usedLaptops = loadJSON('used_laptops.json');

/* ─────────────────────────────────────────
   Health check
───────────────────────────────────────── */
app.get('/api', (_req, res) => {
  res.json({
    status : 'ok',
    version: '1.0.0',
    message: 'ReMarket API is running 🚀',
    datasets: {
      phones     : phones.length,
      laptops    : laptops.length,
      usedPhones : usedPhones.length,
      usedLaptops: usedLaptops.length,
    },
  });
});

/* ─────────────────────────────────────────
   Helper: filter + sort + paginate
───────────────────────────────────────── */
function applyFilters(data, query, priceKey = 'price_inr') {
  let result = [...data];

  // text search
  if (query.q) {
    const q = query.q.toLowerCase();
    result = result.filter((item) =>
      Object.values(item).some((v) => String(v).toLowerCase().includes(q))
    );
  }

  // brand
  if (query.brand) result = result.filter((i) => i.brand === query.brand);

  // ram
  if (query.ram) result = result.filter((i) => i.ram === query.ram);

  // storage
  if (query.storage) result = result.filter((i) => i.storage === query.storage);

  // condition (used)
  if (query.condition) result = result.filter((i) => i.condition === query.condition);

  // city (used)
  if (query.city) result = result.filter((i) => i.seller_city === query.city);

  // price range
  if (query.minPrice) result = result.filter((i) => (i[priceKey] || 0) >= Number(query.minPrice));
  if (query.maxPrice) result = result.filter((i) => (i[priceKey] || 0) <= Number(query.maxPrice));

  // battery health (used)
  if (query.minBattery) result = result.filter((i) => (i.battery_health_percent || 0) >= Number(query.minBattery));

  // sort
  if (query.sort === 'price-asc')  result.sort((a, b) => (a[priceKey] || 0) - (b[priceKey] || 0));
  if (query.sort === 'price-desc') result.sort((a, b) => (b[priceKey] || 0) - (a[priceKey] || 0));
  if (query.sort === 'newest')     result.sort((a, b) => b.release_year - a.release_year);
  if (query.sort === 'trust-desc') result.sort((a, b) => (b.trust_score || 0) - (a.trust_score || 0));

  // pagination
  const page    = Math.max(1, parseInt(query.page)  || 1);
  const perPage = Math.min(100, parseInt(query.limit) || 20);
  const total   = result.length;
  const data_page = result.slice((page - 1) * perPage, page * perPage);

  return { data: data_page, total, page, perPage, totalPages: Math.ceil(total / perPage) };
}

/* ─────────────────────────────────────────
   NEW PHONES
───────────────────────────────────────── */
app.get('/api/phones', (req, res) => {
  const result = applyFilters(
    phones.map((p) => ({ ...p, category: 'phone', type: 'new' })),
    req.query
  );
  res.json(result);
});

app.get('/api/phones/:id', (req, res) => {
  const phone = phones.find((p) => String(p.id) === req.params.id);
  if (!phone) return res.status(404).json({ error: 'Phone not found' });
  res.json({ ...phone, category: 'phone', type: 'new' });
});

/* ─────────────────────────────────────────
   NEW LAPTOPS
───────────────────────────────────────── */
app.get('/api/laptops', (req, res) => {
  const result = applyFilters(
    laptops.map((l) => ({ ...l, category: 'laptop', type: 'new' })),
    req.query
  );
  res.json(result);
});

app.get('/api/laptops/:id', (req, res) => {
  const laptop = laptops.find((l) => String(l.id) === req.params.id);
  if (!laptop) return res.status(404).json({ error: 'Laptop not found' });
  res.json({ ...laptop, category: 'laptop', type: 'new' });
});

/* ─────────────────────────────────────────
   USED PHONES
───────────────────────────────────────── */
app.get('/api/used/phones', (req, res) => {
  const result = applyFilters(
    usedPhones.map((p) => ({ ...p, category: 'phone', type: 'used' })),
    req.query,
    'expected_resale_price_inr'
  );
  res.json(result);
});

app.get('/api/used/phones/:id', (req, res) => {
  const phone = usedPhones.find((p) => String(p.id) === req.params.id);
  if (!phone) return res.status(404).json({ error: 'Used phone not found' });
  res.json({ ...phone, category: 'phone', type: 'used' });
});

/* ─────────────────────────────────────────
   USED LAPTOPS
───────────────────────────────────────── */
app.get('/api/used/laptops', (req, res) => {
  const result = applyFilters(
    usedLaptops.map((l) => ({ ...l, category: 'laptop', type: 'used' })),
    req.query,
    'expected_resale_price_inr'
  );
  res.json(result);
});

app.get('/api/used/laptops/:id', (req, res) => {
  const laptop = usedLaptops.find((l) => String(l.id) === req.params.id);
  if (!laptop) return res.status(404).json({ error: 'Used laptop not found' });
  res.json({ ...laptop, category: 'laptop', type: 'used' });
});

/* ─────────────────────────────────────────
   RECOMMENDATIONS  (same brand, similar price)
───────────────────────────────────────── */
app.get('/api/recommend/:category/:id', (req, res) => {
  const { category, id } = req.params;
  const dataset = category === 'phone' ? phones : laptops;
  const item    = dataset.find((d) => String(d.id) === id);
  if (!item) return res.status(404).json({ error: 'Item not found' });

  const priceKey = 'price_inr';
  const recs = dataset
    .filter((d) => d.id !== item.id && (
      d.brand === item.brand ||
      Math.abs((d[priceKey] || 0) - (item[priceKey] || 0)) / (item[priceKey] || 1) < 0.3
    ))
    .sort(() => Math.random() - 0.5)
    .slice(0, 8)
    .map((d) => ({ ...d, category, type: 'new' }));

  res.json({ recommendations: recs });
});

/* ─────────────────────────────────────────
   SEARCH (across all datasets)
───────────────────────────────────────── */
app.get('/api/search', (req, res) => {
  const q = (req.query.q || '').toLowerCase().trim();
  if (!q) return res.json({ results: [] });

  const match = (item) => `${item.brand} ${item.model}`.toLowerCase().includes(q);

  const results = [
    ...phones.filter(match).slice(0, 5).map((p) => ({ ...p, category: 'phone', type: 'new' })),
    ...laptops.filter(match).slice(0, 5).map((l) => ({ ...l, category: 'laptop', type: 'new' })),
    ...usedPhones.filter(match).slice(0, 3).map((p) => ({ ...p, category: 'phone', type: 'used' })),
    ...usedLaptops.filter(match).slice(0, 3).map((l) => ({ ...l, category: 'laptop', type: 'used' })),
  ];

  res.json({ results, total: results.length });
});

/* ─────────────────────────────────────────
   STATS  (for homepage)
───────────────────────────────────────── */
app.get('/api/stats', (_req, res) => {
  res.json({
    total_new_phones    : phones.length,
    total_new_laptops   : laptops.length,
    total_used_phones   : usedPhones.length,
    total_used_laptops  : usedLaptops.length,
    total_listings      : phones.length + laptops.length + usedPhones.length + usedLaptops.length,
    phone_brands        : [...new Set(phones.map((p) => p.brand))],
    laptop_brands       : [...new Set(laptops.map((l) => l.brand))],
    used_phone_brands   : [...new Set(usedPhones.map((p) => p.brand))],
    avg_used_phone_price: Math.round(usedPhones.reduce((s, p) => s + p.expected_resale_price_inr, 0) / usedPhones.length),
    avg_used_laptop_price: Math.round(usedLaptops.reduce((s, l) => s + l.expected_resale_price_inr, 0) / usedLaptops.length),
    ml_accuracy         : { phone: '99.97%', laptop: '99.96%' },
  });
});

/* ─────────────────────────────────────────
   ML PROXY  (forwards to Flask if available)
   Falls back to formula if Flask is offline
───────────────────────────────────────── */
const ML_URL = process.env.ML_API_URL || 'http://localhost:5002';

// Formula fallbacks used when Flask ML API is offline
function phoneFormula(d) {
  const condMap  = { 'Like New': 4, 'Good': 3, 'Average': 2, 'Refurbished': 1 };
  const base     = Number(d.original_price_inr);
  const ageFact  = Math.max(0.2, 1 - Number(d.age_years) * 0.12);
  const condFact = (condMap[d.condition] || 2) / 4;
  const battFact = Number(d.battery_health_percent) / 100;
  const accFact  = 1 + (d.has_charger ? 0.03 : 0) + (d.has_box ? 0.04 : 0) + (d.has_bill ? 0.02 : 0);
  const repDisc  = d.repair_history ? 0.85 : 1;
  const price    = Math.round(base * ageFact * condFact * battFact * accFact * repDisc);
  return { predicted_price: price, range_low: Math.round(price * 0.9), range_high: Math.round(price * 1.1), confidence: condFact > 0.75 ? 'High' : 'Medium', source: 'formula' };
}

function laptopFormula(d) {
  const condMap  = { 'Like New': 4, 'Good': 3, 'Average': 2, 'Refurbished': 1 };
  const base     = Number(d.original_price_inr);
  const ageFact  = Math.max(0.2, 1 - Number(d.age_years) * 0.10);
  const condFact = (condMap[d.condition] || 2) / 4;
  const battFact = Number(d.battery_health_percent) / 100;
  const accFact  = 1 + (d.has_charger ? 0.04 : 0) + (d.has_box ? 0.03 : 0);
  const repDisc  = d.repair_history ? 0.85 : 1;
  const price    = Math.round(base * ageFact * condFact * battFact * accFact * repDisc);
  return { predicted_price: price, range_low: Math.round(price * 0.9), range_high: Math.round(price * 1.1), confidence: condFact > 0.75 ? 'High' : 'Medium', source: 'formula' };
}

app.post('/api/predict/phone', async (req, res) => {
  try {
    const axios    = require('axios');
    const response = await axios.post(`${ML_URL}/predict/phone`, req.body, { timeout: 5000 });
    res.json(response.data);
  } catch {
    res.json(phoneFormula(req.body));
  }
});

app.post('/api/predict/laptop', async (req, res) => {
  try {
    const axios    = require('axios');
    const response = await axios.post(`${ML_URL}/predict/laptop`, req.body, { timeout: 5000 });
    res.json(response.data);
  } catch {
    res.json(laptopFormula(req.body));
  }
});

/* ─────────────────────────────────────────
   Serve React build in production
───────────────────────────────────────── */
if (process.env.NODE_ENV === 'production') {
  const buildPath = path.join(__dirname, '..', 'client', 'build');
  app.use(express.static(buildPath));
  app.get('*', (_req, res) => res.sendFile(path.join(buildPath, 'index.html')));
}

/* ─────────────────────────────────────────
   Start
───────────────────────────────────────── */
app.listen(PORT, () => {
  console.log(`\n🚀 ReMarket API running on http://localhost:${PORT}`);
  console.log(`   📱 Phones    : ${phones.length.toLocaleString()} records`);
  console.log(`   💻 Laptops   : ${laptops.length.toLocaleString()} records`);
  console.log(`   🔄 Used Ph.  : ${usedPhones.length.toLocaleString()} records`);
  console.log(`   ♻️  Used Lap. : ${usedLaptops.length.toLocaleString()} records`);
  console.log(`   🤖 ML API    : ${ML_URL}\n`);
});

module.exports = app;
