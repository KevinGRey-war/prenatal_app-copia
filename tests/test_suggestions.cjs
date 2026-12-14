const assert = require('node:assert/strict');
const catalogue = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const suggest = require('../prenatal_tutor/suggestions.js').create(catalogue);
const ids = value => suggest(value).items.map(item => item.id);
assert.deepEqual(ids(''), catalogue.featured);
for (const phrase of ['preecl', 'q es la preclamsia', 'presion alta en el embarazo']) {
  assert.equal(ids(phrase)[0], 'preeclampsia');
}
assert.deepEqual(ids('diabetis gestasional'), ['diabetes']);
assert.equal(ids('lactansia')[0], 'lactancia');
assert.equal(ids('tengo una duda sobre lactancia')[0], 'lactancia');
assert.deepEqual(ids('cómo preparar el biberón'), ['preparar-formula']);
assert(ids('cesarea').includes('herida-cesarea'));
assert(ids('cesarea').includes('actividad-posparto'));
assert.equal(suggest('quiero saber de lactancia y tengo sangrdo').kind, 'urgent');
assert.equal(suggest('no siento al bb').kind, 'urgent');
assert.equal(suggest('dosis de vitaminas').kind, 'personal');
assert.equal(suggest('un horoscopo').kind, 'none');
assert.equal(suggest('un horoscopo').items.length, 0);
for (const [expected, phrases] of Object.entries(catalogue.examples)) {
  for (const phrase of phrases) assert.equal(ids(phrase)[0], expected, phrase);
}
for (const phrase of catalogue.warnings) assert.equal(suggest(phrase).kind, 'urgent', phrase);
