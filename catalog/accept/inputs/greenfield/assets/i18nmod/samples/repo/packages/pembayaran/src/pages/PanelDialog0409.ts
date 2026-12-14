// pembayaran/pages/PanelDialog0409.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0409(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.note'));
  lines.push(t('pembayaran.footer.hint'));
  // TODO: t('pembayaran.detail.label') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.summary.cta') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.error.title', { amount: fmtRp(total) }));
  return lines;
}

