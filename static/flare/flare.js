(() => {
    'use strict';

    /* Translations come from base/templates/context_processors.py; English is the key. */
    const STRINGS = JSON.parse(document.getElementById('js-strings').textContent);
    const t = text => STRINGS[text] ?? text;
    const LOCALE = document.documentElement.lang;

    const LABELS = {
        uuid: 'UUID', ttl: 'TTL', url: 'URL', long_url: 'Destination', short_url: 'Short URL',
        is_private: 'WHOIS privacy', state_province: 'State/Province', expiry: 'Expires',
        created_at: 'Created', updated_at: 'Updated', full_name: 'Full name', short: 'Back half',
    };
    const TECHNICAL = key => key === 'uuid' || key.endsWith('_uuid') || key === 'created_at' || key === 'updated_at';
    const ISO_DATE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/;

    const el = (tag, props = {}, ...children) => {
        const node = Object.assign(document.createElement(tag), props);
        node.append(...children);
        return node;
    };

    const labelFor = key => {
        if (LABELS[key]) return t(LABELS[key]);
        const words = key.replace(/_uuid$/, ' UUID').replaceAll('_', ' ');
        return t(words.charAt(0).toUpperCase() + words.slice(1));
    };

    const isWebUrl = value => typeof value === 'string' && /^https?:\/\//i.test(value) && URL.canParse(value);

    const copyButton = () => el('button', {type: 'button', className: 'btn btn-quiet btn-sm', textContent: t('Copy')});

    const formatDate = (value, withTime) => new Date(value).toLocaleString(LOCALE,
        withTime ? {dateStyle: 'medium', timeStyle: 'short'} : {dateStyle: 'medium'});

    const renderValue = (key, value, {withTime = false, clip = false} = {}) => {
        if (value === null || value === undefined || value === '') return el('span', {className: 'muted', textContent: '—'});
        if (typeof value === 'boolean') return document.createTextNode(t(value ? 'On' : 'Off'));
        if (typeof value === 'string' && ISO_DATE.test(value)) {
            return el('time', {dateTime: value, textContent: formatDate(value, withTime)});
        }
        if (key.endsWith('_contact_uuid')) {
            return el('a', {href: `/contacts/${encodeURIComponent(value)}/`, textContent: value});
        }
        if (isWebUrl(value)) {
            return el('a', {
                href: value, target: '_blank', rel: 'noopener', title: clip ? value : '',
                className: clip ? 'clip' : '', textContent: value.replace(/^https?:\/\//i, ''),
            });
        }
        return document.createTextNode(String(value));
    };

    const load = async url => {
        const response = await fetch(url, {headers: {Accept: 'application/json'}});
        if (response.status === 401 || response.status === 403) throw Object.assign(new Error(), {login: true});
        if (response.status === 404) throw new Error(t('This item doesn’t exist, or it isn’t yours.'));
        if (!response.ok) throw new Error(t('This didn’t load. Try again in a moment.'));
        return response.json();
    };

    const showError = (root, error, retry) => {
        console.error(error);
        if (error.login) {
            const next = encodeURIComponent(location.pathname);
            root.replaceChildren(el('div', {className: 'empty'},
                el('p', {textContent: t('Log in to see this page.')}),
                el('a', {className: 'btn btn-primary', href: `${root.dataset.login}?next=${next}`, textContent: t('Log in')})));
            return;
        }
        const button = el('button', {type: 'button', className: 'btn btn-quiet', textContent: t('Try again')});
        button.addEventListener('click', retry);
        root.replaceChildren(el('div', {className: 'empty'},
            el('p', {textContent: error instanceof TypeError ? t('This didn’t load. Check your connection.') : error.message}), button));
    };

    /* Copy buttons: data-copy holds the text, data-copy-from a selector to read it from. */
    document.addEventListener('click', async event => {
        const button = event.target.closest('[data-copy], [data-copy-from]');
        if (!button) return;
        const text = button.dataset.copy ?? document.querySelector(button.dataset.copyFrom).textContent;
        const label = button.dataset.label ??= button.textContent;
        try {
            await navigator.clipboard.writeText(text);
            button.textContent = t('Copied');
        } catch (error) {
            console.error(error);
            button.textContent = t('Couldn’t copy');
        }
        setTimeout(() => button.textContent = label, 1600);
    });

    /* On narrow screens the nav scrolls sideways: bring the current item into view. */
    const nav = document.querySelector('.site-nav');
    const current = nav?.querySelector('[aria-current]');
    if (current) nav.scrollLeft = current.offsetLeft - nav.offsetLeft - 16;

    /* API-backed list */
    const listRoot = document.querySelector('[data-list]');
    if (listRoot) {
        const {list: url, empty, detail} = listRoot.dataset;
        const columns = JSON.parse(document.getElementById('list-columns').textContent);

        const renderRow = (row, keys) => el('tr', {}, ...keys.map((key, index) => {
            const td = el('td', {className: index === 0 ? 'cell-main' : ''});
            if (index > 0) td.dataset.label = labelFor(key);
            if (index === 0 && detail && row.uuid) {
                td.append(el('a', {href: `./${row.uuid}/`, textContent: row[key] || t('Untitled')}));
            } else if (key === 'short_url') {
                const button = copyButton();
                button.dataset.copy = row[key];
                td.append(el('span', {className: 'actions'}, renderValue(key, row[key]), button));
            } else {
                td.append(renderValue(key, row[key], {clip: true}));
            }
            return td;
        }));

        const show = async offset => {
            try {
                const data = await load(`${url}?offset=${offset}`);
                const rows = data.results;
                if (!rows.length) {
                    listRoot.replaceChildren(el('div', {className: 'empty'}, el('p', {textContent: empty})));
                    return;
                }
                const keys = columns.length ? columns : Object.keys(rows[0]);
                const table = el('table', {className: 'data-table'},
                    el('thead', {}, el('tr', {}, ...keys.map(key => el('th', {scope: 'col', textContent: labelFor(key)})))),
                    el('tbody', {}, ...rows.map(row => renderRow(row, keys))));
                listRoot.replaceChildren(table);
                if (data.next || data.previous) {
                    const button = (text, enabled, target) => {
                        const node = el('button', {type: 'button', className: 'btn btn-quiet', textContent: text, disabled: !enabled});
                        node.addEventListener('click', () => show(target));
                        return node;
                    };
                    const size = Number(new URL(data.next ?? data.previous).searchParams.get('limit')) || rows.length;
                    listRoot.append(el('div', {className: 'pager'},
                        button(t('Previous'), data.previous, Math.max(0, offset - size)),
                        el('span', {className: 'muted', textContent: t('{first}–{last} of {total}')
                            .replace('{first}', offset + 1).replace('{last}', offset + rows.length).replace('{total}', data.count)}),
                        button(t('Next'), data.next, offset + size)));
                }
            } catch (error) {
                showError(listRoot, error, () => show(offset));
            } finally {
                listRoot.setAttribute('aria-busy', 'false');
            }
        };
        show(0);
    }

    /* API-backed detail */
    const detailRoot = document.querySelector('[data-detail-url]');
    if (detailRoot) {
        const facts = entries => el('dl', {className: 'facts'}, ...entries.flatMap(([key, value]) => {
            const dd = el('dd', {}, renderValue(key, value, {withTime: true}));
            return [el('dt', {textContent: labelFor(key)}), dd];
        }));

        const show = async () => {
            try {
                const data = await load(detailRoot.dataset.detailUrl);
                const entries = Object.entries(data);
                const title = data.short_url ? data.name : data.full_name || data.name;
                if (title) document.getElementById('detail-title').textContent = title;
                detailRoot.replaceChildren();
                if (data.short_url) {
                    const button = copyButton();
                    button.dataset.copy = data.short_url;
                    button.textContent = t('Copy short URL');
                    if (window.QRCode) {
                        const qr = el('div', {className: 'qr'});
                        new QRCode(qr, {text: data.short_url, width: 176, height: 176});
                        detailRoot.append(qr);
                    }
                    detailRoot.append(el('p', {}, button));
                }
                detailRoot.append(facts(entries.filter(([key]) => !TECHNICAL(key))),
                    el('h2', {className: 'section', textContent: t('Record details')}),
                    facts(entries.filter(([key]) => TECHNICAL(key))));
            } catch (error) {
                showError(detailRoot, error, show);
            } finally {
                detailRoot.setAttribute('aria-busy', 'false');
            }
        };
        show();
    }

    /* DNS record form: only show the fields the chosen record type uses. */
    const dnsForm = document.querySelector('[data-dns-form]');
    if (dnsForm) {
        const USED_BY = {
            service: ['SRV'], protocol: ['SRV'], priority: ['MX', 'SRV'], weight: ['SRV'], port: ['SRV'],
        };
        const TARGET_HINT = {
            A: '203.0.113.10', AAAA: '2001:db8::1', CNAME: 'example.com', MX: 'mail.example.com',
            NS: 'ns1.example.com', TXT: 'v=spf1 -all', SRV: 'server.example.com',
        };
        const type = dnsForm.elements.type;
        const target = dnsForm.elements.target;
        const ip = dnsForm.querySelector('[data-use-ip]');

        const sync = () => {
            for (const [name, types] of Object.entries(USED_BY)) {
                const input = dnsForm.elements[name];
                const used = types.includes(type.value);
                input.disabled = !used;
                input.required = used;
                (input.closest('.mb-3') ?? input.parentElement).hidden = !used;
            }
            target.placeholder = TARGET_HINT[type.value] ?? '';
            ip.hidden = type.value !== (ip.dataset.useIp.includes(':') ? 'AAAA' : 'A');
        };
        ip.addEventListener('click', () => {
            target.value = ip.dataset.useIp;
            target.focus();
        });
        type.addEventListener('change', sync);
        sync();
    }

    /* readonly has no effect on <select>, so keep keyboard users from changing it too. */
    document.querySelectorAll('select[readonly]').forEach(select => {
        select.tabIndex = -1;
        select.setAttribute('aria-disabled', 'true');
    });
})();
