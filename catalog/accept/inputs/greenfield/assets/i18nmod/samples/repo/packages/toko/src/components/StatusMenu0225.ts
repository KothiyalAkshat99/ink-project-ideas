// toko/components/StatusMenu0225.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusMenu0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.cta'));
  lines.push("pakai t('toko.dialog.note') untuk teks");
  lines.push(t('toko.error.hint'));
  lines.push(t('toko.header.subtitle'));
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  return lines;
}

