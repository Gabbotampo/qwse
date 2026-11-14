"""agent-v1 tasks, part C (JavaScript with node:test, C with make)."""
from textwrap import dedent as d

TASKS = []

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "js_event_bus", "category": "multi-file bug",
    "issue": "Listeners registered with `once` break the event bus: when a `once` listener runs, the listener "
             "registered right after it is sometimes not called, and unsubscribing can remove the wrong listener "
             "when the same function is registered more than once. The store and the logger built on the bus "
             "misbehave because of this. Fix the bug(s). Tests: `node --test`.",
    "test_cmd": "node --test",
    "grade_cmd": "node --test",
    "repo": {
        "package.json": '{\n  "name": "bus",\n  "version": "1.0.0",\n  "type": "commonjs"\n}\n',
        "src/bus.js": d('''\
            'use strict';

            class Bus {
              constructor() {
                this.handlers = new Map();
              }

              _list(evt) {
                if (!this.handlers.has(evt)) this.handlers.set(evt, []);
                return this.handlers.get(evt);
              }

              on(evt, fn) {
                this._list(evt).push({ fn, once: false });
                return () => this.off(evt, fn);
              }

              once(evt, fn) {
                this._list(evt).push({ fn, once: true });
                return () => this.off(evt, fn);
              }

              off(evt, fn) {
                const list = this.handlers.get(evt);
                if (!list) return;
                const i = list.findIndex((h) => h.fn === fn);
                if (i >= 0) list.splice(i, 1);
              }

              emit(evt, ...args) {
                const list = this.handlers.get(evt) || [];
                for (let i = 0; i < list.length; i++) {
                  const h = list[i];
                  if (h.once) this.off(evt, h.fn);
                  h.fn(...args);
                }
                return list.length;
              }

              count(evt) {
                return (this.handlers.get(evt) || []).length;
              }
            }

            module.exports = { Bus };
            '''),
        "src/store.js": d('''\
            'use strict';
            const { Bus } = require('./bus');

            class Store {
              constructor() {
                this.data = {};
                this.bus = new Bus();
              }

              subscribe(fn) {
                return this.bus.on('change', fn);
              }

              subscribeOnce(fn) {
                return this.bus.once('change', fn);
              }

              set(key, value) {
                const old = this.data[key];
                this.data[key] = value;
                this.bus.emit('change', { key, old, value });
              }
            }

            module.exports = { Store };
            '''),
        "src/logger.js": d('''\
            'use strict';

            function attachLogger(store, sink) {
              store.subscribeOnce(({ key }) => sink.push(`first change: ${key}`));
              return store.subscribe(({ key, value }) => sink.push(`${key}=${value}`));
            }

            module.exports = { attachLogger };
            '''),
        "test/bus.test.js": d('''\
            'use strict';
            const test = require('node:test');
            const assert = require('node:assert');
            const { Bus } = require('../src/bus');

            test('on and off', () => {
              const b = new Bus();
              const seen = [];
              const off = b.on('x', (v) => seen.push(v));
              b.emit('x', 1);
              off();
              b.emit('x', 2);
              assert.deepStrictEqual(seen, [1]);
            });

            test('once does not skip the next listener', () => {
              const b = new Bus();
              const seen = [];
              b.once('x', () => seen.push('once'));
              b.on('x', () => seen.push('on'));
              b.emit('x');
              b.emit('x');
              assert.deepStrictEqual(seen, ['once', 'on', 'on']);
            });
            '''),
    },
    "hidden": {
        "test/hidden.test.js": d('''\
            'use strict';
            const test = require('node:test');
            const assert = require('node:assert');
            const { Bus } = require('../src/bus');
            const { Store } = require('../src/store');
            const { attachLogger } = require('../src/logger');

            test('two once listeners in a row', () => {
              const b = new Bus();
              const seen = [];
              b.once('x', () => seen.push(1));
              b.once('x', () => seen.push(2));
              b.on('x', () => seen.push(3));
              b.emit('x');
              b.emit('x');
              assert.deepStrictEqual(seen, [1, 2, 3, 3]);
              assert.strictEqual(b.count('x'), 1);
            });

            test('unsubscribe removes its own registration', () => {
              const b = new Bus();
              const seen = [];
              const f = (v) => seen.push(v);
              b.on('x', f);
              const offOnce = b.once('x', f);
              offOnce();
              b.emit('x', 'a');
              b.emit('x', 'b');
              assert.deepStrictEqual(seen, ['a', 'b']);
            });

            test('same function twice, remove one', () => {
              const b = new Bus();
              let n = 0;
              const f = () => n++;
              const off1 = b.on('x', f);
              b.on('x', f);
              off1();
              b.emit('x');
              assert.strictEqual(n, 1);
            });

            test('logger sees every change', () => {
              const s = new Store();
              const sink = [];
              attachLogger(s, sink);
              s.set('a', 1);
              s.set('b', 2);
              assert.deepStrictEqual(sink, ['first change: a', 'a=1', 'b=2']);
            });

            test('listener removing itself during emit', () => {
              const b = new Bus();
              const seen = [];
              let off;
              off = b.on('x', () => { seen.push('self'); off(); });
              b.on('x', () => seen.push('next'));
              b.emit('x');
              b.emit('x');
              assert.deepStrictEqual(seen, ['self', 'next', 'next']);
            });
            '''),
    },
    "solution": {
        "src/bus.js": d('''\
            'use strict';

            class Bus {
              constructor() {
                this.handlers = new Map();
              }

              _list(evt) {
                if (!this.handlers.has(evt)) this.handlers.set(evt, []);
                return this.handlers.get(evt);
              }

              _add(evt, fn, once) {
                const entry = { fn, once };
                this._list(evt).push(entry);
                return () => this._remove(evt, entry);
              }

              _remove(evt, entry) {
                const list = this.handlers.get(evt);
                if (!list) return;
                const i = list.indexOf(entry);
                if (i >= 0) list.splice(i, 1);
              }

              on(evt, fn) {
                return this._add(evt, fn, false);
              }

              once(evt, fn) {
                return this._add(evt, fn, true);
              }

              off(evt, fn) {
                const list = this.handlers.get(evt);
                if (!list) return;
                const i = list.findIndex((h) => h.fn === fn);
                if (i >= 0) list.splice(i, 1);
              }

              emit(evt, ...args) {
                const list = (this.handlers.get(evt) || []).slice();
                for (const h of list) {
                  if (h.once) this._remove(evt, h);
                  h.fn(...args);
                }
                return list.length;
              }

              count(evt) {
                return (this.handlers.get(evt) || []).length;
              }
            }

            module.exports = { Bus };
            '''),
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "js_query_operators", "category": "feature",
    "issue": "Add two operators to the query language, both in the object form used by `filter` and in the string "
             "form parsed by `parse`: `in` (the field value is one of a list; in strings the list is comma separated, "
             "e.g. `status in open,blocked`) and `between` (inclusive range of two values; in strings "
             "`age between 18,30`). Numbers in strings must be converted like the existing operators do. Unknown "
             "operators must still throw. Document them in README.md. Tests: `node --test`.",
    "test_cmd": "node --test",
    "grade_cmd": "node --test",
    "repo": {
        "package.json": '{\n  "name": "query",\n  "version": "1.0.0",\n  "type": "commonjs"\n}\n',
        "README.md": d("""\
            # query

            Filter arrays of objects.

            Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

            String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

            Operators: `eq`, `ne`, `gt`, `lt`.
            """),
        "src/values.js": d('''\
            'use strict';

            // '42' -> 42, '3.5' -> 3.5, anything else stays a string
            function coerce(text) {
              return /^-?\\d+(\\.\\d+)?$/.test(text) ? Number(text) : text;
            }

            module.exports = { coerce };
            '''),
        "src/query.js": d('''\
            'use strict';

            const OPS = {
              eq: (a, b) => a === b,
              ne: (a, b) => a !== b,
              gt: (a, b) => a > b,
              lt: (a, b) => a < b,
            };

            function matches(row, query) {
              return Object.entries(query).every(([field, cond]) =>
                Object.entries(cond).every(([op, value]) => {
                  const fn = OPS[op];
                  if (!fn) throw new Error(`unknown operator ${op}`);
                  return fn(row[field], value);
                }));
            }

            function filter(rows, query) {
              return rows.filter((r) => matches(r, query));
            }

            module.exports = { OPS, filter, matches };
            '''),
        "src/parse.js": d('''\
            'use strict';
            const { OPS } = require('./query');
            const { coerce } = require('./values');

            // 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
            function parse(text) {
              const query = {};
              for (const clause of text.split(/\\s+and\\s+/)) {
                const m = clause.trim().match(/^(\\w+)\\s+(\\w+)\\s+(.+)$/);
                if (!m) throw new Error(`bad clause: ${clause}`);
                const [, field, op, raw] = m;
                if (!OPS[op]) throw new Error(`unknown operator ${op}`);
                query[field] = { ...(query[field] || {}), [op]: coerce(raw.trim()) };
              }
              return query;
            }

            module.exports = { parse };
            '''),
        "test/query.test.js": d('''\
            'use strict';
            const test = require('node:test');
            const assert = require('node:assert');
            const { filter } = require('../src/query');
            const { parse } = require('../src/parse');

            const ROWS = [
              { name: 'ann', age: 31, status: 'open' },
              { name: 'bob', age: 17, status: 'closed' },
              { name: 'cy', age: 45, status: 'blocked' },
            ];

            test('existing operators', () => {
              assert.deepStrictEqual(filter(ROWS, parse('age gt 30')).map((r) => r.name), ['ann', 'cy']);
              assert.deepStrictEqual(filter(ROWS, parse('age gt 30 and name ne cy')).map((r) => r.name), ['ann']);
              assert.throws(() => parse('age like 3'));
            });
            '''),
    },
    "hidden": {
        "test/hidden.test.js": d('''\
            'use strict';
            const test = require('node:test');
            const assert = require('node:assert');
            const { filter } = require('../src/query');
            const { parse } = require('../src/parse');

            const ROWS = [
              { name: 'ann', age: 31, status: 'open' },
              { name: 'bob', age: 17, status: 'closed' },
              { name: 'cy', age: 45, status: 'blocked' },
              { name: 'dee', age: 18, status: 'open' },
            ];
            const names = (q) => filter(ROWS, q).map((r) => r.name);

            test('in, object form', () => {
              assert.deepStrictEqual(names({ status: { in: ['open', 'blocked'] } }), ['ann', 'cy', 'dee']);
              assert.deepStrictEqual(names({ age: { in: [17, 45] } }), ['bob', 'cy']);
            });

            test('between, object form, inclusive', () => {
              assert.deepStrictEqual(names({ age: { between: [18, 31] } }), ['ann', 'dee']);
            });

            test('string form', () => {
              assert.deepStrictEqual(names(parse('status in open,blocked')), ['ann', 'cy', 'dee']);
              assert.deepStrictEqual(names(parse('age in 17,45')), ['bob', 'cy']);
              assert.deepStrictEqual(names(parse('age between 18,31')), ['ann', 'dee']);
              assert.deepStrictEqual(names(parse('age between 18,40 and status in open')), ['ann', 'dee']);
              assert.deepStrictEqual(parse('age between 1,2'), { age: { between: [1, 2] } });
            });

            test('old operators and errors unchanged', () => {
              assert.deepStrictEqual(names(parse('name eq bob')), ['bob']);
              assert.throws(() => parse('age like 3'));
              assert.throws(() => filter(ROWS, { age: { near: 3 } }));
            });
            '''),
    },
    "solution": {
        "src/query.js@patch": [("  lt: (a, b) => a < b,\n",
                                "  lt: (a, b) => a < b,\n  in: (a, list) => list.includes(a),\n"
                                "  between: (a, [lo, hi]) => a >= lo && a <= hi,\n")],
        "src/parse.js@patch": [("query[field] = { ...(query[field] || {}), [op]: coerce(raw.trim()) };",
                                "const value = op === 'in' || op === 'between'\n"
                                "      ? raw.split(',').map((s) => coerce(s.trim()))\n"
                                "      : coerce(raw.trim());\n"
                                "    query[field] = { ...(query[field] || {}), [op]: value };")],
        "README.md@patch": [("Operators: `eq`, `ne`, `gt`, `lt`.",
                             "Operators: `eq`, `ne`, `gt`, `lt`, `in` (list), `between` (inclusive range).")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "c_ring_stats", "category": "multi-file bug",
    "issue": "The sensor service keeps the last N readings in a ring buffer (`ring.c`) and computes statistics over "
             "them (`stats.c`). After the buffer wraps around, the reported values are wrong, and the statistics are "
             "also wrong while the buffer is not yet full and when all readings are negative. Fix the bugs. "
             "Build and test with `make test`.",
    "test_cmd": "make test",
    "grade_cmd": "make -s clean >/dev/null 2>&1; gcc -std=c11 -Wall -Werror -O1 -fsanitize=address,undefined "
                 "-o hidden_test ring.c stats.c tests_hidden/test_hidden.c && ./hidden_test && make test",
    "repo": {
        "Makefile": d("""\
            CC = gcc
            CFLAGS = -std=c11 -Wall -Werror -O1 -fsanitize=address,undefined

            sensor: main.c ring.c stats.c ring.h stats.h
            \t$(CC) $(CFLAGS) -o $@ main.c ring.c stats.c

            test_ring: tests/test_ring.c ring.c stats.c ring.h stats.h
            \t$(CC) $(CFLAGS) -o $@ tests/test_ring.c ring.c stats.c

            test: test_ring
            \t./test_ring

            clean:
            \trm -f sensor test_ring hidden_test

            .PHONY: test clean
            """),
        "ring.h": d('''\
            #ifndef RING_H
            #define RING_H
            #include <stddef.h>

            typedef struct {
                int *data;
                size_t cap;
                size_t head;   /* index of the oldest element */
                size_t count;
            } ring_t;

            int ring_init(ring_t *r, size_t cap);        /* 0 on success */
            void ring_free(ring_t *r);
            void ring_push(ring_t *r, int v);            /* overwrites the oldest element when full */
            int ring_get(const ring_t *r, size_t i);     /* i = 0 is the oldest element, i < count */
            size_t ring_count(const ring_t *r);
            #endif
            '''),
        "ring.c": d('''\
            #include <stdlib.h>
            #include "ring.h"

            int ring_init(ring_t *r, size_t cap) {
                r->data = calloc(cap, sizeof *r->data);
                r->cap = cap;
                r->head = 0;
                r->count = 0;
                return r->data ? 0 : -1;
            }

            void ring_free(ring_t *r) {
                free(r->data);
                r->data = NULL;
            }

            void ring_push(ring_t *r, int v) {
                r->data[(r->head + r->count) % r->cap] = v;
                if (r->count <= r->cap)
                    r->count++;
                else
                    r->head = (r->head + 1) % r->cap;
            }

            int ring_get(const ring_t *r, size_t i) {
                return r->data[(r->head + i) % r->cap];
            }

            size_t ring_count(const ring_t *r) { return r->count; }
            '''),
        "stats.h": d('''\
            #ifndef STATS_H
            #define STATS_H
            #include "ring.h"

            double ring_mean(const ring_t *r);   /* 0.0 when empty */
            int ring_max(const ring_t *r);       /* undefined when empty */
            #endif
            '''),
        "stats.c": d('''\
            #include "stats.h"

            double ring_mean(const ring_t *r) {
                if (ring_count(r) == 0)
                    return 0.0;
                long sum = 0;
                for (size_t i = 0; i < ring_count(r); i++)
                    sum += ring_get(r, i);
                return (double)sum / (double)r->cap;
            }

            int ring_max(const ring_t *r) {
                int best = 0;
                for (size_t i = 0; i < ring_count(r); i++)
                    if (ring_get(r, i) > best)
                        best = ring_get(r, i);
                return best;
            }
            '''),
        "main.c": d('''\
            #include <stdio.h>
            #include <stdlib.h>
            #include "ring.h"
            #include "stats.h"

            int main(int argc, char **argv) {
                ring_t r;
                if (ring_init(&r, 4) != 0)
                    return 1;
                for (int i = 1; i < argc; i++)
                    ring_push(&r, atoi(argv[i]));
                printf("count=%zu mean=%.2f max=%d\\n", ring_count(&r), ring_mean(&r), ring_count(&r) ? ring_max(&r) : 0);
                ring_free(&r);
                return 0;
            }
            '''),
        "tests/test_ring.c": d('''\
            #include <assert.h>
            #include <stdio.h>
            #include "../ring.h"
            #include "../stats.h"

            int main(void) {
                ring_t r;
                assert(ring_init(&r, 3) == 0);
                ring_push(&r, 1);
                ring_push(&r, 2);
                ring_push(&r, 3);
                assert(ring_get(&r, 0) == 1 && ring_get(&r, 2) == 3);
                ring_push(&r, 4);
                assert(ring_count(&r) == 3);
                assert(ring_get(&r, 0) == 2);
                assert(ring_get(&r, 2) == 4);
                assert(ring_max(&r) == 4);
                ring_free(&r);
                puts("ok");
                return 0;
            }
            '''),
    },
    "hidden": {
        "tests_hidden/test_hidden.c": d('''\
            #include <assert.h>
            #include <stdio.h>
            #include "../ring.h"
            #include "../stats.h"

            int main(void) {
                ring_t r;
                assert(ring_init(&r, 4) == 0);
                assert(ring_mean(&r) == 0.0);
                ring_push(&r, 2);
                ring_push(&r, 4);
                assert(ring_mean(&r) == 3.0);
                assert(ring_max(&r) == 4);
                for (int v = 5; v <= 11; v++)
                    ring_push(&r, v);          /* buffer holds 8 9 10 11 */
                assert(ring_count(&r) == 4);
                for (size_t i = 0; i < 4; i++)
                    assert(ring_get(&r, i) == (int)(8 + i));
                assert(ring_mean(&r) == 9.5);
                assert(ring_max(&r) == 11);
                ring_free(&r);

                assert(ring_init(&r, 3) == 0);
                ring_push(&r, -7);
                ring_push(&r, -3);
                assert(ring_max(&r) == -3);
                assert(ring_mean(&r) == -5.0);
                ring_push(&r, -9);
                ring_push(&r, -4);           /* -3 -9 -4 */
                assert(ring_get(&r, 0) == -3 && ring_get(&r, 1) == -9 && ring_get(&r, 2) == -4);
                assert(ring_max(&r) == -3);
                ring_free(&r);
                puts("hidden ok");
                return 0;
            }
            '''),
    },
    "solution": {
        "ring.c@patch": [("if (r->count <= r->cap)", "if (r->count < r->cap)")],
        "stats.c@patch": [("return (double)sum / (double)r->cap;", "return (double)sum / (double)ring_count(r);"),
                          ("int best = 0;\n    for (size_t i = 0;", "int best = ring_get(r, 0);\n    for (size_t i = 1;")],
    },
})
