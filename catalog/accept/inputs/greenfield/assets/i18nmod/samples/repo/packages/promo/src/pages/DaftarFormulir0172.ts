// promo/pages/DaftarFormulir0172.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFormulir0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.help'));
  lines.push(t('promo.empty.hint', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.empty.caption'));
  lines.push(t ('promo.detail.caption'));
  return lines;
}

