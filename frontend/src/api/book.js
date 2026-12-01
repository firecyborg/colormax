export async function getBook(bookId) {
  const response = await fetch(`/api/book/${bookId}`, { cache: 'no-store' })
  const data = await response.json().catch(() => null)
  if (!response.ok || !data?.book) {
    throw new Error(data?.error || 'Värviraamatu laadimine ebaõnnestus.')
  }
  return data.book
}

export async function saveBook(title, pageIds, bookId) {
  const response = await fetch(bookId ? `/api/book/${bookId}` : '/api/book/make_book', {
    method: bookId ? 'PUT' : 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: title.trim() || 'Minu värviraamat',
      pages: pageIds,
      length: pageIds.length,
      book_id: bookId,
    }),
  })
  const data = await response.json().catch(() => null)
  if (!response.ok || !data?.book) {
    throw new Error(data?.error || 'Raamatu salvestamine ebaõnnestus.')
  }
  return data.book
}
