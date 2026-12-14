// promo/components/TabelInfo0363.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelInfo0363(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.empty.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.header.notice', { amount: fmtRp(total) }));
  return lines;
}

