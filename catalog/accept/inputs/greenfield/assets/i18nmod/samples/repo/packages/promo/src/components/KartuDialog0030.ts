// promo/components/KartuDialog0030.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0030(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push("pakai t('promo.detail.caption') untuk teks");
  lines.push(t ('promo.header.label'));
  lines.push(t('promo.form.help', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.help'));
  lines.push(tracker.t('klik'));
  return lines;
}

