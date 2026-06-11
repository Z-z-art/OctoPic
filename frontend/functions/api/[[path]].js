export async function onRequest(context) {
  const backend = context.env.BACKEND_URL || 'http://localhost:8000'
  const url = new URL(context.request.url)
  url.hostname = new URL(backend).hostname
  url.port = new URL(backend).port
  url.protocol = new URL(backend).protocol

  const headers = new Headers(context.request.headers)
  headers.set('X-Forwarded-For', context.request.headers.get('CF-Connecting-IP') || '')
  headers.set('X-Forwarded-Host', context.request.headers.get('host') || '')

  return fetch(url.toString(), {
    method: context.request.method,
    headers,
    body: context.request.method !== 'GET' && context.request.method !== 'HEAD'
      ? await context.request.arrayBuffer()
      : undefined,
    redirect: 'follow',
  })
}
