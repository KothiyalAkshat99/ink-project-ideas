// shared/pages/CatatanPilihan0469.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPilihan0469(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shipping.courier.' + status));
  lines.push(t('shared.summary.cta'));
  // TODO: t('shared.empty.cta') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.note', { amount: fmtRp(total) }));
  lines.push(t('order.status.' + status));
  lines.push(t('shared.dialog.cta'));
  return lines;
}

