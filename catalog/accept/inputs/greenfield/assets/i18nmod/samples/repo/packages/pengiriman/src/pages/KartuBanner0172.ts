// pengiriman/pages/KartuBanner0172.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBanner0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.note'));
  lines.push("pakai t('pengiriman.summary.help') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.error.help'));
  lines.push("pakai t('pengiriman.detail.hint') untuk teks");
  lines.push(t('pengiriman.dialog.caption'));
  return lines;
}

