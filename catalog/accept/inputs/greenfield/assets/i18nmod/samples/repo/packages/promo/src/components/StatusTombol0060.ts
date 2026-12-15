// promo/components/StatusTombol0060.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0060(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.error.note') untuk teks");
  lines.push(t('promo.form.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.header.title'));
  // TODO: t('promo.header.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.help'));
  return lines;
}

