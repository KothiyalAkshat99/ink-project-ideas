// akun/components/TombolInfo0396.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.cta'));
  lines.push(t('akun.header.action'));
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  lines.push(t('akun.empty.note'));
  // TODO: t('akun.form.notice') belum ada terjemahan untuk mitra
  lines.push(t('akun.error.notice'));
  lines.push(t('akun.empty.cta'));
  return lines;
}

