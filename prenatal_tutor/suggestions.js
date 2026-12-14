/* Topical completions stay on the device. The server reviews the original
   message even when a suggestion is tapped. This module never gives an answer. */
(function (root) {
  'use strict';
  const words = value => value.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').match(/[a-z0-9]+/g) || [];

  function oneEdit(a, b) {
    if (a.length > b.length) return oneEdit(b, a);
    if (b.length - a.length > 1) return false;
    let i = 0;
    while (i < a.length && a[i] === b[i]) i++;
    if (a.length < b.length) return a.slice(i) === b.slice(i + 1);
    return a.slice(i + 1) === b.slice(i + 1) ||
      (a[i] === b[i+1] && a[i+1] === b[i] && a.slice(i+2) === b.slice(i+2));
  }

  function create(data) {
    const stop = new Set(data.stop);
    const shorthand = word => Object.hasOwn(data.shorthand, word) ? data.shorthand[word] : word;
    // Static assets can arrive before the Python worker refreshes its catalogue.
    const rules = new Map(Object.entries(data.rewrites ?? {}));
    const contextRules = data.contexts ?? [];
    const dictionary = new Set([...data.guards, ...stop]);
    for (const pairs of rules.values()) {
      for (const [pattern, replacement] of pairs) {
        for (const word of [...pattern, ...replacement]) dictionary.add(word);
      }
    }
    function concepts(input) {
      const tokens = input.map(shorthand), terms = new Set();
      for (let i = 0; i < tokens.length;) {
        const rule = rules.get(tokens[i])?.find(([from]) =>
          from.every((word, j) => word === tokens[i+j]));
        if (rule) {
          rule[1].forEach(w => terms.add(w));
          i += rule[0].length;
        } else terms.add(tokens[i++]);
      }
      return [...terms].filter(w => !stop.has(w));
    }
    const norm = text => {
      const input = words(text);
      input.forEach(w => dictionary.add(w));
      return concepts(input);
    };
    const rows = data.questions.map(q => ({
      q, phrases: [q.title, ...q.aliases].map(norm).filter(p => p.length), topic: concepts(words(q.category))
    }));
    const alarms = data.alarms.map(pattern => new RegExp(pattern));
    const personal = new RegExp(data.personal);
    const fix = word => {
      if (Object.hasOwn(data.shorthand, word)) return data.shorthand[word];
      if (word.length < 5 || dictionary.has(word) || /\d/.test(word)) return word;
      const near = [...dictionary].filter(v => v.length >= 5 && oneEdit(word, v));
      return near.length === 1 ? near[0] : word;
    };
    function suggest(text) {
      const original = words(text), corrected = original.map(fix);
      const matches = re => re.test(original.join(' ')) || re.test(corrected.join(' '));
      if (alarms.some(matches)) return {kind:'urgent', items:[]};
      if (matches(personal)) return {kind:'personal', items:[]};
      const query = concepts(corrected);
      if (!query.length) return {kind:'featured', items:data.featured.map(id => data.questions.find(q => q.id === id))};
      function score(phrase) {
        const strength = query.map(term => {
          if (phrase.includes(term)) return 1;
          if (term.length >= 2 && phrase.some(w => w.startsWith(term))) return .78;
          if (term.length >= 5 && phrase.some(w => oneEdit(term, w))) return .64;
          return 0;
        });
        const total = strength.reduce((a,b) => a+b, 0);
        // A secondary word alone should not dominate a multiword query.
        return 2 * total / (query.length + Math.max(phrase.length, total));
      }
      const contexts = new Set(contextRules.filter(rule =>
        rule.required.every(term => query.includes(term)) &&
        query.every(term => rule.required.includes(term) || rule.optional.includes(term))
      ).map(rule => rule.id));
      const ranked = rows.map(r => ({
        q:r.q, score:Math.max(...r.phrases.map(score), score(r.topic) * .55, contexts.has(r.q.id) ? .99 : 0)
      })).filter(r => r.score >= .29).sort((a,b) => b.score - a.score);
      // When a complete phrase or a context rule fits, don't offer topics
      // based on incidental words like "empieza" or "bebé".
      const cutoff = ranked[0]?.score >= .99 ? .99 : (ranked[0]?.score ?? 0) * .5;
      const relevant = ranked.filter(r => r.score >= cutoff);
      return {kind:relevant.length ? 'matches' : 'none', items:relevant.slice(0,3).map(r => r.q)};
    }
    return suggest;
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = {create};
  else root.NiaSuggestions = {create};
})(typeof window !== 'undefined' ? window : globalThis);
