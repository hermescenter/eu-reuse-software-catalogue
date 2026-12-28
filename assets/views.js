/* EU Reuse Software Catalogue — searchable data views (Explore software, Stakeholders, Health).
   Vanilla JS, no dependencies. Loads one JSON file lazily, builds facet filters, a paged result table and a
   detail panel. State lives in the URL hash (#country=IT&q=…, #sw=<id>, #id=<id>) so every view is linkable. */
(function () {
  'use strict';
  /* Sortable tables (catalogue health): header buttons sort by data-v (number when numeric) or text; aria-sort announces state. */
  Array.prototype.forEach.call(document.querySelectorAll('table.sortable'), function (t) {
    var ths = t.querySelectorAll('thead th');
    Array.prototype.forEach.call(ths, function (th, i) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'lnk'; b.textContent = th.textContent;
      th.textContent = ''; th.appendChild(b);
      b.addEventListener('click', function () {
        var asc = th.getAttribute('aria-sort') !== 'ascending';
        Array.prototype.forEach.call(ths, function (x) { x.removeAttribute('aria-sort'); });
        th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
        var tb = t.tBodies[0], rows = Array.prototype.slice.call(tb.rows);
        var key = function (r) { var c = r.cells[i]; var v = c.getAttribute('data-v'); v = v == null ? c.textContent.trim() : v; var n = parseFloat(String(v).replace(/,/g, '')); return isNaN(n) || /[a-z]/i.test(v) && !/^[-\d.,]+$/.test(v) ? String(v).toLowerCase() : n; };
        rows.sort(function (a, b) { var x = key(a), y = key(b); var r = typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y)); return asc ? r : -r; });
        rows.forEach(function (r) { tb.appendChild(r); });
      });
    });
  });
  var root = document.querySelector('.xp');
  if (!root) return;
  var view = root.dataset.view, src = root.dataset.src;
  var $ = function (s) { return root.querySelector(s); };
  var q = $('.xq'), cnt = $('.xcnt'), ff = $('.xf'), det = $('.xd'), thead = $('.xt thead'), tbody = $('.xt tbody'), more = $('.xmore');
  var PAGE = 50, shown = PAGE, DATA = null, ROWS = [], FILT = [], sel = {};

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function arr(x) { return x == null || x === '' ? [] : Array.isArray(x) ? x : [x]; }
  function link(u, t) {
    if (!u || !/^(https?:\/\/|\.\.\/|#)/.test(String(u))) return esc(t == null ? u : t);
    var ext = /^https?:/.test(u);
    return '<a href="' + esc(u) + '"' + (ext ? ' rel="noopener"' : '') + '>' + esc(t == null ? String(u).replace(/^https?:\/\//, '') : t) + '</a>';
  }
  function pills(a, max) {
    a = arr(a); var h = a.slice(0, max || 6).map(function (x) { return '<span class="pill">' + esc(x) + '</span>'; }).join('');
    return a.length > (max || 6) ? h + '<span class="pill">+' + (a.length - (max || 6)) + '</span>' : h;
  }
  function stat(v, map) { return '<span class="st ' + (map[v] || '') + '">' + esc(v) + '</span>'; }
  function fmt(v) {
    if (v == null || v === '') return '';
    if (Array.isArray(v)) return v.map(fmt).join('; ');
    if (typeof v === 'object') return Object.keys(v).map(function (k) { return k + ': ' + fmt(v[k]); }).join('; ');
    return String(v);
  }
  function cell(v) {
    if (typeof v === 'string' && /^https?:\/\//.test(v)) return link(v);
    if (Array.isArray(v) && v.every(function (x) { return typeof x === 'string'; })) return v.map(function (x) { return /^https?:\/\//.test(x) ? link(x) : esc(x); }).join('<br>');
    return esc(fmt(v));
  }
  function objTable(list, cols) {
    list = arr(list).filter(function (x) { return x && typeof x === 'object'; });
    if (!list.length) return '<p class="small">None recorded.</p>';
    if (!cols) { cols = []; list.forEach(function (o) { Object.keys(o).forEach(function (k) { if (cols.indexOf(k) < 0) cols.push(k); }); }); }
    return '<div class="tw"><table><thead><tr>' + cols.map(function (c) { return '<th scope=col>' + esc(c.replace(/_/g, ' ')) + '</th>'; }).join('') +
      '</tr></thead><tbody>' + list.map(function (o) { return '<tr>' + cols.map(function (c) { return '<td>' + cell(o[c]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  }
  function dl(pairs) {
    return '<dl class="facts">' + pairs.filter(function (p) { return p[1] != null && p[1] !== '' && !(Array.isArray(p[1]) && !p[1].length); })
      .map(function (p) { return '<div><dt>' + esc(p[0]) + '</dt><dd>' + (p[2] ? p[1] : cell(p[1])) + '</dd></div>'; }).join('') + '</dl>';
  }
  var CRC = (function () { var t = [], c; for (var n = 0; n < 256; n++) { c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(s) { var b = new TextEncoder().encode(s), c = 0xFFFFFFFF; for (var i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }

  /* ---------------------------------------------------------------- per-view configuration */
  var SW_ST = { active: 'ok', 'maintained-by-community': 'ok', stable: 'ok', unmaintained: 'warn', archived: 'bad', deprecated: 'bad', obsolete: 'bad' };
  var OSS_ST = { publishes: 'ok', 'has-catalogue': 'ok', 'policy-only': 'warn', candidate: 'warn', stance: 'warn', 'unverified-claim': 'warn' };
  var EU_ST = { covered: 'ok', indirect: 'warn', missing: 'bad' };
  var CFG = {
    software: {
      rows: function (d) { return d.items; },
      id: function (r) { return r.i; }, hashKey: 'sw',
      text: function (r) { return [r.n, (r.a || []).join(' '), r.r, (r.m || []).join(' '), (r.l || []).join(' '), (r.s || []).join(' '), (r.g || []).join(' ')].join(' '); },
      filters: [
        { key: 'country', label: 'Country', get: function (r) { return r.c; } },
        { key: 'domain', label: 'Domain', get: function (r) { return r.d; }, name: function (v) { return DATA.domains[v] || v; } },
        { key: 'category', label: 'Category', get: function (r) { return r.g; }, name: function (v) { return DATA.categories[v] || v; } },
        { key: 'catalogue', label: 'Catalogue', get: function (r) { return r.k; }, name: function (v) { return (DATA.catalogues[v] || [v])[0]; } },
        { key: 'licence', label: 'Licence', get: function (r) { return r.l; } },
        { key: 'maintainer', label: 'Maintainer', get: function (r) { return r.m; } },
        { key: 'substitutes', label: 'Substitutes', get: function (r) { return r.s; } },
        { key: 'status', label: 'Status', get: function (r) { return r.t; } },
        { key: 'variants', label: 'Forks/variants', get: function (r) { return r.v ? 'has forks/variants' : 'none recorded'; } },
        { key: 'listings', label: 'Catalogues', get: function (r) { var n = (r.k || []).length; return n > 1 ? 'in 2+ catalogues' : 'in 1 catalogue'; } }
      ],
      head: ['Software', 'Catalogues', 'Countries', 'Categories', 'Licence', 'Substitutes', 'Status'],
      cells: function (r) {
        return ['<span class="nm">' + esc(r.n) + '</span>' + (r.r ? '<span class="sub">' + esc(r.r) + '</span>' : ''),
          pills((r.k || []).map(function (k) { return (DATA.catalogues[k] || [k])[0]; }), 3), esc((r.c || []).join(' ')),
          pills((r.g || []).map(function (g) { return DATA.categories[g] || g; }), 2), pills(r.l, 2), pills(r.s, 3), stat(r.t, SW_ST)];
      },
      detail: function (r, done) {
        var url = src.replace(/software\.json$/, 'software/d' + (crc32(r.i) % 256) + '.json');
        fetchJSON(url).then(function (sh) { done(swDetail(r, sh[r.i] || {})); }, function () { done('<p>Could not load details.</p>'); });
      }
    },
    stakeholders: {
      rows: function (d) { return d.records; },
      id: function (r) { return r.id; }, hashKey: 'id',
      text: function (r) {
        return [r.name, r.name_local, r.acronym, r.website, r.term_local, r.legal_form, (r.forges || []).map(function (f) { return f.url; }).join(' '),
          (r.offers || []).map(function (o) { return o.product; }).join(' '), r.type_label, r.pa_services].join(' ');
      },
      filters: [
        { key: 'country', label: 'Country', get: function (r) { return r.country; } },
        { key: 'kind', label: 'Type', get: function (r) { return r.kind; }, name: function (v) { return DATA.kinds[v] || v; } },
        { key: 'type', label: 'Level / category', get: function (r) { return r.type; }, name: function (v) { return DATA.association_categories[v] || v; } },
        { key: 'oss', label: 'Open-source status', get: function (r) { return r.oss_status; } },
        { key: 'offers', label: 'Offers', get: function (r) { return (r.offers || []).map(function (o) { return o.role; }); } },
        { key: 'offercat', label: 'Offer category', get: function (r) { return (r.offers || []).map(function (o) { return o.category; }); }, name: function (v) { return DATA.categories[v] || v; } },
        { key: 'outreach', label: 'Outreach relevance', get: function (r) { return r.outreach && r.outreach.level; } },
        { key: 'forge', label: 'Forge', get: function (r) { return (r.forges || []).length ? 'has forge' : 'no forge recorded'; } }
      ],
      head: ['Organisation', 'Country', 'Type', 'Open source', 'Forges / repos', 'Offers'],
      cells: function (r) {
        return ['<span class="nm">' + esc(r.name) + '</span>' + (r.name_local && r.name_local !== r.name ? '<span class="sub">' + esc(r.name_local) + '</span>' : ''),
          esc(r.country), esc(DATA.kinds[r.kind] || r.kind) + '<span class="sub">' + esc(r.type_label || r.type || '') + '</span>',
          stat(r.oss_status || 'unknown', OSS_ST), ((r.forges || []).length ? esc(r.forges.length) + ' forge' + (r.forges.length > 1 ? 's' : '') : '') + (r.repos ? ' · ' + esc(r.repos) + ' repos' : ''), esc((r.offers || []).length || '')];
      },
      detail: function (r, done) { done(stDetail(r)); }
    },
    euoss: {
      rows: function (d) { return d.items; },
      id: function (r) { return r.i; }, hashKey: 'sw',
      text: function (r) { return [r.n, r.r, (r.k || []).join(' '), (r.k || []).map(function (k) { return DATA.catalogues[k] || k; }).join(' '), (r.e || []).join(' '), (r.v || []).join(' ')].join(' '); },
      filters: [
        { key: 'status', label: 'EU OSS status', get: function (r) { return r.s; } },
        { key: 'reason', label: 'Reason missing', get: function (r) { return r.w; }, name: function (v) { return DATA.reasons[v] || v; } },
        { key: 'blocker', label: 'Any blocker', get: function (r) { return r.b || r.w; }, name: function (v) { return DATA.reasons[v] || v; } },
        { key: 'country', label: 'Country', get: function (r) { return r.c; } },
        { key: 'catalogue', label: 'Catalogue', get: function (r) { return r.k; }, name: function (v) { return DATA.catalogues[v] || v; } },
        { key: 'via', label: 'Came through provider', get: function (r) { return r.v; } },
        { key: 'curated', label: 'Curated', get: function (r) { return r.u ? 'listed in a curated catalogue' : 'forge or repository list only'; } },
        { key: 'active', label: 'Activity', get: function (r) { return r.a ? 'active' : 'not active / unknown'; } },
        { key: 'publiccode', label: 'publiccode.yml', get: function (r) { return r.p || 'unknown'; }, name: function (v) { return { yes: 'publiccode.yml: yes', no: 'publiccode.yml: no (checked)', unknown: 'publiccode.yml: unknown' }[v] || v; } },
        { key: 'flag', label: 'Flags', get: function (r) { return r.f; }, name: function (v) { return DATA.flags[v] || v; } }
      ],
      head: ['Software', 'Catalogues', 'Countries', 'EU OSS status', 'Reason / provider'],
      cells: function (r) {
        return ['<span class="nm">' + esc(r.n) + '</span>' + (r.r ? '<span class="sub">' + esc(r.r) + '</span>' : ''),
          pills((r.k || []).map(function (k) { return DATA.catalogues[k] || k; }), 3), esc((r.c || []).join(' ')),
          stat(r.s, EU_ST) + (r.f && r.f.indexOf('frozen') >= 0 ? ' <span class="pill">frozen</span>' : ''),
          r.s === 'missing' ? esc(DATA.reasons[r.w] || r.w || '') : 'via ' + esc((r.v || []).join(', '))];
      },
      detail: function (r, done) { done(euDetail(r)); }
    },
    health: {
      rows: function (d) { return d.issues; },
      id: function (r) { return null; }, hashKey: null,
      text: function (r) { return [r.k, r.g, r.c, r.n, r.u, r.d, r.s].join(' '); },
      filters: [
        { key: 'kind', label: 'Kind', get: function (r) { return r.k; } },
        { key: 'group', label: 'Problem', get: function (r) { return r.g; } },
        { key: 'country', label: 'Country', get: function (r) { return r.c ? String(r.c).split(',') : []; } },
        { key: 'status', label: 'Status', get: function (r) { return r.s; } }
      ],
      head: ['Kind', 'Problem', 'Country', 'Item', 'Detail', 'Record'],
      cells: function (r) {
        return [esc(r.k), esc(r.g), esc(r.c || ''), r.u ? link(r.u, r.n || r.u) : esc(r.n), esc(r.d || '') + (r.dt ? ' <span class="small">(' + esc(r.dt) + ')</span>' : ''),
          r.r ? link(r.r, 'open') : ''];
      }
    }
  };
  var C = CFG[view];

  /* ---------------------------------------------------------------- detail renderers */
  var ORIGIN = { assertion: 'The project itself (the record was read from its own repository)', 'catalogue-record': 'The catalogue (it wrote this entry about the project)',
    observation: 'Someone else: the record was read from a copy of the project, not from the original', unresolved: 'Not established (the address the record declares is missing or is not a repository)', unknown: 'Not known yet' };
  var BASIS = { publisher: 'Published by a public body', forge: 'Hosted on a public-sector forge', curated: 'Chosen by the catalogue for its readers', request: 'The project asked to be listed',
    dependency: 'A dependency of listed software', unknown: 'Not stated by the source' };
  var LFIELDS = ['catalogue_entry_url', 'name_as_listed', 'repo_url', 'homepage', 'version_as_listed', 'licence_as_listed', 'publisher_as_listed',
    'maintainer_as_listed', 'maintenance_type', 'categories_as_listed', 'taxonomy_categories', 'status_as_listed', 'last_update_as_listed',
    'release_date', 'software_type', 'platforms', 'languages', 'metadata_format', 'metadata_file_url', 'similar_external', 'used_by', 'retrieved', 'description_as_listed'];
  function swDetail(r, d) {
    var L = arr(d.listings), h = '<h3>' + esc(r.n) + '</h3>';
    h += dl([['Repository', r.r ? link('https://' + r.r, r.r) : null, 1], ['Licences', r.l], ['Status', r.t], ['Countries', r.c], ['Catalogues', (r.k || []).map(function (k) { return (DATA.catalogues[k] || [k])[0]; })],
      ['Categories', (r.g || []).map(function (g) { return DATA.categories[g] || g; })], ['Substitutes', r.s], ['Maintainers / publishers', r.m], ['Also listed as', r.a]]);
    if (L.length) {
      var cols = LFIELDS.filter(function (f) { return L.some(function (l) { return l[f] != null && l[f] !== ''; }); });
      h += '<h4>Listings side by side (' + L.length + ')</h4><p class="small">As each catalogue publishes it. Highlighted rows differ between listings.</p>';
      h += '<div class="tw"><table class="side"><thead><tr><th scope=col>Field</th>' + L.map(function (l) { return '<th scope=col>' + esc(l.catalogue_name || l.catalogue_id) + '</th>'; }).join('') + '</tr></thead><tbody>';
      if (L.some(function (l) { return l.origin || l.admission_basis; })) {
        h += '<tr><th scope=row>who wrote this record</th>' + L.map(function (l) {
          return '<td>' + esc(ORIGIN[l.origin] || l.origin || ORIGIN.unknown) + (l.origin === 'observation' && l.declared_url ? '<br>original: ' + link(l.declared_url) : '') +
            (l.origin_method ? '<br><span class="who">how we know: ' + esc(l.origin_method) + '</span>' : '') + '</td>';
        }).join('') + '</tr>';
        h += '<tr><th scope=row>why it is listed here</th>' + L.map(function (l) { return '<td>' + esc(BASIS[l.admission_basis] || l.admission_basis || BASIS.unknown) + '</td>'; }).join('') + '</tr>';
      }
      cols.forEach(function (f) {
        var vals = L.map(function (l) { return fmt(l[f]); }), dist = vals.filter(function (v, i) { return v && vals.indexOf(v) === i; });
        var df = dist.length > 1 && !/^(catalogue_entry_url|retrieved|metadata_file_url)$/.test(f);
        h += '<tr><th scope=row>' + esc(f.replace(/_as_listed|_/g, ' ')) + '</th>' + L.map(function (l) { return '<td' + (df ? ' class="df"' : '') + '>' + cell(l[f]) + '</td>'; }).join('') + '</tr>';
      });
      h += '</tbody></table></div>';
    }
    if (arr(d.copies).length) {
      h += '<h4>Copies of this project kept elsewhere (' + (d.copies_total || d.copies.length) + ')</h4><p class="small">Mirrors and copies on other forges that point back to this project. They are kept as evidence of reuse and are not counted as separate software.</p>' +
        '<div class="tw"><table><thead><tr><th scope=col>Copy kept at</th><th scope=col>Listed in</th><th scope=col>Original it declares</th><th scope=col>How we know</th></tr></thead><tbody>' +
        d.copies.map(function (c) {
          return '<tr><td>' + link(c.copy) + '</td><td>' + esc(c.catalogue || '') + (c.record ? '<br><a href="#sw=' + esc(encodeURIComponent(c.record)) + '">' + esc(c.record_name || 'separate record') + '</a>' : '') +
            '</td><td>' + link(c.original) + '</td><td>' + esc(c.method || '') + '</td></tr>';
        }).join('') + '</tbody></table></div>' +
        (d.copies_total > d.copies.length ? '<p class="small">Showing ' + d.copies.length + ' of ' + d.copies_total + '; all of them in the data files.</p>' : '');
    }
    if (arr(d.copy_of).length) {
      h += '<h4>This record is a copy of another project</h4><p class="small">The repository read for this record declares a different repository as its original.</p>' +
        '<ul>' + d.copy_of.map(function (c) { return '<li>' + link(c.copy) + ' declares ' + link(c.original) + (c.record ? ' (<a href="#sw=' + esc(encodeURIComponent(c.record)) + '">' + esc(c.record_name || 'record of the original') + '</a>)' : ' (the original is not in the index)') + (c.method ? ' <span class="who">' + esc(c.method) + '</span>' : '') + '</li>'; }).join('') + '</ul>';
    }
    h += '<h4>Relations (mirror, fork, variant, distribution, deployment…)</h4>' + objTable(d.relations);
    h += '<h4>Typed differences</h4>' + objTable(d.diffs);
    h += '<h4>Repository health</h4>' + objTable(d.health);
    return h;
  }
  function euDetail(r) {
    var h = '<h3>' + esc(r.n) + '</h3>';
    h += dl([['EU OSS status', stat(r.s, EU_ST) + ' <span class="small">' + esc((DATA.definitions || {})[r.s] || '') + '</span>', 1],
      ['Reason (first blocker)', r.s === 'missing' ? DATA.reasons[r.w] || r.w : null],
      ['All blockers', (r.b || (r.w ? [r.w] : [])).map(function (b) { return DATA.reasons[b] || b; })],
      ['EU OSS entry', (r.e || []).map(function (x) { return link(DATA.eu_url + encodeURIComponent(x), x); }).join('<br>'), 1],
      ['Came through provider', r.v], ['Flags', (r.f || []).map(function (f) { return DATA.flags[f] || f; })],
      ['publiccode.yml evidence', r.p || 'unknown'], ['Repository', r.r ? link('https://' + r.r, r.r) : null, 1],
      ['Catalogues', (r.k || []).map(function (k) { return DATA.catalogues[k] || k; })], ['Countries', r.c],
      ['Curated catalogue', r.u ? 'yes' : 'no'], ['Active', r.a ? 'yes' : 'no / unknown']]);
    h += '<p><a href="../software/#sw=' + encodeURIComponent(r.i) + '">Full record with every catalogue listing (Explore software) →</a></p>';
    return h;
  }
  function stDetail(r) {
    var h = '<h3>' + esc(r.name) + (r.acronym ? ' (' + esc(r.acronym) + ')' : '') + '</h3>';
    var idl = function (x) { return '<a href="#id=' + encodeURIComponent(x) + '">' + esc(x) + '</a>'; };
    h += dl([['Local name', r.name_local], ['Country', r.country], ['Type', (DATA.kinds[r.kind] || r.kind) + ' · ' + (r.type_label || r.type || '')],
      ['Legal form', r.legal_form], ['Owners', r.owners], ['Local term', r.term_local], ['Website', r.website], ['Open-source status', r.oss_status],
      ['OSS policy', r.oss_policy_url || r.oss_policy], ['Members', r.members_count], ['Member types', r.member_types], ['Services to administrations', r.pa_services],
      ['OSS stance', r.oss_stance && r.oss_stance.summary], ['Outreach relevance', r.outreach && fmt(r.outreach)], ['Catalogues', r.catalogues],
      ['Parent', r.parent_id ? idl(r.parent_id) : null, 1], ['In-house operator', r.inhouse_operator],
      ['Related', arr(r.related_ids).map(idl).join(' '), 1], ['Population / rank', r.population_or_rank && fmt(r.population_or_rank)], ['Source files', r.sources]]);
    var fcols = ['url', 'repos'].concat(['method', 'evidence', 'quote', 'date', 'status', 'model'].filter(function (c) { return arr(r.forges).some(function (f) { return f && f[c] != null && f[c] !== ''; }); }));
    h += '<h4>Forges</h4>' + (fcols.length > 2 ? '<p class="small">Where the body publishes code, with how each forge was found and the evidence.</p>' : '') + objTable(r.forges, fcols);
    h += '<h4>Software offers</h4>' + objTable((r.offers || []).map(function (o) { return { category: DATA.categories[o.category] || o.category, role: o.role, product: o.product, confidence: o.confidence, date: o.date, evidence: o.evidence_url, note: o.note }; }));
    if (r.initiatives) h += '<h4>Initiatives</h4>' + (arr(r.initiatives).every(function (x) { return typeof x === 'string'; }) ? '<p>' + esc(arr(r.initiatives).join(' · ')) + '</p>' : objTable(r.initiatives));
    h += '<h4>Evidence</h4>' + objTable(r.evidence, ['url', 'type', 'confidence', 'date', 'note', 'source', 'ownership']);
    if (r.llm_runs) h += '<h4>LLM runs</h4>' + objTable(r.llm_runs);
    if (r.notes) h += '<h4>Notes</h4><p>' + esc(r.notes) + '</p>';
    return h;
  }

  /* ---------------------------------------------------------------- state */
  var cache = {};
  function fetchJSON(u) { return cache[u] || (cache[u] = fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })); }
  function readHash() {
    var o = {}; location.hash.replace(/^#/, '').split('&').forEach(function (p) { var i = p.indexOf('='); if (i > 0) o[decodeURIComponent(p.slice(0, i))] = decodeURIComponent(p.slice(i + 1).replace(/\+/g, ' ')); });
    return o;
  }
  function writeHash(extra) {
    var o = {}; if (q.value) o.q = q.value;
    C.filters.forEach(function (f) { if (sel[f.key]) o[f.key] = sel[f.key]; });
    if (extra) for (var k in extra) o[k] = extra[k];
    var s = Object.keys(o).map(function (k) { return encodeURIComponent(k) + '=' + encodeURIComponent(o[k]); }).join('&');
    history.replaceState(null, '', s ? '#' + s : location.pathname + location.search);
  }

  function buildFilters() {
    ff.innerHTML = '';
    C.filters.forEach(function (f) {
      var c = {};
      ROWS.forEach(function (r) { arr(f.get(r)).forEach(function (v) { if (v != null && v !== '') c[v] = (c[v] || 0) + 1; }); });
      var keys = Object.keys(c).sort(function (a, b) { return c[b] - c[a] || String(a).localeCompare(b); });
      if (keys.length < 2 && !sel[f.key]) return;
      var s = document.createElement('select'); s.setAttribute('aria-label', f.label); s.dataset.key = f.key;
      s.innerHTML = '<option value="">' + esc(f.label) + ': all</option>' + keys.map(function (k) {
        return '<option value="' + esc(k) + '">' + esc(f.name ? f.name(k) : k) + ' (' + c[k] + ')</option>';
      }).join('');
      s.value = sel[f.key] || '';
      s.addEventListener('change', function () { sel[f.key] = s.value; shown = PAGE; writeHash(); apply(); });
      ff.appendChild(s);
    });
  }

  function apply() {
    var t = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean);
    FILT = ROWS.filter(function (r) {
      for (var i = 0; i < C.filters.length; i++) {
        var f = C.filters[i], v = sel[f.key];
        if (v && arr(f.get(r)).map(String).indexOf(v) < 0) return false;
      }
      if (!t.length) return true;
      var s = r._t || (r._t = C.text(r).toLowerCase());
      return t.every(function (w) { return s.indexOf(w) >= 0; });
    });
    render();
  }

  function render() {
    cnt.textContent = FILT.length.toLocaleString('en') + ' of ' + ROWS.length.toLocaleString('en') + ' shown';
    tbody.innerHTML = FILT.slice(0, shown).map(function (r, i) {
      var id = C.id(r);
      return '<tr' + (id ? ' class="go" tabindex="0" data-id="' + esc(id) + '"' : '') + '>' + C.cells(r).map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>';
    }).join('');
    more.hidden = FILT.length <= shown;
    more.textContent = 'Show ' + Math.min(PAGE, FILT.length - shown) + ' more';
  }

  function open(id, focus) {
    var r = ROWS.filter(function (x) { return C.id(x) === id; })[0];
    if (!r) { det.hidden = true; return; }
    det.hidden = false; det.innerHTML = '<p>Loading…</p>';
    C.detail(r, function (html) {
      det.innerHTML = '<button type="button" class="close" aria-label="Close details">Close ✕</button>' + html;
      det.querySelector('.close').addEventListener('click', function () { det.hidden = true; writeHash(); });
      if (focus) { det.focus(); det.scrollIntoView({ block: 'start' }); }
    });
  }

  function fromHash(focus) {
    var h = readHash();
    q.value = h.q || '';
    sel = {}; C.filters.forEach(function (f) { if (h[f.key]) sel[f.key] = h[f.key]; });
    buildFilters(); shown = PAGE; apply();
    if (C.hashKey && h[C.hashKey]) open(h[C.hashKey], focus); else det.hidden = true;
  }

  tbody.addEventListener('click', function (ev) {
    if (ev.target.closest('a')) return;
    var tr = ev.target.closest('tr.go'); if (!tr) return;
    var x = {}; x[C.hashKey] = tr.dataset.id; writeHash(x); open(tr.dataset.id, true);
  });
  tbody.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Enter' && ev.key !== ' ') return;
    var tr = ev.target.closest('tr.go'); if (!tr) return;
    ev.preventDefault(); var x = {}; x[C.hashKey] = tr.dataset.id; writeHash(x); open(tr.dataset.id, true);
  });
  var timer;
  q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { shown = PAGE; writeHash(); apply(); }, 150); });
  $('.xreset').addEventListener('click', function () { q.value = ''; sel = {}; det.hidden = true; writeHash(); buildFilters(); apply(); });
  more.addEventListener('click', function () { shown += PAGE; render(); });
  window.addEventListener('hashchange', function () { if (DATA && (location.hash.indexOf('=') > 0 || location.hash === '')) { fromHash(true); root.scrollIntoView({ block: 'start' }); } });

  thead.innerHTML = '<tr>' + C.head.map(function (h) { return '<th scope=col>' + esc(h) + '</th>'; }).join('') + '</tr>';
  fetchJSON(src).then(function (d) {
    DATA = d; ROWS = C.rows(d) || [];
    var gen = d.generated ? ' · data generated ' + d.generated : '';
    root.dataset.generated = gen;
    fromHash(!!location.hash && /(^|&|#)(sw|id)=/.test(location.hash));
  }, function () { cnt.textContent = 'Could not load the data file.'; });
})();
