import { afterEach, describe, expect, it, vi } from 'vitest'

afterEach(() => vi.unstubAllEnvs())

describe('download links', () => {
  it.each(['http://127.0.0.1:8000/api/', 'http://127.0.0.1:8000/api'])(
    'have one slash after %s',
    async address => {
      vi.stubEnv('VITE_API_URL', address)
      vi.resetModules()
      const { invoiceFileUrl } = await import('../src/features/invoices/api')
      const { backupDownloadUrl } = await import('../src/features/backups/api')

      expect(invoiceFileUrl(10, 'zip')).toBe('http://127.0.0.1:8000/api/invoices/10/zip/')
      expect(backupDownloadUrl).toBe('http://127.0.0.1:8000/api/backup/')
    },
  )

  it.each(['javascript:alert(1)', 'data:text/html,x', '//elsewhere.example/api', '/\\elsewhere.example'])(
    'ignore an unsafe address such as %s',
    async address => {
      vi.stubEnv('VITE_API_URL', address)
      vi.resetModules()
      const { backupDownloadUrl } = await import('../src/features/backups/api')

      expect(backupDownloadUrl).toBe('/api/backup/')
    },
  )
})
