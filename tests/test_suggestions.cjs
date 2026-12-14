const assert = require('node:assert/strict');
const catalogue = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const suggest = require('../prenatal_tutor/suggestions.js').create(catalogue);
// During a rolling release the component can receive the previous payload.
const {rewrites, contexts, ...oldPayload} = catalogue;
const previous = require('../prenatal_tutor/suggestions.js').create(oldPayload);
assert.equal(previous('ecografía').items[0].id, 'ecografia');
assert.equal(previous('mi bebé no se mueve').kind, 'urgent');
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
assert.deepEqual(ids('¿Cuándo empiezo a sentir a mi guagua en la barriga?'), ['primeras-patadas']);
