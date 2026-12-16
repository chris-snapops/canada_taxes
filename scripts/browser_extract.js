// Paste into the built-in browser's JavaScript tool on a page that blocks
// command-line downloads (canada.ca does). It returns a small HTML document with
// the page's metadata and its <main> content. Save the returned string to
// raw/<slug>/page.html, then run scripts/make_source.py on it.
(() => {
  const metas = [...document.querySelectorAll('meta[name], meta[property]')]
    .filter(m => /^(dcterms\.|article:|author|og:title|og:site_name)/i
      .test(m.getAttribute('name') || m.getAttribute('property')))
    .map(m => m.outerHTML).join('\n');
  const mod = document.querySelector('time[property="dateModified"], gcds-date-modified');
  const main = document.querySelector('main') || document.body;
  return '<html><head><title>' + document.title + '</title>\n' + metas +
    '\n</head><body>\n' + main.outerHTML + '\n' +
    (mod ? '<div><time property="dateModified">' + mod.textContent.trim() + '</time></div>' : '') +
    '\n</body></html>';
})()
